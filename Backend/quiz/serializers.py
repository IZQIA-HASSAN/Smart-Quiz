from rest_framework import serializers
from .models import Quiz
from .models import questions , Choice , attempt



# teacher creates and lst quizes
class quizSerializer(serializers.ModelSerializer):
    class Meta:
        model = Quiz
        fields = ["id"  , "title" , "description" , "quiz_subject" , "quiz_marks" , "start_time" , "end_time" , "pass_percentage" , "is_published" , "created_at" , "duration_minutes"]
        read_only_fields = ["id" , "created_at"]


# ---teacher question & choice serializer

# teacher version choiceserializer need is_correct
class ChoiceSerializer(serializers.ModelSerializer):
    
    class Meta:
        model = Choice
        fields = ["id" , "text"  , "is_correct"]


class QuestionSerializer(serializers.ModelSerializer):
        choices = ChoiceSerializer(many=True , required=False)
        class Meta:
            model = questions
            fields = ["id"  , "text" , "marks" , "choices"]
            read_only_fields = ["quiz_id"]

        def validate_choices(self , choices):
            if len(choices) < 2:
                raise serializers.ValidationError("At least two choices are required")
            correct = [c for c in choices if c["is_correct"]]
            if len(correct) !=1 :
             raise serializers.ValidationError("Exactly one choice must be correct")
            return choices

        
        def create(self, validated_data):
        # Extract choices data from validated data
          choices_data = validated_data.pop('choices', [])
        
        # Create the question (quiz is injected via perform_create in the view)
          question = questions.objects.create(**validated_data)
        
        # Create each choice associated with this question
          for choice_data in choices_data:
            Choice.objects.create(questions=question, **choice_data)
            
          return question


# -----student choice and question serializer
class StudentChoiceserializer(serializers.ModelSerializer):
    class Meta:
        model = Choice
        fields = ["id" ,  "text"]

class StudentQuestionserializer(serializers.ModelSerializer):
    choice = StudentChoiceserializer(many=True , read_only=True)
    class Meta:
        model = questions
        fields = ["id" , "text" , "marks" , "choice"]



    def create(self , validated_data):
        choices_data = validated_data.pop("choices")

        question = questions.objects.create(**validated_data)
        for choice in choices_data:
            
            Choice.objects.create(questions=question , **choice)
        return question

   


class AnswerInputSerializer(serializers.Serializer):
    question = serializers.IntegerField()
    selected_choice = serializers.IntegerField(required=False , allow_null=True)

class SubmitQuizSerializer(serializers.Serializer):
    answers = AnswerInputSerializer(many=True)

class ResultSerializer(serializers.ModelSerializer):
    quiz_title = serializers.CharField(source="quiz.title" , read_only=True)
    student_name = serializers.CharField(source="student.name" , read_only=True)
    percentage = serializers.IntegerField(read_only=True)
    passed = serializers.BooleanField(read_only=True)

    class Meta:
        model = attempt
        fields = ["id" , "quiz_title" , "student_name" , "attempt_number" , "score" , "total_marks" , "percentage" , "passed" , "submitted_at"]

    

