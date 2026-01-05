from django.db import models
from users.models import CustomUser

class Task(models.Model):
    title = models.CharField("Название задачи", max_length=200)
    description = models.TextField("Описание", blank=True)
    assigned_to = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,  # При удалении пользователя — обнуляем
        verbose_name="Исполнитель",
        null=True,
        blank=True
    )
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=[
            ("pending", "Ожидает принятия"),
            ("in_progress", "В работе"),
            ("completed", "Завершена"),
        ],
        default="pending"
    )
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    completed_at = models.DateTimeField("Завершено", null=True, blank=True)
    taken_by = models.ForeignKey(
        CustomUser,
        on_delete=models.SET_NULL,
        verbose_name="Взял в работу",
        null=True,
        blank=True,
        related_name="tasks_taken"
    )

    class Meta:
        verbose_name = "Задача"
        verbose_name_plural = "Задачи"

    def __str__(self):
        return self.title
