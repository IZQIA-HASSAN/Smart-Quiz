from django.db.models import Count, Exists, OuterRef
from django.shortcuts import get_object_or_404
from rest_framework.generics import (
    ListCreateAPIView,
    RetrieveUpdateDestroyAPIView,
)
from django.db import IntegrityError, transaction
from rest_framework.generics import ListAPIView, RetrieveAPIView

from .models import Question, Quiz
from .permissions import IsTeacherOrDeptAdmin
from .serializers import QuestionSerializer, QuizSerializer
from .models import AttemptAnswer, Option, Question, Quiz, QuizAttempt
from .serializers import (
    QuizAttemptResultSerializer,
    QuizSubmitSerializer,
    StudentQuizDetailSerializer,
    StudentQuizListSerializer,
)
from .permissions import IsStudent
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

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


def available_student_quizzes(user):
    attempts_subquery = QuizAttempt.objects.filter(
        quiz=OuterRef("pk"), student=user
    )
    return (
        Quiz.objects.filter(
            semester__department=user.department,
            semester=user.semester,
        )
        .select_related("semester")
        .annotate(
            question_count=Count("questions", distinct=True),
            already_attempted=Exists(attempts_subquery),
        )
    )


class StudentQuizListView(ListAPIView):
    serializer_class = StudentQuizListSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return available_student_quizzes(self.request.user)


class StudentQuizDetailView(RetrieveAPIView):
    serializer_class = StudentQuizDetailSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return available_student_quizzes(self.request.user).prefetch_related(
            "questions__options"
        )


class StudentQuizSubmitView(APIView):
    permission_classes = [IsStudent]

    def post(self, request, pk):
        quiz = get_object_or_404(available_student_quizzes(request.user), pk=pk)

        if QuizAttempt.objects.filter(quiz=quiz, student=request.user).exists():
            return Response(
                {"detail": "You have already attempted this quiz."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = QuizSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        questions = {
            q.id: q
            for q in Question.objects.filter(quiz=quiz).prefetch_related("options")
        }
        if not questions:
            return Response(
                {"detail": "This quiz has no questions."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        seen_questions = set()
        answer_rows = []
        score = 0

        for item in serializer.validated_data["answers"]:
            q_id = item["question_id"]
            opt_id = item["option_id"]

            if q_id in seen_questions:
                return Response(
                    {"detail": f"Duplicate answer for question {q_id}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
            seen_questions.add(q_id)

            question = questions.get(q_id)
            if not question:
                return Response(
                    {"detail": f"Question {q_id} does not belong to this quiz."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            option = next((o for o in question.options.all() if o.id == opt_id), None)
            if not option:
                return Response(
                    {"detail": f"Option {opt_id} does not belong to question {q_id}."},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            if option.is_correct:
                score += 1
            answer_rows.append((question, option))

        try:
            with transaction.atomic():
                attempt = QuizAttempt.objects.create(
                    quiz=quiz,
                    student=request.user,
                    score=score,
                    total_questions=len(questions),
                )
                AttemptAnswer.objects.bulk_create(
                    [
                        AttemptAnswer(
                            attempt=attempt, question=q, selected_option=opt
                        )
                        for q, opt in answer_rows
                    ]
                )
        except IntegrityError:
            return Response(
                {"detail": "You have already attempted this quiz."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = QuizAttemptResultSerializer(attempt)
        return Response(result.data, status=status.HTTP_201_CREATED)


class StudentAttemptListView(ListAPIView):
    serializer_class = QuizAttemptResultSerializer
    permission_classes = [IsStudent]

    def get_queryset(self):
        return (
            QuizAttempt.objects.filter(student=self.request.user)
            .select_related("quiz")
            .prefetch_related("answers__selected_option")
            .order_by("-submitted_at")
        )