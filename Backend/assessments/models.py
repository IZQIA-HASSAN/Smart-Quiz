from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q



class Quiz(models.Model):
    semester = models.ForeignKey(
        "institutes.Semester", on_delete=models.CASCADE, related_name="quizzes"
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name="quizzes_created",
    )
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    duration_minutes = models.PositiveIntegerField(default=30)
    start_time = models.DateTimeField(null=True, blank=True)
    end_time = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "quizzes"

    def clean(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValidationError("End time must be after start time.")

    def __str__(self):
        return f"{self.title} ({self.semester})"


class Question(models.Model):
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    text = models.TextField()
    marks = models.PositiveSmallIntegerField(default=1)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]

    def __str__(self):
        return self.text[:50]


class Option(models.Model):
    question = models.ForeignKey(
        Question, on_delete=models.CASCADE, related_name="options"
    )
    text = models.CharField(max_length=500)
    is_correct = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["question"],
                condition=Q(is_correct=True),
                name="one_correct_option_per_question",
            )
        ]

    def __str__(self):
        return self.text[:50]


class QuizAttempt(models.Model):
    quiz = models.ForeignKey("Quiz" , on_delete=models.CASCADE , related_name="attempts")
    student= models.ForeignKey(settings.AUTH_USER_MODEL , on_delete=models.CASCADE , related_name="quiz_attempts")
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    submitted_at = models.DateTimeField(auto_now_add=True)
    total_questions = models.PositiveIntegerField(default=0)


    class Meta:
        constraints=[
            models.UniqueConstraint(
              fields = ["quiz" , "student"],
              name="unique_quiz_attempt_per_student"  
            )
        ]

    def __str__(self):
        return f"{self.student} - {self.quiz} ({self.score}/{self.total_questions})"


class AttemptAnswer(models.Model):
    attempt = models.ForeignKey(
        QuizAttempt, on_delete=models.CASCADE, related_name="answers"
    )
    question = models.ForeignKey("Question", on_delete=models.CASCADE)
    selected_option = models.ForeignKey(
        "Option", on_delete=models.CASCADE
    )  # rename to "Choice" if needed

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "question"],
                name="unique_attempt_question_answer",
            )
        ]