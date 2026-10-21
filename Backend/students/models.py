from django.db import models

# Create your models here.
class Studentprofile(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    roll_no = models.IntegerField(unique=True)
    semester = models.CharField(max_length=50)

    def __str__(self):
        return f"{self.name}"
