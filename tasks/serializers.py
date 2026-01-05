from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from rest_framework import serializers

from tasks.models import Task

class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = "__all__"
        read_only_fields = ("created_at", "completed_at")  # Убрали "taken_by"

    def validate_status(self, value):
        if self.instance and self.instance.status == "completed":
            raise serializers.ValidationError("Завершённую задачу нельзя изменить")
        return value


class AdminTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ["title", "description", "assigned_to", "status"] # Явный список
        read_only_fields = ("created_at", "completed_at", "taken_by") # Но эти нельзя менять
