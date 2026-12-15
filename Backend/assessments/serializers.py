from django.db import transaction
from rest_framework import serializers

from .models import Option, Question, Quiz


class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ["id", "text", "is_correct"]
        read_only_fields = ["id"]


class QuestionSerializer(serializers.ModelSerializer):
    options = OptionSerializer(many=True)

    class Meta:
        model = Question
        fields = ["id", "text", "marks", "order", "options"]
        read_only_fields = ["id"]

    def validate_options(self, options):
        if len(options) < 2:
            raise serializers.ValidationError("A question needs at least 2 options.")
        correct = sum(1 for o in options if o.get("is_correct", False))
        if correct != 1:
            raise serializers.ValidationError("Exactly one option must be correct.")
        return options

    def create(self, validated_data):
        options = validated_data.pop("options")
        with transaction.atomic():
            question = Question.objects.create(**validated_data)
            Option.objects.bulk_create(
                [Option(question=question, **o) for o in options]
            )
        return question

    def update(self, instance, validated_data):
        options = validated_data.pop("options", None)
        with transaction.atomic():
            for attr, value in validated_data.items():
                setattr(instance, attr, value)
            instance.save()
            if options is not None:
                instance.options.all().delete()
                Option.objects.bulk_create(
                    [Option(question=instance, **o) for o in options]
                )
        return instance


class QuizSerializer(serializers.ModelSerializer):
    question_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Quiz
        fields = [
            "id", "semester", "title", "description", "duration_minutes",
            "start_time", "end_time", "is_published", "created_by",
            "question_count", "created_at",
        ]
        read_only_fields = ["id", "is_published", "created_by", "created_at"]

    def validate_semester(self, semester):
        user = self.context["request"].user
        if semester.department_id != user.department_id:
            raise serializers.ValidationError("Choose a semester from your own department.")
        return semester

    def validate(self, attrs):
        start = attrs.get("start_time")
        end = attrs.get("end_time")
        if start and end and end <= start:
            raise serializers.ValidationError("End time must be after start time.")
        return attrs