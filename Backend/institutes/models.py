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
    join_code = models.CharField(max_length=20, blank=True , unique=True)
    def save(self , args*  , **kwargs):
        if not self.join_code:
            while True:
                code = get_random_string(8 , allowed_chars="ABCDEFGHJKLMNPQRSTUVWXYZ23456789")
                if not Department.objects.filter(join_code=code).exists():
                    self.join_code = code
                    break
        super().save(*args, **kwargs)

    institute = models.ForeignKey(
        Institute, on_delete=models.CASCADE, related_name="departments"
    )
    name = models.CharField(max_length=255)
    code = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["institute", "name"], name="unique_dept_name_per_institute"
            )
        ]

    def __str__(self):
        return f"{self.name} ({self.institute.name})"