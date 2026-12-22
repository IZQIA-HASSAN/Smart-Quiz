from django.contrib import admin
from .models import Department , Institute , Semester

@admin.register(Institute)
class InstituteAdmin(admin.ModelAdmin):
    list_display = ("name" , "slug" , "is_active" ,"created_at")
    search_fields = ["name" , "slug"]
    

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("name" , "code" , "institute" , "created_at")
    search_fields = ["name" ]


@admin.register(Semester)
class SemesterAdmin(admin.ModelAdmin):
    list_display = ("name", "department", "join_code", "is_active")
    list_filter = ("department",)
    readonly_fields = ("join_code",)