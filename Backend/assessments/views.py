from django.db.models import Count
from django.shortcuts import get_object_or_404
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)

from .models import Question, Quiz
from .permissions import IsTeacherOrDeptAdmin
from .serializers import QuestionSerializer, QuizSerializer


def managed_quizzes(user):
    """Quizzes this teacher / dept admin may manage: their own department's."""
    return (
        Quiz.objects.filter(semester__department=user.department)
        .select_related("semester")
        .annotate(question_count=Count("questions"))
    )


class QuizListCreateView(ListCreateAPIView):
    serializer_class = QuizSerializer
    permission_classes = [IsTeacherOrDeptAdmin]

    def get_queryset(self):
        return managed_quizzes(self.request.user)

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class QuizDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = QuizSerializer
    permission_classes = [IsTeacherOrDeptAdmin]

    def get_queryset(self):
        return managed_quizzes(self.request.user)


class QuestionListCreateView(ListCreateAPIView):
    serializer_class = QuestionSerializer
    permission_classes = [IsTeacherOrDeptAdmin]

    def get_quiz(self):
        return get_object_or_404(
            managed_quizzes(self.request.user), pk=self.kwargs["quiz_id"]
        )

    def get_queryset(self):
        return (
            Question.objects.filter(quiz=self.get_quiz())
            .prefetch_related("options")
        )

    def perform_create(self, serializer):
        serializer.save(quiz=self.get_quiz())


class QuestionDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = QuestionSerializer
    permission_classes = [IsTeacherOrDeptAdmin]

    def get_queryset(self):
        return Question.objects.filter(
            quiz__semester__department=self.request.user.department
        ).prefetch_related("options")