from django.shortcuts import render
from users.permissions import isTeacher
from .models import Quiz
from .serializers import quizSerializer
from rest_framework import generics , status

# Create your views here.
# teacher can create and list quiz
class TeacherQuizListcreateview(generics.ListCreateAPIView):
    serializer_class =  quizSerializer
    permission_classes = [isTeacher]

    def get_queryset(self):
        return Quiz.objects.filter(teacher=self.request.user.teacher_profile)

    def perform_create(self,serializer):
        serializer.save(teacher=self.request.user.teacher_profile)



