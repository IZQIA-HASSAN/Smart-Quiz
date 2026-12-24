from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import UserSerializer , LoginSerializer , StudentSignupSerializer,HODCreateSerializer, InstituteAdminSignupSerializer ,TeacherCreateSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from rest_framework.generics import ListCreateAPIView
from rest_framework.throttling import AnonRateThrottle
from rest_framework.permissions import IsAuthenticated , AllowAny
from rest_framework import status
from .permissions import IsInstituteAdmin , IsDeptAdmin
from .models import User

class meView(APIView):
    permission_classes  = [IsAuthenticated]

    def get(self , request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class LoginView(TokenObtainPairView):
    permission_classes  = [AllowAny]
    serializer_class = LoginSerializer



class StudentSignupView(CreateAPIView):
    permission_classes  = [AllowAny]
    serializer_class = StudentSignupSerializer
    permission_classes = [AllowAny]
    throttle_classes = [AnonRateThrottle]

class InstituteAdminSignupView(APIView):
    """Public signup that bootstraps a new Institute and its first Institute Admin."""

    permission_classes = [AllowAny]
    throttle_classes = [AnonRateThrottle]

    def post(self, request):
        serializer = InstituteAdminSignupSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response(UserSerializer(user).data, status=status.HTTP_201_CREATED)


class HODListCreateView(ListCreateAPIView):
    """Institute Admin lists or assigns HODs (dept_admin) within their own institute."""

    serializer_class = HODCreateSerializer
    permission_classes = [IsInstituteAdmin]

    def get_queryset(self):
        return User.objects.filter(
            role="dept_admin",
            institute=self.request.user.institute,
        ).select_related("department")


class TeacherListCreateView(ListCreateAPIView):
    """HOD (dept_admin) lists or adds teachers within their own department."""

    serializer_class = TeacherCreateSerializer
    permission_classes = [IsDeptAdmin]

    def get_queryset(self):
        return User.objects.filter(
            role="teacher",
            department=self.request.user.department,
        )