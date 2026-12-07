from django.shortcuts import render
from rest_framework import APIView
from rest_framework import Response
from .serializers import UserSerializer , LoginSerializer
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import AllowAny
from rest_framework.throttling import AnonRateThrottle

class meView(APIView):
    def get(self , request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class loginview(TokenObtainPairView):
    serializer_class = LoginSerializer



class StudentSignupView(CreateAPIView):
    serializer_class = StudentSignupSerializer
    permission_classes = [AllowAny]
    throttle_classes = [AnonRateThrottle]