from django.contrib import admin
from django.urls import path , include 

from .views import DepartmentListCreateView , SemesterListCreateView

urlpatterns = [
    path("departments/", DepartmentListCreateView.as_view(), name="department-list-create"), #working
    path("semesters/", SemesterListCreateView.as_view(), name="semester-list-create"),
]