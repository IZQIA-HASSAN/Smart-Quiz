from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.forms import UserChangeForm, UserCreationForm

from .models import Role, User


class StudentSemesterMixin:
    """Shared rule: students need a department and a semester inside it."""

    def clean(self):
        cleaned = super().clean()
        role = cleaned.get("role")
        department = cleaned.get("department")
        semester = cleaned.get("semester")

        if role == Role.STUDENT:
            if not department:
                self.add_error("department", "Department is required for a student.")
            if not semester:
                self.add_error("semester", "Semester is required for a student.")
            elif department and semester.department_id != department.id:
                self.add_error("semester", "Semester must belong to the selected department.")
        elif semester:
            self.add_error("semester", "Only students can have a semester.")

        return cleaned


class UserAdminCreationForm(StudentSemesterMixin, UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("email", "full_name", "role", "institute", "department", "semester")


class UserAdminChangeForm(StudentSemesterMixin, UserChangeForm):
    class Meta(UserChangeForm.Meta):
        model = User
        fields = "__all__"


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    form = UserAdminChangeForm          # edit page
    add_form = UserAdminCreationForm    # create page

    ordering = ("email",)
    list_display = ("email", "full_name", "role", "institute", "department", "semester", "is_active")
    list_filter = ("role", "institute", "is_active")
    search_fields = ("email", "full_name", "institute__name", "department__name")
    list_select_related = ("institute", "department", "semester")

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Profile", {"fields": ("full_name", "role", "institute", "department", "semester")}),
        ("Permissions", {"fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
    )
    add_fieldsets = (
        (None, {
            "classes": ("wide",),
            "fields": ("email", "full_name", "role", "institute", "department", "semester", "password1", "password2"),
        }),
    )
