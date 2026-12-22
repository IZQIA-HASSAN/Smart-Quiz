from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from institutes.models import Department

from .models import Role, User 
from institutes.models import Semester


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