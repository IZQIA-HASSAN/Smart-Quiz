from django.contrib.auth.models import AbstractBaseUser , BaseUserManager, PermissionsMixin
from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone   


class Role(models.TextChoices):
    PLATFORM_ADMIN = "platform_admin" , "Platform Admin"
    INSTITUTE_ADMIN = "institute_admin" , "Institute Admin"
    DEPT_ADMIN = "dept_admin" , "Department Admin"
    TEACHER = "teacher" , "Teacher"
    STUDENT = "student" , "Student"


class UserManager(BaseUserManager):
    use_in_migrations = True

    def create_user(self , email , password , **extra):
        if not email:
            raise ValueError("The Email field must be set")
        user = self.model(email=self.normalize_email(email), **extra)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra):
        extra.setdefault("is_staff", True)
        extra.setdefault("is_superuser", True)
        extra.setdefault("role", Role.PLATFORM_ADMIN)
        return self.create_user(email, password, **extra)


class User(AbstractBaseUser , PermissionsMixin):
    email = models.EmailField(unique=True)
    full_name = models.CharField(max_length=255)

    role = models.CharField(max_length=20 , choices=Role.choices , default=Role.STUDENT)
    institute = models.ForeignKey(
        "institutes.Institute" , 
        on_delete=models.CASCADE ,
        null=True ,
        related_name = "users"
    )
    department = models.ForeignKey(
        "institutes.Department" ,
        on_delete=models.SET_NULL , 
        null=True , 
        blank=True,
        related_name="users"
    )
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=True)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    def clean(self):
        if self.role == Role.PLATFORM_ADMIN:
            return 

        if self.institute_id is None:
            raise ValidationError("this user must belong to an institute")

        if self.role == Role.INSTITUTE_ADMIN:
            if self.department_id is not  None:
                raise ValidationError("Institute admins don't belong to a department")
        else: #dept_admin , teacher , student
            if self.department_id is None:
                raise ValidationError("Institute admins don't belong to a department")
            if self.department.institute_id != self.institute_id:
                raise ValidationError("Department must belong to the users institute")

    def __str__(self):
        return f"{self.email} ({self.role})"



        