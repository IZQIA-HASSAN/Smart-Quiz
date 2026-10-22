from django.contrib import admin
from .models import Studentprofile


@admin.register(Studentprofile)
class StudentprofileAdmin(admin.ModelAdmin):
    list_display = ("username", "roll_no", "semester" , "full_name")

    @admin.display(description="Username")
    def username(self, obj):
        return obj.user.username

    @admin.display(description="Full_name")
    def full_name(self, obj):
        return obj.user.get_full_name()