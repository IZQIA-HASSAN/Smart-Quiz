from rest_framework import serializers
from rest_framework.exceptions import ValidationError
from institutes.models import Department, Institute, Semester

from accounts.models import Role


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

class SemesterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Semester
        fields = ["id", "name", "department", "join_code", "is_active", "created_at"]
        read_only_fields = ["id", "join_code", "created_at"]

    def validate_department(self, dept):
        user = self.context["request"].user
        if user.role == Role.INSTITUTE_ADMIN:
            if dept.institute_id != user.institute_id:
                raise serializers.ValidationError("Department does not belong to your institute.")
        elif user.role == Role.DEPT_ADMIN:
            if dept.id != user.department_id:
                raise serializers.ValidationError("You can only create semesters in your own department.")
        else:
            raise serializers.ValidationError("Not allowed to create semesters.")
        return dept