from django.urls import path
from .views import (
    QuestionDetailView,
    QuestionListCreateView,
    QuizDetailView,
    QuizListCreateView,
    StudentAttemptListView,
    StudentQuizDetailView,
    StudentQuizListView,
    StudentQuizSubmitView,
    StudentQuizSubmitView,
    QuizPublishView,
    
)

urlpatterns = [
    path("quizzes/", QuizListCreateView.as_view(), name="quiz-list"), #working
    path("quizzes/<int:pk>/", QuizDetailView.as_view(), name="quiz-detail"), #working 
    path("quizzes/<int:quiz_id>/questions/", QuestionListCreateView.as_view(), name="question-list"),  #working but need to cover
    path("questions/<int:pk>/", QuestionDetailView.as_view(), name="question-detail"),#working but need to cover


    path("student/quizzes/", StudentQuizListView.as_view(), name="student-quiz-list"), #working
    path("student/quizzes/<int:pk>/", StudentQuizDetailView.as_view(), name="student-quiz-detail"), #working
    path("student/quizzes/<int:pk>/submit/", StudentQuizSubmitView.as_view(), name="student-quiz-submit"), #working 
    path("student/attempts/", StudentAttemptListView.as_view(), name="student-attempt-list"), #working

    path("quizzes/<int:pk>/publish/", QuizPublishView.as_view(), name="quiz-publish"), #working
]