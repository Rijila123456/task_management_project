from rest_framework import permissions

class IsSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'superadmin')

class IsAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'admin')

class IsTaskOwnerOrAdmin(permissions.BasePermission):
    """Allow users to access their own tasks. Admins can access tasks of their team. SuperAdmin can access all."""
    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role == 'superadmin':
            return True
        if user.role == 'admin':
            # admin can manage tasks assigned to their managed users
            return obj.assigned_to.manager == user
        # regular user — only own tasks
        return obj.assigned_to == user
