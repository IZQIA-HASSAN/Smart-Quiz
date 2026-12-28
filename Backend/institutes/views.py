from django.shortcuts import render
from .serializers import DepartmentSerializer , SemesterSerializer
from rest_framework.generics import ListCreateAPIView
from assessments.permissions import IsInstituteAdmin  , IsDeptAdmin
from .models import Department
from rest_framework import serializers
from accounts.models import Role
from .models import Department, Semester
from rest_framework.permissions import IsAuthenticated

# Create your views here.
class DepartmentListCreateView(ListCreateAPIView):

    serializer_class = DepartmentSerializer
    permission_classes = [IsDeptAdmin | IsInstituteAdmin]

    def get_queryset(self):
        return Department.objects.filter(institute=self.request.user.institute).order_by("name")

    def perform_create(self , serializer):
        institute = self.request.user.institute
        name = serializer.validated_data["name"]

        if Department.objects.filter(institute=institute , name__iexact=name).exists():
         raise serializers.ValidationError(
            "A department with this name already exists in the institute."
        )
        serializer.save(institute=institute)





class SemesterListCreateView(ListCreateAPIView):
    serializer_class = SemesterSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        qs = Semester.objects.select_related("department", "department__institute")
        if user.role == Role.INSTITUTE_ADMIN:
            return qs.filter(department__institute=user.institute)
        if user.role == Role.DEPT_ADMIN:
            return qs.filter(department=user.department)
        return qs.none()