from django.shortcuts import render
from users.permissions import isTeacher
from rest_framework.permissions import IsAuthenticated
from .models import Quiz
from .serializers import quizSerializer , QuestionSerializer
from rest_framework import generics , status
from .models import questions
from django.shortcuts import get_object_or_404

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
    permission_classes = [IsAuthenticated, isTeacher]

    def get_quiz(self):
        return get_object_or_404(
            Quiz,
            id=self.kwargs["quiz_id"],
            teacher=self.request.user.teacher_profile,
        )

    def get_queryset(self):
        return questions.objects.filter(quiz=self.get_quiz())

    def perform_create(self, serializer):
        serializer.save(quiz=self.get_quiz())
