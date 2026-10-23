from rest_framework import serializers
from .models import Quiz
from .models import questions , Choice



# teacher creates and lst quizes
class quizSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = ["quiz_id" , "title" , "description" , "quiz_subject" , "quiz_marks" , "start_time" , "end_time" , "pass_percentage" , "is_published" , "created_at"]
        read_only_fields = ["id" , "created_at"]

class ChoiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ["id" , "text" , "is_correct"]\


class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True)
    class Meta:
        model = questions
        fields = ["id" , "text" , "marks" , "choices"]

    def validate_choices(self , choices):
        if len(choices) < 2:
            raise serializers.ValidationError("At least two choices are required")
        correct = [c for c in choices if c["is_correct"]]
        if len(correct) !=1 :
         raise serializers.ValidationError("Exactly one choice must be correct")
        return choices