from django.contrib import admin
from .models import Department , Institute

@admin.register(Institute)
class InstituteAdmin(admin.ModelAdmin):
    list_display = ("name" , "slug" , "is_active" ,"created_at")
    search_fields = ["name" , "slug"]
    

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name" , "code" , "institute" , "created_at")
    search_fields = ["name" ]