from django.db import models
from django.utils.crypto import get_random_string


class Institute(models.Model):
    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Department(models.Model):
    institute = models.ForeignKey(
        Institute, on_delete=models.CASCADE, related_name="departments"
    )
    name = models.CharField(max_length=255)
    # code = models.CharField(max_length=20, blank=True) #for now removing this may later implement it 
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["institute", "name"], name="unique_dept_name_per_institute"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.institute.name})"


def generate_join_code():
    # looked up at call time, so Semester can be defined below this function
    while True:
        code = get_random_string(8, allowed_chars="ABCDEFGHJKLMNPQRSTUVWXYZ23456789")
        if not Semester.objects.filter(join_code=code).exists():
            return code


class Semester(models.Model):
    department = models.ForeignKey(
        Department, on_delete=models.CASCADE, related_name="semesters"
    )
    name = models.CharField(max_length=100)
    join_code = models.CharField(max_length=20, unique=True, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["department", "name"], name="unique_semester_per_department"
            )
        ]

    def save(self, *args, **kwargs):
        if not self.join_code:
            self.join_code = generate_join_code()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} - {self.department.name}"