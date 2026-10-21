from rest_framework import serializers
from .models import User
from students.models import Studentprofile
from teachers.models import Teacherprofile
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id" , "username" , "email" , "first_name" , "last_name" , "role")
        read_only_fields = fields
    

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True , min_length=8)
    confirm_password = serializers.CharField(write_only=True )
    role = serializers.ChoiceField(choices=["student" , "teacher"])

    class Meta:
        model = User
        fields = ("username" , "email" , "first_name" , "last_name" , "password"  , "confirm_password"  , "role")

    def validate_email(self , value):
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Email is already registered")
        return value.lower()

    def validate(self, attrs):
        if attrs["password"] != attrs.pop["confirm_password"]:
            raise serializers.ValidationError("Confirm password and password does not match")
        validate_password(attrs["password"])
        return attrs

    def create(self, validated_data):
        user = User.objects.create_user(**validated_data)
        if user.role == User.role.TEACHER:
            Teacherprofile.objects.get_or_create(user = user)
        else:
            Studentprofile.objects.get_or_create(user=user)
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



