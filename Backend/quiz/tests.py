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
            role="teacher"
        )
        self.teacher = Teacherprofile.objects.create(user=self.teacher_user)
        
        # Student
        self.student_user = User.objects.create_user(
            username="student1", 
            password="Admin123@@", 
            email="student1@example.com",
            role="student"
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
        self.paris = Choice.objects.create(questions=self.question, text="paris", is_correct=True)

    # Permissions
    def test_student_cannot_list_teacher_quizes(self):
        self.client.force_authenticate(user=self.student_user)
        response = self.client.get("/api/teacher/quizes/")
        self.assertEqual(response.status_code, 403)

    def not_token_gets_404(self):
        response = self.client("/api/teacher/quizes/")
        self.assertEqual(response.status_code , 401)

    def test_teacher_can_create_quiz(self):
        self.client.force_authenticate(user=self.teacher_user)
        data = {
            "title":"Math",
            "description":"Basics",
            "quiz_subject":"Math",
            "quiz_marks":10,
            "duration_minutes":20,
        }
        response = self.client.post("/api/teacher/quizes/" , data ,  format="json")
        self.assertEqual(response.status_code , 201)
        self.assertTrue(Quiz.objects.filter(title="Math").exists())


    def test_teacher_can_add_a_question_with_chioces(self):
        self.client.force_authenticate(user=self.teacher_user)
        data = {
            "text" : "2+2=?",
            "marks" : 5,
            "choices" : [
                {"text" :3 , "is_correct":False},
                {"text" :4 , "is_correct":True},
            ],
        }
        response = self.client.post(f"/api/teacher/{self.quiz.id}/questions/" , data , format="json")
        self.assertEqual(response.status_code ,  201)
        self.assertEqual(Choice.objects.filter(questions__text="2+2=?").count() , 2)


    def test_a_question_with_2_correct_choices_is_rejected(self):
        self.client.force_authenticate(user=self.teacher_user)
        data = {
            "text" : "Bad question",
            "marks":5,
            "choices" :[
                {"text":"yup" , "is_correct":True},
                {"text":"yupies" , "is_correct":True}
            ],
        }
        response = self.client.post(f"/api/teacher/{self.quiz.id}/questions/" , data , format="json")
        self.assertEqual(response.status_code , 400)

    def test_question_with_only_one_choice_rejected(self):
        self.client.force_authenticate(user=self.teacher_user)
        data = {
            "text" : "Bad question",
            "marks":5,
            "choices" :[
                {"text":"yup" , "is_correct":True}   
            ],
        }
        response = self.client.post(f"/api/teacher/{self.quiz.id}/questions/" , data , format="json")
        self.assertEqual(response.status_code , 400)
        self.assertFalse(questions.objects.filter(text="Bad question").exists())

    
        
    
    