from django.shortcuts import render, redirect, get_object_or_404
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Task, User
from .serializers import TaskSerializer, TaskUpdateSerializer, UserSerializer
from .permissions import IsTaskOwnerOrAdmin, IsSuperAdmin, IsAdmin

# API Views
class UserTasksListView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        # returns tasks for logged-in user
        user = self.request.user
        if user.role == 'superadmin':
            return Task.objects.all()
        if user.role == 'admin':
            # return tasks for users managed by this admin
            return Task.objects.filter(assigned_to__manager=user)
        return Task.objects.filter(assigned_to=user)

class TaskUpdateView(APIView):
    permission_classes = [permissions.IsAuthenticated, IsTaskOwnerOrAdmin]

    def put(self, request, pk):
        task = get_object_or_404(Task, pk=pk)
        # check object permission
        self.check_object_permissions(request, task)

        serializer = TaskUpdateSerializer(instance=task, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(TaskSerializer(task).data)

class TaskReportView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, pk):
        task = get_object_or_404(Task, pk=pk)
        # only allow if task completed
        if task.status != 'completed':
            return Response({'detail': 'Report available only for completed tasks.'}, status=status.HTTP_400_BAD_REQUEST)
        user = request.user
        # Only Admins (for their users) and SuperAdmin can view
        if user.role == 'superadmin':
            pass
        elif user.role == 'admin':
            if task.assigned_to.manager != user:
                return Response({'detail': "Not allowed."}, status=status.HTTP_403_FORBIDDEN)
        else:
            return Response({'detail': 'Not allowed.'}, status=status.HTTP_403_FORBIDDEN)

        return Response({
            'task_id': task.id,
            'title': task.title,
            'completion_report': task.completion_report,
            'worked_hours': task.worked_hours,
        })

# Simple admin panel views (template-based)
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            if user.role == 'superadmin':
                return redirect('superadmin_dashboard')
            elif user.role == 'admin':
                return redirect('admin_dashboard')
            else:
                return redirect('task_list')
        else:
            return render(request, 'login.html', {'error': 'Invalid credentials'})
    return render(request, 'login.html')

@login_required
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def superadmin_dashboard(request):
    if request.user.role != 'superadmin':
        return redirect('login')
    users = User.objects.all()
    tasks = Task.objects.all()
    return render(request, 'superadmin_dashboard.html', {'users': users, 'tasks': tasks})

@login_required
def admin_dashboard(request):
    if request.user.role != 'admin':
        return redirect('login')
    # users assigned to this admin
    users = User.objects.filter(manager=request.user)
    tasks = Task.objects.filter(assigned_to__manager=request.user)
    return render(request, 'admin_dashboard.html', {'users': users, 'tasks': tasks})

@login_required
def task_list_view(request):
    user = request.user
    if user.role == 'superadmin':
        tasks = Task.objects.all()
    elif user.role == 'admin':
        tasks = Task.objects.filter(assigned_to__manager=user)
    else:
        tasks = Task.objects.filter(assigned_to=user)
    return render(request, 'task_list.html', {'tasks': tasks})

def home_page(request):
    context = {
        "title": "Home page"
    }
    return render(request, "base.html", context=context)


@login_required
def complete_task_view(request, pk):
    task = get_object_or_404(Task, pk=pk)

    # Ensure user can only complete their own tasks
    if request.user.role == "user" and task.assigned_to != request.user:
        return redirect("task_list")

    if request.method == "POST":
        task.status = "completed"
        task.completion_report = request.POST.get("completion_report")
        task.worked_hours = request.POST.get("worked_hours")
        task.save()

    return redirect("task_list")
