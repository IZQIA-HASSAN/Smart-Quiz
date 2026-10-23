from django.urls import path
from .views import TeacherQuizListcreateview , QuizQuestionCreateView

urlpatterns = [
    path("teacher/quizes" , TeacherQuizListcreateview.as_view()),
    path("teacher/<int:quiz_id>/questions/" , QuizQuestionCreateView.as_view()),
]