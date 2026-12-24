from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Quiz, Question, AnswerOption

class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True, label="Електронна пошта")
    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "Ім'я користувача"}

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ("username", "email", "first_name", "last_name")
        labels = {"username": "Логін", "email": "Email", "first_name": "Ім'я", "last_name": "Прізвище"}

class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ("title", "description", "is_public")
        labels = {"title": "Назва", "description": "Опис", "is_public": "Зробити вікторину публічною"}

class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ("text", "question_type", "image", "video_url", "time_limit")
        labels = {"text": "Текст запитання", "question_type": "Тип", "image": "Зображення", "video_url": "Посилання на відео", "time_limit": "Час на відповідь (сек)"}

class AnswerOptionForm(forms.ModelForm):
    class Meta:
        model = AnswerOption
        fields = ("text", "is_correct")
        labels = {"text": "Варіант відповіді", "is_correct": "Правильна відповідь"}
