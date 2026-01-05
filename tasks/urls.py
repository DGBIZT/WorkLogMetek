from django.urls import path
from .views import (
    WorkerTaskUpdateView,
    OperatorTaskListView,
    OperatorTaskStatusUpdateView,
    AdminTaskCreateView,
    AdminTaskUpdateView,
    AdminTaskDeleteView,
    AdminTaskListView,
    OperatorTakeTaskView,
)

app_name = "tasks"

urlpatterns = [
    # Рабочие
    path("task/<int:pk>/update/", WorkerTaskUpdateView.as_view(), name="task-update"),

    # Операторы
    path("tasks/all/", OperatorTaskListView.as_view(), name="operator-tasks"),
    path(
        "task/<int:pk>/status/",
        OperatorTaskStatusUpdateView.as_view(),
        name="operator-task-status"
    ),
    path(
        "task/<int:pk>/take/",
        OperatorTakeTaskView.as_view(),
        name="operator-take-task"
    ),

    # Админы
    path("admin/tasks/", AdminTaskListView.as_view(), name="admin-tasks"),
    path("admin/task/create/", AdminTaskCreateView.as_view(), name="admin-task-create"),
    path("admin/task/<int:pk>/update/", AdminTaskUpdateView.as_view(), name="admin-task-update"),
    path("admin/task/<int:pk>/delete/", AdminTaskDeleteView.as_view(), name="admin-task-delete"),
]

