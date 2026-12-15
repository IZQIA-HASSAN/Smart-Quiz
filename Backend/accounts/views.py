from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from .serializers import UserSerializer , LoginSerializer , StudentSignupSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from rest_framework.throttling import AnonRateThrottle
from rest_framework.permissions import IsAuthenticated , AllowAny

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

