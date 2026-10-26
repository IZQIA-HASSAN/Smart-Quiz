from rest_framework.test import APITestCase
from django.contrib.auth import get_user_model
from teachers.models import Teacherprofile
from students.models import Studentprofile
from .models import Quiz, attempt, questions, Choice


User = get_user_model()

class QuizAPItest(APITestCase):

    def setUp(self):
        # Teacher: added is_staff=True to satisfy permission checks
        self.teacher_user = User.objects.create_user(
            username="teacher1", 
            password="Admin123@@", 
            email="teacher1@example.com",
            is_staff=True
        )
        self.teacher = Teacherprofile.objects.create(user=self.teacher_user)
        
        # Student
        self.student_user = User.objects.create_user(
            username="student1", 
            password="Admin123@@", 
            email="student1@example.com"
        )
        self.student = Studentprofile.objects.create(user=self.student_user, name="ali")

        # A published quiz with one question
        self.quiz = Quiz.objects.create(
            teacher=self.teacher, 
            title="Geo", 
            description="Capitals", 
            quiz_subject="Geography", 
            quiz_marks=5, 
            duration_minutes=10, 
            is_published=True
        )
        self.question = questions.objects.create(quiz=self.quiz, text="Capital of france", marks=5)
        self.london = Choice.objects.create(questions=self.question, text="london", is_correct=False)
        self.paris = Choice.objects.create(questions=self.question, text="paris", is_correct=False)

    # Permissions
    def test_student_cannot_list_teacher_quizes(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get("/api/teacher/quizes/")
        self.assertEqual(response.status_code, 403)

    