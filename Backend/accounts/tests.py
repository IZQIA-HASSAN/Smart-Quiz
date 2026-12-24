from django.urls import reverse
from rest_framework.test import APITestCase
from accounts.models import Role , User
from institutes.models import Institute , Department
from django.contrib.auth import get_user_model
from rest_framework import status

User = get_user_model()



class AuthTests(APITestCase):
    def setUp(self):
        self.inst = Institute.objects.create(name="ABCX" , slug="abc")
        self.dept = Department.objects.create(institute=self.inst , name="CS")
        self.student = User.objects.create_user(
        email="s@abc.com", password="StrongPass123", full_name="S",
        role=Role.STUDENT, institute=self.inst, department=self.dept,
        )

    def test_login_returns_tokens(self):
        r = self.client.post(reverse("login"), {"email": "s@abc.com", "password": "StrongPass123"})
        self.assertEqual(r.status_code, 200)
        self.assertIn("access", r.data)

    def test_login_wrong_password(self):
        r = self.client.post(reverse("login") , {"email":"s@abc.com" , "password":"nope"})
        self.assertEqual(r.status_code , 401)

    def test_me_requires_token(self):
     r = self.client.get(reverse("me"))
     self.assertEqual(r.status_code, 401)

    def test_signup_forces_student_role(self):
        r = self.client.post(reverse("signup"), {
            "email": "new@abc.com", "full_name": "New", "password": "StrongPass123",
            "join_code": self.dept.join_code, "role": "teacher",
        })
        self.assertEqual(r.status_code, 201)
        self.assertEqual(User.objects.get(email="new@abc.com").role, Role.STUDENT)

    def test_signup_bad_code(self):
        r = self.client.post(reverse("signup"), {
            "email": "x@abc.com", "full_name": "X", "password": "StrongPass123", "join_code": "WRONG",
        })
        self.assertEqual(r.status_code, 400)



class OnboardingViewTests(APITestCase):
    @classmethod
    def setUpTestData(cls):
        cls.other_institute = Institute.objects.create(name="Other uni")
        cls.other_dept = Department.objects.create(institute=cls.other_institute, name="Other Dept")

