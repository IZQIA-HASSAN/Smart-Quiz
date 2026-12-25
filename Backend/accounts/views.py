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
from .models import User , Role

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
    permission_classes = [IsInstituteAdmin]

    def get_serializer_class(self):
        return HODCreateSerializer if self.request.method == "POST" else UserSerializer

    def get_queryset(self):
        return (
            User.objects.filter(role=Role.DEPT_ADMIN, institute=self.request.user.institute)
            .select_related("department")
            .order_by("id")
        )


class TeacherListCreateView(ListCreateAPIView):
    permission_classes = [IsDeptAdmin]

    def get_serializer_class(self):
        return TeacherCreateSerializer if self.request.method == "POST" else UserSerializer

    def get_queryset(self):
        return (
            User.objects.filter(role=Role.TEACHER, department=self.request.user.department)
            .order_by("id")
        )