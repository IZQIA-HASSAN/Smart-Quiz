from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from institutes.models import Department, Institute, Semester



class DepartmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Department
        fields  = ["id" , "name" , "institute"]
        read_only_fields = ["id", "institute",]

        def validate_name(self , nam):
            name = nam.strip()
            if not name:
                raise serializers.ValidationError("department name cannot be blank")
            return name

