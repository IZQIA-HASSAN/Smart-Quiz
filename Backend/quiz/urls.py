from django.urls import path
from .views import TeacherQuizListcreateview

urlpatterns = [
    path("teacher/quizes" , TeacherQuizListcreateview.as_view()),
]