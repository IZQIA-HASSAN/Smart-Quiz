from django.urls import path

from .views import (
    QuestionDetailView,
    QuestionListCreateView,
    QuizDetailView,
    QuizListCreateView,
)

urlpatterns = [
    path("quizzes/", QuizListCreateView.as_view(), name="quiz-list"),
    path("quizzes/<int:pk>/", QuizDetailView.as_view(), name="quiz-detail"),
    path("quizzes/<int:quiz_id>/questions/", QuestionListCreateView.as_view(), name="question-list"),
    path("questions/<int:pk>/", QuestionDetailView.as_view(), name="question-detail"),
]