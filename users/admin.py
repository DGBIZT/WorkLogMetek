from django.contrib import admin
from django.contrib.auth.models import Group
from .forms import CustomUserCreationForm, CustomUserChangeForm
from .models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(admin.ModelAdmin):
    form = CustomUserChangeForm
    add_form = CustomUserCreationForm
    list_display = (
        "email", "username", "first_name", "last_name",
        "is_superuser", "is_staff", "is_blocked", "is_confirmed"
    )
    list_filter = (
        "is_superuser", "is_staff", "is_blocked", "is_confirmed",
        "groups", "city"
    )
    search_fields = ("email", "username", "phone_number")


    def get_fieldsets(self, request, obj=None):
        if not obj:  # Режим создания
            return [
                (None, {
                    'fields': (
                        'email', 'username', 'first_name', 'last_name',
                        'phone_number', 'city', 'avatar'
                    )
                }),
                ('Права доступа', {
                    'fields': ('is_superuser', 'is_staff', 'is_blocked', 'is_confirmed', 'groups'),
                    'classes': ('collapse',)
                }),
            ]
        # Режим редактирования
        return [
            (None, {
                'fields': (
                    'email', 'username', 'first_name', 'last_name',
                    'phone_number', 'city', 'avatar'
                )
            }),
            ('Права доступа', {
                'fields': ('is_superuser', 'is_staff', 'is_blocked', 'is_confirmed', 'groups'),
                'classes': ('collapse',)
            }),
            ('Смена пароля', {  # Новый блок только для ввода нового пароля
                'fields': ('new_password',),
                'classes': ('collapse',)
            })
        ]

    def get_readonly_fields(self, request, obj=None):
        if obj:  # При редактировании
            return ('last_login', 'date_joined')
        return ()

    def save_model(self, request, obj, form, change):
        super().save_model(request, obj, form, change)
