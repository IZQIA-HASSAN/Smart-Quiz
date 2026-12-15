from django.urls import path
from .views import StudentSignupView, meView , LoginView
from rest_framework_simplejwt.views import TokenRefreshView


urlpatterns = [
    path("me/ " , meView.as_view() , name="me")  ,
    path("login/", LoginView.as_view(), name="login"),
    path("signup/", StudentSignupView.as_view(), name="signup")
    
]