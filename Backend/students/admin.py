from django.contrib import admin
from .models import Studentprofile

# Register your models here.
@admin.register(Studentprofile)
class Studentprof(admin.ModelAdmin):
    list_display = ("name" , "roll_no" , "semester")
