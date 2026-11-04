from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import Studentprofile
from rest_framework.test import APITestCase


User = get_user_model()


class StudentAPItest(APITestCase):

    def setUp(self):
        self.student_user = User.objects.create(
           username="student1", 
           password="Admin123@@", 
           email="student@example.com",
           role="student"
            
        )
        self.student = Studentprofile.objects.create(user=self.student_user)
        

