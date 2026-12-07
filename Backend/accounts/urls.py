from django.urls import path
from .views import StudentSignupView, meView

urlpatterns = [
    path("me/" , meView.as_view() , name="me")  ,
    path("signup/", StudentSignupView.as_view(), name="signup")
    
]