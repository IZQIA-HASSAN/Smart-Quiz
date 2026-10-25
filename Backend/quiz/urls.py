from django.urls import path
from .views import TeacherQuizListcreateview , QuizQuestionCreateView ,SaveAnswerView, Quizdetailview ,SubmitQuizView , MyResultView , QuizResultView , StartQuizView

urlpatterns = [
    path("teacher/quizes/" , TeacherQuizListcreateview.as_view()),
    path("teacher/<int:quiz_id>/questions/" , QuizQuestionCreateView.as_view()),
    path("teacher/quizes/<int:quiz_id>/" , Quizdetailview.as_view()),

    path("student/quizes/<int:quiz_id>/submit/" ,SubmitQuizView.as_view()),
    path("student/results/" ,MyResultView.as_view()),

    path("student/quizes/<int:quiz_id>/results/" ,QuizResultView.as_view()),
    path("student/quizes/<int:quiz_id>/start/" ,StartQuizView.as_view()),

    path("student/quizes/<int:quiz_id>/answer/" , SaveAnswerView.as_view())
]