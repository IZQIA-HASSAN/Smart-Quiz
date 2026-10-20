from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
# Create your models here.

class Teacherprofile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL , on_delete=models.CASCADE , related_name="teacher_profile" , limit_choices_to={"role" : "teacher"} )
    subject = models.CharField(max_length=100  , blank=True)
    created_at = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return f"Teacher :{self.user.get_full_name() or self.user.username}"
