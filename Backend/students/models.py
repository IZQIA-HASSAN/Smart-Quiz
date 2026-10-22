from django.db import models
from django.conf import settings

# Create your models here.
class Studentprofile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL , on_delete=models.CASCADE , related_name="student_profile")
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    roll_no = models.PositiveIntegerField(null=True , blank=True)
    semester = models.PositiveIntegerField(null=True , blank=True)

    def __str__(self):
        return f"{self.roll_no}-{self.user}"
