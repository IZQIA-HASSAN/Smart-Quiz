from rest_framework.permissions import BasePermission

class isTeacher(BasePermission):

    def has_permission(self , request , view):
        return bool(request.user and request.user.is_authenticated and request.user.role=="teacher")



class isStudent(BasePermission):
    def has_permission(self , request , view):
        return bool(request.user and request.user.is_authenticated and request.user.role=="student")