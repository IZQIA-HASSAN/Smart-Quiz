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
    semester = models.ForeignKey(
        "institutes.Semester" ,
        on_delete=models.SET_NULL , 
        null=True , 
        blank=True,
        related_name="users"
    )

    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    def clean(self):
     if self.role == Role.PLATFORM_ADMIN:
        return

     if self.institute_id is None:
        raise ValidationError("This user must belong to an institute.")

     if self.role == Role.INSTITUTE_ADMIN:
        if self.department_id is not None or self.semester_id is not None:
            raise ValidationError("Institute admins don't belong to a department or semester.")
        return

    # dept_admin, teacher, student all need a department
     if self.department_id is None:
        raise ValidationError("This role requires a department.")
     if self.department.institute_id != self.institute_id:
        raise ValidationError("Department must belong to the user's institute.")

     if self.role == Role.STUDENT:
        if self.semester_id is None:
            raise ValidationError("Students must have a semester.")
        if self.semester.department_id != self.department_id:
            raise ValidationError("Semester must belong to the user's department.")
     elif self.semester_id is not None:
        raise ValidationError("Only students have a semester.")



        