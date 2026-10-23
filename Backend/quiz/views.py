from django.shortcuts import render
from users.permissions import isTeacher
from rest_framework.permissions import IsAuthenticated
from .models import Quiz
from .serializers import quizSerializer , QuestionSerializer
from rest_framework import generics , status
from .models import questions

# Create your views here.
# teacher can create and list quiz
class TeacherQuizListcreateview(generics.ListCreateAPIView):
    serializer_class =  quizSerializer
    permission_classes = [isTeacher]

    def get_queryset(self):
        return Quiz.objects.filter(teacher=self.request.user.teacher_profile)

    def perform_create(self,serializer):
        serializer.save(teacher=self.request.user.teacher_profile)


class QuizQuestionCreateView(generics.ListCreateAPIView):
    serializer_class = QuestionSerializer
    permission_classes = [IsAuthenticated , isTeacher]
    def get_queryset(self):
        quiz_id = self.kwargs.get("quiz_id")
        return questions.objects.filter(quiz_id=quiz_id , quiz__teacher=self.request.user.teacher_profile)


    def  perform_create(self , serializer):
        quiz_id = self.kwargs.get("quiz_id")
        quiz = Quiz.objects.filter(quiz_id=quiz_id  , teacher = self.request.user.teacher_profile)
        serializer.save(quiz=quiz)
