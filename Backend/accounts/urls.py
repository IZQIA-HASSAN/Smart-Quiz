from django.urls import path
from .views import StudentSignupView, meView , LoginView , InstituteAdminSignupView , HODListCreateView , TeacherListCreateView
from rest_framework_simplejwt.views import TokenRefreshView


urlpatterns = [
    path("me/" , meView.as_view() , name="me")  ,
    path("login/", LoginView.as_view(), name="login"),#working
    path("signup/", StudentSignupView.as_view(), name="signup"),
    path("institute/signup/", InstituteAdminSignupView.as_view(), name="institute-signup"), #working
    path("hods/", HODListCreateView.as_view(), name="hod-list-create"), #working
    path("teachers/", TeacherListCreateView.as_view(), name="teacher-list-create"),
    
]