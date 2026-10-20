from django.contrib import admin
from .models import Teacherprofile

# Register your models here.
@admin.register(Teacherprofile)
class Teacherprofile(admin.ModelAdmin):
    list_display = ("user" , "subject" )
    search_fields = ("user__username" , "user__email" , "subject")

