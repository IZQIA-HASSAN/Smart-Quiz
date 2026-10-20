from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

# Register your models here.

@admin.register(User)
class Customuseradmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (("Role", {"fields": ("role",)}),)
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Role", {"fields": ("email", "role")}),
    )

    list_diaplay = ("username" , "email" , "role" , "is_staff")
    list_filter = ("role" , "is_staff")
