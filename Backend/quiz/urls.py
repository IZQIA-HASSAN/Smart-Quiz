from django.urls import path
from .views import TeacherQuizListcreateview , QuizQuestionCreateView , Quizdetailview

urlpatterns = [
    path("teacher/quizes" , TeacherQuizListcreateview.as_view()),
    path("teacher/<int:quiz_id>/questions/" , QuizQuestionCreateView.as_view()),
    path("teacher/quizes/<int:quiz_id>/" , Quizdetailview.as_view()),
]