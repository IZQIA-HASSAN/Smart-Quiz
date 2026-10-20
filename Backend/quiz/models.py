from django.db import models
from django.conf import settings  

# Create your models here.
class Quiz(models.Model):
    quiz_id = models.IntegerField()
    quiz_subject = models.CharField(max_length=150)
    quiz_marks = models.IntegerField()
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=500)
    start_time = models.DateTimeField(null=True , blank=True)
    end_time = models.DateTimeField(null=True , blank=True)
    pass_percentage = models.PositiveIntegerField(default=50)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title}"

    

class questions(models.Model):
    class Question_type(models.TextChoices):
        MCQ = "mcq" , "Multiple choice"
        TRUE_FALSE = "tf" , "True / False"

    quiz = models.ForeignKey(
        Quiz  ,on_delete=models.CASCADE , related_name="questions"
    )
    text = models.TextField()
    question_type = models.CharField(max_length=10 , choices=Question_type.choices , default=Question_type.MCQ)
    explanation = models.TextField(blank=True , help_text="shown after submissoin of quiz")


    class Meta:
        ordering = ["id"]  


class Choice(models.Model):
    questions = models.ForeignKey(questions , on_delete=models.CASCADE , related_name="choices")
    text = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text    

class attempt(models.Model):
    class status(models.TextChoices):
        IN_PROGRESS =  "in_progress" , "In Progress"
        SUBMITTED = "submitted" , "Submitted"

    quiz = models.ForeignKey(Quiz , on_delete=models.CASCADE , related_name="attempts")
    student = models.ForeignKey(settings.AUTH_USER_MODEL , on_delete=models.CASCADE , related_name="quiz_attempts" , limit_choices_to={"role" : "student"})
    attempt_number = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=15 , choices= status.choices , default=status.IN_PROGRESS)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    score = models.PositiveIntegerField(default=0)
    total_marks = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-starting_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["quiz" , "student" , "attempt_number"],
                name = "unique_attempt_number"
            )
        ]

    def __str__(self):
        return f"{self.student.username} - {self.quiz.title} - {self.attempt_number}"

    @property
    def percentage(self):
        if not self.total_marks:
            return 0
        return round(self.score / self.total_marks * 100)

    @property
    def passed(self):
        return self.percentage > self.quiz.pass_percentage
             
