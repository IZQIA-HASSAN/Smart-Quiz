from rest_framework import serializers
from .models import Quiz



# teacher creates and lst quizes
class quizSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = ["quiz_id" , "title" , "description" , "quiz_subject" , "quiz_marks" , "start_time" , "end_time" , "pass_percentage" , "is_published" , "created_at"]
        read_only_fields = ["id" , "created_at"]