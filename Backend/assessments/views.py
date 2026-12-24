from django.db import IntegrityError, transaction
from django.db.models import Count, Exists, OuterRef
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import (
    ListAPIView,
    ListCreateAPIView,
    RetrieveAPIView,
    RetrieveUpdateDestroyAPIView,
)
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import AttemptAnswer, Question, Quiz, QuizAttempt
from .permissions import IsStudent, IsTeacherOrDeptAdmin
from .serializers import (
    QuestionSerializer,
    QuizAttemptResultSerializer,
    QuizSerializer,
    QuizSubmitSerializer,
    StudentQuizDetailSerializer,
    StudentQuizListSerializer,
)


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def managed_quizzes(user):
    """Quizzes this teacher / dept admin may manage: their own department's."""
    return (
        Quiz.objects.filter(semester__department=user.department)
        .select_related("semester")
        .annotate(question_count=Count("questions"))
    )


def ensure_no_attempts(quiz):
    """Block changes that would corrupt or delete students' recorded results."""
    if QuizAttempt.objects.filter(quiz=quiz).exists():
        raise ValidationError(
            {"detail": "Students have already attempted this quiz, so it can't be changed."}
        )


# --------------------------------------------------------------------------
# Teacher / department admin: quizzes
# --------------------------------------------------------------------------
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

    def perform_update(self, serializer):
        new_semester = serializer.validated_data.get("semester")
        if new_semester and new_semester != serializer.instance.semester:
            ensure_no_attempts(serializer.instance)  # moving it would orphan results
        serializer.save()

    def perform_destroy(self, instance):
        ensure_no_attempts(instance)  # deleting cascades and wipes results
        instance.delete()


class QuizPublishView(APIView):
    """POST /quizzes/<id>/publish/ - checks the quiz is ready, then publishes it."""

    permission_classes = [IsTeacherOrDeptAdmin]

    def post(self, request, pk):
        quiz = get_object_or_404(managed_quizzes(request.user), pk=pk)

        if quiz.is_published:
            return Response(
                {"detail": "This quiz is already published."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        questions = list(quiz.questions.prefetch_related("options"))
        problems = []

        if not questions:
            problems.append("The quiz has no questions.")
        for q in questions:
            options = list(q.options.all())
            if len(options) < 2:
                problems.append(f"Question {q.id} needs at least 2 options.")
            if sum(1 for o in options if o.is_correct) != 1:
                problems.append(f"Question {q.id} needs exactly one correct option.")
        if quiz.start_time and quiz.end_time and quiz.end_time <= quiz.start_time:
            problems.append("End time must be after start time.")

        if problems:
            return Response(
                {"detail": "Quiz is not ready to publish.", "problems": problems},
                status=status.HTTP_400_BAD_REQUEST,
            )

        quiz.is_published = True
        quiz.save(update_fields=["is_published", "updated_at"])
        return Response({"id": quiz.id, "is_published": True})


# --------------------------------------------------------------------------
# Teacher / department admin: questions
# --------------------------------------------------------------------------
class QuestionListCreateView(ListCreateAPIView):
    serializer_class = QuestionSerializer
    permission_classes = [IsTeacherOrDeptAdmin]

    def get_quiz(self):
        return get_object_or_404(
            managed_quizzes(self.request.user), pk=self.kwargs["quiz_id"]
        )

    def get_queryset(self):
        return Question.objects.filter(quiz=self.get_quiz()).prefetch_related("options")

    def perform_create(self, serializer):
        quiz = self.get_quiz()
        ensure_no_attempts(quiz)  # a new question would change everyone's total
        serializer.save(quiz=quiz)


class QuestionDetailView(RetrieveUpdateDestroyAPIView):
    serializer_class = QuestionSerializer
    permission_classes = [IsTeacherOrDeptAdmin]

    def get_queryset(self):
        return Question.objects.filter(
            quiz__semester__department=self.request.user.department
        ).select_related("quiz").prefetch_related("options")

    def perform_update(self, serializer):
        ensure_no_attempts(serializer.instance.quiz)  # options get recreated
        serializer.save()

    def perform_destroy(self, instance):
        ensure_no_attempts(instance.quiz)
        instance.delete()


# --------------------------------------------------------------------------
# Student
# --------------------------------------------------------------------------
def available_student_quizzes(user):
    """Published quizzes of the student's own semester, flagged if attempted."""
    attempts_subquery = QuizAttempt.objects.filter(quiz=OuterRef("pk"), student=user)
    return (
        Quiz.objects.filter(
            semester=user.semester,
            semester__department=user.department,
            is_published=True,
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

    @staticmethod
    def _bad(message):
        return Response({"detail": message}, status=status.HTTP_400_BAD_REQUEST)

    def post(self, request, pk):
        quiz = get_object_or_404(available_student_quizzes(request.user), pk=pk)

        if QuizAttempt.objects.filter(quiz=quiz, student=request.user).exists():
            return self._bad("You have already attempted this quiz.")

        # the quiz window is enforced on the server, never by the browser
        now = timezone.now()
        if quiz.start_time and now < quiz.start_time:
            return self._bad("This quiz has not started yet.")
        if quiz.end_time and now > quiz.end_time:
            return self._bad("This quiz has closed.")

        serializer = QuizSubmitSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        questions = {
            q.id: q
            for q in Question.objects.filter(quiz=quiz).prefetch_related("options")
        }
        if not questions:
            return self._bad("This quiz has no questions.")

        seen_questions = set()
        answer_rows = []
        score = 0

        for item in serializer.validated_data["answers"]:
            q_id = item["question_id"]
            opt_id = item["option_id"]

            if q_id in seen_questions:
                return self._bad(f"Duplicate answer for question {q_id}.")
            seen_questions.add(q_id)

            question = questions.get(q_id)
            if not question:
                return self._bad(f"Question {q_id} does not belong to this quiz.")

            option = next((o for o in question.options.all() if o.id == opt_id), None)
            if not option:
                return self._bad(f"Option {opt_id} does not belong to question {q_id}.")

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
                        AttemptAnswer(attempt=attempt, question=q, selected_option=opt)
                        for q, opt in answer_rows
                    ]
                )
        except IntegrityError:
            # two simultaneous submits: the unique (quiz, student) constraint stops the 2nd
            return self._bad("You have already attempted this quiz.")

        return Response(
            QuizAttemptResultSerializer(attempt).data, status=status.HTTP_201_CREATED
        )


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