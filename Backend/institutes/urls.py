from django.contrib import admin
from django.urls import path , include 

from .views import DepartmentListCreateView

urlpatterns = [
    path("departments/", DepartmentListCreateView.as_view(), name="department-list-create"),
]