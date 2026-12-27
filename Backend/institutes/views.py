from django.shortcuts import render
from .serializers import DepartmentSerializer
from rest_framework.generics import ListCreateAPIView
from assessments.permissions import IsTeacherOrDeptAdmin
from .models import Department
from rest_framework import serializers

# Create your views here.
class DepartmentListCreateView(ListCreateAPIView):

    serializer_class = DepartmentSerializer
    permission_classes = [IsTeacherOrDeptAdmin]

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