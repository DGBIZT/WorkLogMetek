from django import forms
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from django.contrib.auth.models import Group
from .models import CustomUser


class CustomUserCreationForm(UserCreationForm):
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Группы"
    )
    is_superuser = forms.BooleanField(required=False, label="Суперпользователь")
    is_staff = forms.BooleanField(required=False, label="Доступ в админпанель")
    is_blocked = forms.BooleanField(required=False, label="Заблокирован")

    class Meta:
        model = CustomUser
        fields = (
            'email', 'username', 'first_name', 'last_name',
            'phone_number', 'city', 'is_confirmed',
            'password1', 'password2'  # Обязательно!
        )

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password1"])
        user.is_superuser = self.cleaned_data["is_superuser"]
        user.is_staff = self.cleaned_data["is_staff"]
        user.is_blocked = self.cleaned_data["is_blocked"]
        if commit:
            user.save()
            if self.cleaned_data["groups"]:
                user.groups.set(self.cleaned_data["groups"])
        return user


class CustomUserChangeForm(UserChangeForm):
    # Поле для нового пароля (только для ввода, НЕ сохраняется напрямую)
    new_password = forms.CharField(
        label="Новый пароль",
        widget=forms.PasswordInput(),
        required=False,
        help_text="Оставьте пустым, чтобы не менять пароль."
    )

    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.all(),
        required=False,
        widget=forms.CheckboxSelectMultiple,
        label="Группы"
    )
    is_superuser = forms.BooleanField(required=False, label="Суперпользователь")
    is_staff = forms.BooleanField(required=False, label="Доступ в админпанель")
    is_blocked = forms.BooleanField(required=False, label="Заблокирован")

    class Meta:
        model = CustomUser
        # Явно исключаем password из полей формы
        fields = [
            'email', 'username', 'first_name', 'last_name',
            'phone_number', 'city', 'avatar', 'is_confirmed'
        ]

    def save(self, commit=True):
        user = super().save(commit=False)

        # 1. Обработка нового пароля
        new_password = self.cleaned_data.get("new_password")
        if new_password and new_password.strip():
            user.set_password(new_password.strip())

        # 2. Установка флагов
        user.is_superuser = self.cleaned_data["is_superuser"]
        user.is_staff = self.cleaned_data["is_staff"]
        user.is_blocked = self.cleaned_data["is_blocked"]

        if commit:
            user.save()
            # 3. Обновление групп
            if self.cleaned_data["groups"] is not None:
                user.groups.set(self.cleaned_data["groups"])
            else:
                user.groups.clear()

        return user