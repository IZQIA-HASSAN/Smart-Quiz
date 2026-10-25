from django.shortcuts import render
from django.db import transaction
from users.permissions import isTeacher , isStudent
from rest_framework.permissions import IsAuthenticated
from .models import Quiz , attempt , Choice , Answer
from .serializers import quizSerializer , QuestionSerializer , SubmitQuizSerializer , ResultSerializer
from rest_framework import generics , status
from .models import questions
from django.shortcuts import get_object_or_404
from rest_framework.exceptions import ValidationError
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db import IntegrityError
from datetime import timedelta ,timezone



# Create your views here.
# teacher can create and list quiz

GRACE = timedelta(seconds=15) 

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

# a teacher can view , update and delete their quiz as well

class Quizdetailview(generics.RetrieveUpdateDestroyAPIView):
    serializer_class = quizSerializer
    permission_classes = [IsAuthenticated , isTeacher]
    lookup_url_kwarg = "quiz_id"

    def get_queryset(self):
       return Quiz.objects.filter(teacher=self.request.user.teacher_profile)

    def perform_destroy(self, instance):
        if instance.attempts.exists():
         raise ValidationError("Cannot delete a quiz that student has aready attempted")

# timer start view

class StartQuizView(APIView):
    permission_classes = [IsAuthenticated , isStudent]

    def post(self , request , quiz_id):
        quiz = get_object_or_404(Quiz , id=quiz_id , is_published=True)
        student = request.user.student_profile

        current = attempt.objects.filter(quiz=quiz , student=student).first()
        if current and current.status == attempt.Status.SUBMITTED:
            raise ValidationError("You hacve already submitted the quiz")

        if current is None:
            current = attempt.objects.create(quiz=quiz , student=student , attempt_number=1)

        now = timezone.now()
        remaining = max(0 , int((current.deadline-now).total_seconds()))
        qs = quiz.questions.prefetch_related("choices")

        return Response({
            "attempt_id" : current.id,
            "started_at" : current.started_at,
            "deadline" : current.deadline,
            "server_time":now,
            "remaining_time" :remaining,
            "questions" : QuestionSerializer(qs , many=True).data,
        }, status=201)

        


class SubmitQuizView(APIView):
    permission_classes = [IsAuthenticated , isStudent]

    def post(self , request , quiz_id):
        quiz = get_object_or_404(Quiz , id=quiz_id , is_published=True)
        student = request.user.student_profile

        current = attempt.objects.filter(quiz=quiz , student=student , status=attempt.Status.IN_PROGRESS).first()
        if current is None:
            raise ValidationError("start the quiz first , or you have already submitted it")

        if timezone.now() > current.deadline + GRACE:
            current.submit()
            raise ValidationError("Time is up your attempt was closed")

        # a student can just add only one attempt
        if attempt.objects.filter(quiz=quiz , student=student).exists():
            raise ValidationError("You already have attempted this quiz once. Sorry we can not proceed")

        serializer = SubmitQuizSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
         with transaction.atomic():
            
            new_attempt = attempt.objects.create(quiz=quiz , student=student , attempt_number=1)

            for item in serializer.validated_data["answers"]:
                question = get_object_or_404(questions, id=item["question"] , quiz=quiz)
                choice = None
                if item.get("selected_choice"):
                    choice = get_object_or_404(Choice , id=item["selected_choice"] , questions=question)
                Answer.objects.update_or_create(
                    attempt=new_attempt , questions=question,
                    defaults={"selected_choice":choice},
                )
            current.submit()
         return Response(ResultSerializer(current).data , status=201)
        except IntegrityError:
            raise ValidationError("you have already attempted the quiz")



class MyResultView(generics.ListAPIView):
    serializer_class = ResultSerializer
    permission_classes = [IsAuthenticated , isStudent]

    def get_queryset(self):
        return (self.request.user.student_profile.quiz_attempts.filter(status=attempt.Status.SUBMITTED)).select_related("quiz" , "student")


class QuizResultView(generics.ListAPIView):
    serializer_class = ResultSerializer
    permission_classes = [IsAuthenticated , isTeacher]

    def get_queryset(self):
        quiz = get_object_or_404(
            Quiz , id=self.kwargs["quiz_id"] , teacher=self.request.user.teacher_profile
        )
        return quiz.attempts.filter(status=attempt.Status.SUBMITTED).select_related("quiz" , "student")




    

