from rest_framework import serializers
from .models import User
from students.models import Studentprofile
from teachers.models import Teacherprofile
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken
from django.db import transaction


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id" , "username" , "email" , "first_name" , "last_name" , "role")
        read_only_fields = fields
    

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True , min_length=8)
    confirm_password = serializers.CharField(write_only=True )
    role = serializers.ChoiceField(choices=["student" , "teacher"])
    roll_no = serializers.CharField(write_only=True , required=False)
    semester = serializers.CharField(write_only=True ,required=False )

    class Meta:
        model = User
        fields = ("username" , "email" , "first_name" , "last_name" , "password"  , "confirm_password"  , "role" , "roll_no" , "semester")

    def validate_email(self , value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email is already registered")
        return value.lower()

    def validate(self, attrs):
        if attrs["password"] != attrs.pop("confirm_password"):
            raise serializers.ValidationError({"Confirm_password": "Passwords do not match."})
        validate_password(attrs["password"])

        if attrs["role"] == User.Role.STUDENT:
            roll_no = attrs.get("roll_no", "").strip()
            if not roll_no:
                raise serializers.ValidationError({"roll_no": "Roll number is required for students."})
            if Studentprofile.objects.filter(roll_no__iexact=roll_no).exists():
                raise serializers.ValidationError({"roll_no": "This roll number is already registered."})
            attrs["roll_no"] = roll_no
        else:
            attrs.pop("roll_no", None)
            attrs.pop("semester", None)
        return attrs
    
    @transaction.atomic
    def create(self, validated_data):
        roll_no = validated_data.pop("roll_no" , None)
        semester = validated_data.pop("semester" , "")
        user = User.objects.create_user(**validated_data)
        if user.role == User.Role.TEACHER:
            Teacherprofile.objects.create(user = user)
        else:
            Studentprofile.objects.create(user=user , roll_no=roll_no , semester=semester)
        return user    



# Here, you are creating a serializer using DRF's basic Serializer class rather than ModelSerializer.

# Why?

# Because logging in is not simply about exposing or updating a model. It is a process involving authentication and token generation.

# Unlike ModelSerializer, this serializer doesn't need a Meta class because you are defining the input fields manually.

class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self , attrs):
        try:
            u = User.objects.get(email__iexact=attrs["email"])
        except User.DoesNotExist:
            raise AuthenticationFailed("Invalid email")
        user = authenticate(username=u.username , password=attrs["password"])
        if user is None or not user.is_active:
            raise AuthenticationFailed("Invalid email or password")
        refresh = RefreshToken.for_user(user)
        return {
            "refresh" : str(refresh),
            "access" : str(refresh.access_token),
            "user" : UserSerializer(user).data,
        }



