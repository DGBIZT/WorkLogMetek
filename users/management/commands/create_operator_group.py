from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType


class Command(BaseCommand):
    help = "Создаёт группу 'Операторы' и назначает разрешения на задачи"


    def handle(self, *args, **options):
        # 1. Создаём группу
        group, created = Group.objects.get_or_create(name="Операторы")
        if created:
            self.stdout.write(self.style.SUCCESS("Группа 'Операторы' создана"))
        else:
            self.stdout.write(self.style.WARNING("Группа 'Операторы' уже существует"))


        # 2. Получаем ContentType для модели Task (из приложения tasks)
        try:
            # Указываем приложение и модель
            content_type = ContentType.objects.get(
                app_label="tasks",  # имя приложения, где лежит Task
                model="task"       # имя модели в нижнем регистре
            )
        except ContentType.DoesNotExist:
            self.stderr.write(
                self.style.ERROR("Модель 'tasks.Task' не найдена в ContentType")
            )
            return

        # 3. Разрешения, которые нужны операторам
        required_permissions = [
            "view_task",
            "change_task",
        ]

        # 4. Назначаем разрешения группе
        for codename in required_permissions:
            try:
                permission = Permission.objects.get(
                    codename=codename,
                    content_type=content_type
                )
                group.permissions.add(permission)
                self.stdout.write(f"Разрешение '{codename}' добавлено")
            except Permission.DoesNotExist:
                self.stderr.write(
                    self.style.ERROR(f"Разрешение '{codename}' не найдено")
                )

        self.stdout.write(self.style.SUCCESS("Готово!"))
