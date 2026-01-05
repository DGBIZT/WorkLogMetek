from django.contrib import admin
from .models import Task

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "assigned_to", "status", "created_at")
    list_filter = ("status", "assigned_to")
    search_fields = ("title",)
    fields = ("title", "description", "assigned_to", "status", "completed_at")
    readonly_fields = ("completed_at",)  # Явно запрещаем редактирование
