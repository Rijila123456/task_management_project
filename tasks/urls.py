from django.urls import path
from .views import UserTasksListView, TaskUpdateView, TaskReportView
from .views import login_view, logout_view, superadmin_dashboard, admin_dashboard, task_list_view
from . import views  
from .views import complete_task_view

urlpatterns = [
    # API endpoints
    path('tasks/', UserTasksListView.as_view(), name='api_tasks_list'),
    path('tasks/<int:pk>/', TaskUpdateView.as_view(), name='api_task_update'),
    path('tasks/<int:pk>/report/', TaskReportView.as_view(), name='api_task_report'),

    # Panel pages
    path('login/', login_view, name='login'),
    path('logout/', logout_view, name='logout'),
    path('panel/superadmin/', superadmin_dashboard, name='superadmin_dashboard'),
    path('panel/admin/', admin_dashboard, name='admin_dashboard'),
    path('panel/tasks/', task_list_view, name='task_list'),
    path('', views.home_page, name="home_url"),
    path('panel/tasks/<int:pk>/complete/', complete_task_view, name='complete_task'),


]
 