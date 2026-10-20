from django.db import models
from django.contrib.auth.models import AbstractUser

# Create your models here.
class User(AbstractUser):
    class Role(models.TextChoices):
        STUDENT = "student" , "Student"
        TEACHER =  "teacher" , "Teacher"
        ADMIN = "admin" , "Admin"

    email = models.EmailField(unique=True)
    role = models.CharField(max_length=100 , choices=Role.choices , default=Role.STUDENT)

    @property
    def is_teacher(self):
        return self.role == User.Role.TEACHER

    @property
    def is_student(self):
        return self.role == User.Role.STUDENT

    
    def __str__(self):
        return  f"{self.username} ({self.role})"