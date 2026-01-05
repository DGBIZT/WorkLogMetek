from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.exceptions import PermissionDenied, ValidationError
from django.utils import timezone
from .models import Task
from .serializers import TaskSerializer, AdminTaskSerializer


class OperatorTaskListView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def check_operator_permission(self):
        if not self.request.user.groups.filter(name="Операторы").exists():
            raise PermissionDenied({"detail": "Доступ только для операторов"})

    def get_queryset(self):
        self.check_operator_permission()
        # Операторы видят только задачи, ожидающие принятия
        return Task.objects.filter(status="pending")

    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class OperatorTakeTaskView(generics.UpdateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def check_operator_permission(self):
        if not self.request.user.groups.filter(name="Операторы").exists():
            raise PermissionDenied({"detail": "Доступ только для операторов"})

    def get_object(self):
        obj = super().get_object()
        self.check_operator_permission()

        # Проверяем, что задача ещё не в работе и не завершена
        if obj.status in ["in_progress", "completed"]:
            raise ValidationError({"detail": "Задача уже выполняется или завершена"})

        return obj

    def perform_update(self, serializer):
        # Оператор берёт задачу:
        serializer.save(
            status="in_progress",
            taken_by=self.request.user
        )

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return Response(
            {"detail": "Задача взята в работу", "data": response.data},
            status=status.HTTP_200_OK
        )



class WorkerTaskUpdateView(generics.UpdateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def check_worker_permission(self, obj):
        if (obj.assigned_to != self.request.user or
                not self.request.user.groups.filter(name="Рабочие").exists()):
            raise PermissionDenied({"detail": "Нет прав на изменение задачи"})


    def get_object(self):
        obj = super().get_object()
        self.check_worker_permission(obj)
        return obj

    def perform_update(self, serializer):
        if serializer.validated_data["status"] == "completed":
            serializer.save(completed_at=timezone.now())
        else:
            serializer.save()



class OperatorTaskStatusUpdateView(generics.UpdateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def check_operator_permission(self):
        if not self.request.user.groups.filter(name="Операторы").exists():
            raise PermissionDenied({"detail": "Доступ только для операторов"})

    def get_queryset(self):
        self.check_operator_permission()
        return Task.objects.all()

    def perform_update(self, serializer):
        allowed_fields = {"status"}
        for field in serializer.validated_data:
            if field not in allowed_fields:
                raise ValidationError({
                    field: "Изменение этого поля запрещено для операторов."
                })
        if serializer.validated_data["status"] == "completed":
            serializer.save(completed_at=timezone.now())
        else:
            serializer.save()

    def update(self, request, *args, **kwargs):
        response = super().update(request, *args, **kwargs)
        return Response(
            {"detail": "Статус задачи обновлён", "data": response.data},
            status=status.HTTP_200_OK
        )



# Настройка для админов
class AdminTaskCreateView(generics.CreateAPIView):
    serializer_class = AdminTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def check_permissions(self, request):
        if not request.user.groups.filter(name="Админы").exists():
            self.permission_denied(
                request,
                message={"detail": "Доступ только для администраторов"}
            )
        super().check_permissions(request)



class AdminTaskUpdateView(generics.UpdateAPIView):
    queryset = Task.objects.all()
    serializer_class = AdminTaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def check_admin_permission(self):
        if not self.request.user.groups.filter(name="Админы").exists():
            raise PermissionDenied({"detail": "Доступ только для администраторов"})

    def get_object(self):
        obj = super().get_object()
        self.check_admin_permission()
        return obj

    def perform_update(self, serializer):
        if serializer.validated_data.get("status") == "completed":
            serializer.save(completed_at=timezone.now())
        else:
            serializer.save()



class AdminTaskDeleteView(generics.DestroyAPIView):
    queryset = Task.objects.all()
    permission_classes = [permissions.IsAuthenticated]

    def check_admin_permission(self):
        if not self.request.user.groups.filter(name="Админы").exists():
            raise PermissionDenied({"detail": "Доступ только для администраторов"})


    def get_object(self):
        obj = super().get_object()
        self.check_admin_permission()
        return obj

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        self.perform_destroy(instance)
        return Response(
            {"detail": "Задача удалена"},
            status=status.HTTP_204_NO_CONTENT
        )


class AdminTaskListView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def check_admin_permission(self):
        if not self.request.user.groups.filter(name="Админы").exists():
            raise PermissionDenied({"detail": "Доступ только для администраторов"})

    def get_queryset(self):
        self.check_admin_permission()
        return Task.objects.all()
