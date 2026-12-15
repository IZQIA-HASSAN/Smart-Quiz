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
    code = models.CharField(max_length=20, blank=True)
    join_code = models.CharField(max_length=20, unique=True, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["institute", "name"], name="unique_dept_name_per_institute"
            )
        ]

    def save(self, *args, **kwargs):
        if not self.join_code:
            while True:
                code = get_random_string(
                    8, allowed_chars="ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
                )
                if not Department.objects.filter(join_code=code).exists():
                    self.join_code = code
                    break
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.name} ({self.institute.name})"



class Semester(models.Model):
    department = models.ForeignKey(Department, on_delete=models.CASCADE , related_name="semesters")
    name = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["department", "name"], name="unique_semester_name_per_department"
            )
        ]

    def __str__(self):
        return f"{self.name} - {self.department.name}"

        