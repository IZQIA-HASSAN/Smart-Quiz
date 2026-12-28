from rest_framework.permissions import BasePermission

from accounts.models import Role


class IsTeacherOrDeptAdmin(BasePermission):
    def has_permission(self, request, view):
        user = request.user
        return user.is_authenticated and user.role in {Role.TEACHER, Role.DEPT_ADMIN}

class IsStudent(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and getattr(request.user, "role", None) == "student"
        )

class IsInstituteAdmin(BasePermission):
    def has_permission(self , request ,view):
        return bool(request.user and request.user.is_authenticated and request.user.role == Role.INSTITUTE_ADMIN)

class IsDeptAdmin(BasePermission):
    def has_permission(self , request ,view):
        return bool(request.user and request.user.is_authenticated and request.user.role == Role.DEPT_ADMIN)