from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from institutes.models import Department , Institute
from .models import Role, User 
from institutes.models import Semester
from django.db import transaction


class UserSerializer(serializers.ModelSerializer):
    institute_name = serializers.CharField(
        source="institute.name", read_only=True, default=None
    )
    department_name = serializers.CharField(
        source="department.name", read_only=True, default=None
    )

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "role",
            "institute",
            "institute_name",
            "department",
            "department_name",
            "is_active",
        ]
        read_only_fields = fields


class LoginSerializer(TokenObtainPairSerializer):
    @classmethod
    def get_token(cls, user):
        token = super().get_token(user)
        token["role"] = user.role
        token["institute_id"] = user.institute_id
        return token

    def validate(self, attrs):
        data = super().validate(attrs)
        user = self.user
        if user.institute and not user.institute.is_active:
            raise AuthenticationFailed("Your institute is deactivated.")
        data["user"] = UserSerializer(user).data
        return data


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])

    # which roles each creator role is allowed to create
    CREATABLE = {
        Role.PLATFORM_ADMIN: {
            Role.INSTITUTE_ADMIN,
            Role.DEPT_ADMIN,
            Role.TEACHER,
            Role.STUDENT,
        },
        Role.INSTITUTE_ADMIN: {Role.DEPT_ADMIN, Role.TEACHER, Role.STUDENT},
        Role.DEPT_ADMIN: {Role.TEACHER, Role.STUDENT},
    }

    class Meta:
        model = User
        fields = [
            "id",
            "email",
            "full_name",
            "password",
            "role",
            "institute",
            "department",
        ]
        read_only_fields = ["id"]
        extra_kwargs = {"role": {"required": True}}

    def validate(self, attrs):
        creator = self.context["request"].user

        # 1. is this creator allowed to make this role?
        allowed = self.CREATABLE.get(creator.role, set())
        if attrs["role"] not in allowed:
            raise serializers.ValidationError(
                {"role": "You are not allowed to create this role."}
            )

        # 2. force tenant values from the creator, ignore what the client sent
        if creator.role != Role.PLATFORM_ADMIN:
            attrs["institute"] = creator.institute
        if creator.role == Role.DEPT_ADMIN:
            attrs["department"] = creator.department

        # 3. run the model's own rules (clean) on the would-be user
        data = {k: v for k, v in attrs.items() if k != "password"}
        try:
            User(**data).clean()
        except DjangoValidationError as e:
            raise serializers.ValidationError({"non_field_errors": e.messages})

        return attrs

    def create(self, validated_data):
        return User.objects.create_user(**validated_data)  # hashes the password


class StudentSignupSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    join_code = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "password", "join_code"]
        read_only_fields = ["id"]

    def validate_join_code(self, value):
        try:
            semester = Semester.objects.select_related(
                "department__institute"
            ).get(join_code=value.strip().upper())
        except Semester.DoesNotExist:
            raise serializers.ValidationError("Invalid join code.")
        if not semester.is_active or not semester.department.institute.is_active:
            raise serializers.ValidationError("Invalid join code.")
        return semester

    def create(self, validated_data):
        semester = validated_data.pop("join_code")
        return User.objects.create_user(
            role=Role.STUDENT,
            institute=semester.department.institute,
            department=semester.department,
            semester=semester,
            **validated_data,
        )

class InstituteAdminSignupSerializer(serializers.Serializer):
    institute_name = serializers.CharField(max_length=255)
    full_name = serializers.CharField(max_length=255)
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def create(self, validated_data):
        with transaction.atomic():
            institute = Institute.objects.create(
                name=validated_data["institute_name"]
            )
            user = User.objects.create_user(
                email=validated_data["email"],
                password=validated_data["password"],
                full_name=validated_data["full_name"],
                role="institute_admin",
                institute=institute,
                department=None,
                semester=None,
            )
        return user


class HODCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)
    department = serializers.PrimaryKeyRelatedField(
        queryset=Department.objects.all()
    )

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "password", "department"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        request = self.context.get("request")
        if request and request.user.is_authenticated:
            self.fields["department"].queryset = Department.objects.filter(
                institute=request.user.institute
            )
    def validate_department(self, department):
        request = self.context["request"]
        if department.institute_id != request.user.institute_id:
            raise serializers.ValidationError(
                "You can only assign an HOD to a department in your own institute."
            )
        return department

    def create(self, validated_data):
        password = validated_data.pop("password")
        institute = self.context["request"].user.institute
        user = User.objects.create_user(
            **validated_data,
            password=password,
            role="dept_admin",
            institute=institute,
            semester=None,
        )
        return user


class TeacherCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ["id", "email", "full_name", "password"]

    def create(self, validated_data):
        password = validated_data.pop("password")
        hod = self.context["request"].user
        user = User.objects.create_user(
            **validated_data,
            password=password,
            role="teacher",
            institute=hod.institute,
            department=hod.department,
            semester=None,
        )
        return user