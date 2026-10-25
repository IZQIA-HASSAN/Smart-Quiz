from django.db import models
from django.conf import settings  
from django.utils import timezone
from teachers.models import Teacherprofile
from students.models import Studentprofile
from django.db.models import Sum
from datetime import timedelta

# Create your models here.
# Quiz model

class Quiz(models.Model):
    teacher = models.ForeignKey(Teacherprofile , on_delete=models.CASCADE , related_name="quizes" , blank=False)
    # quiz_id = models.IntegerField() //removing it cuz id does automatically does that 
    quiz_subject = models.CharField(max_length=150)
    quiz_marks = models.IntegerField()
    title = models.CharField(max_length=200)
    description = models.CharField(max_length=500)
    start_time = models.DateTimeField(null=True , blank=True)
    end_time = models.DateTimeField(null=True , blank=True)
    duration_minutes = models.PositiveIntegerField(default=20)
    pass_percentage = models.PositiveIntegerField(default=50)
    created_at = models.DateTimeField(auto_now_add=True)
    is_published = models.BooleanField(default=False)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.title}"


# questions model

class questions(models.Model):
    class Question_type(models.TextChoices):
        MCQ = "mcq" , "Multiple choice"
        TRUE_FALSE = "tf" , "True / False"

    quiz = models.ForeignKey(
        Quiz  ,on_delete=models.CASCADE , related_name="questions"
    )
    marks = models.PositiveIntegerField(default=1)
    text = models.TextField()
    question_type = models.CharField(max_length=10 , choices=Question_type.choices , default=Question_type.MCQ)
    explanation = models.TextField(blank=True , help_text="shown after submissoin of quiz")


    class Meta:
        ordering = ["id"]  

    def __str__(self):
        return self.text[:50]


#choice model
 
class Choice(models.Model):
    questions = models.ForeignKey(questions , on_delete=models.CASCADE , related_name="choices")
    text = models.CharField(max_length=300)
    is_correct = models.BooleanField(default=False)

    def __str__(self):
        return self.text  



    
#attempt model

class attempt(models.Model):
    class Status(models.TextChoices):
        IN_PROGRESS =  "in_progress" , "In Progress"
        SUBMITTED = "submitted" , "Submitted"

    quiz = models.ForeignKey(Quiz , on_delete=models.CASCADE , related_name="attempts")
    student = models.ForeignKey(Studentprofile , on_delete=models.CASCADE , related_name="quiz_attempts" )
    attempt_number = models.PositiveIntegerField(default=1)
    status = models.CharField(max_length=15 , choices= Status.choices , default=Status.IN_PROGRESS)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    score = models.PositiveIntegerField(default=0)
    total_marks = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["-started_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["quiz" , "student" , "attempt_number"],
                name = "unique_attempt_number"
            )
        ]

    def __str__(self):
        return f"{self.student.name}-{self.quiz.title} #{self.attempt_number}"

    @property
    def percentage(self):
        if not self.total_marks:
            return 0
        return round(self.score / self.total_marks * 100)

    @property
    def passed(self):
        return self.percentage >= self.quiz.pass_percentage

    def submit(self):
        "submit quiz and close"

        score = 0
        for answer in self.answers.select_related("selected_choice" , "questions"):
            correct = bool(answer.selected_choice and answer.selected_choice.is_correct)
            answer.is_correct = correct
            answer.marks_awarded = answer.questions.marks if correct else 0
            answer.save(update_fields=["is_correct" , "marks_awarded"])
            score += answer.marks_awarded  

        self.score = score
        self.total_marks = self.quiz.questions.aggregate(total=Sum("marks"))["total"] or 0
        self.status = self.Status.SUBMITTED
        self.submitted_at = timezone.now()
        self.save()

    @property
    def deadline(self):
        return self.started_at + timedelta(minutes=self.quiz.duration_minutes)

             




# Answer model
class Answer(models.Model):
    attempt = models.ForeignKey(attempt , on_delete=models.CASCADE , related_name="answers")
    questions = models.ForeignKey(questions , on_delete=models.CASCADE , related_name="answers")
    selected_choice = models.ForeignKey(Choice , on_delete=models.SET_NULL ,null=True , blank=True)
    is_correct = models.BooleanField(default=False)
    marks_awarded = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["attempt", "questions"], name="one_answer_per_question"
            )
        ]

    def __str__(self):
        return f"{self.attempt} "
