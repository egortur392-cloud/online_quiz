import secrets
import string
from django.conf import settings
from django.db import models
from django.utils import timezone

def make_invite_code():
    alphabet = string.ascii_uppercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(6))

class Quiz(models.Model):
    title = models.CharField("Назва", max_length=150)
    description = models.TextField("Опис", blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quizzes")
    invite_code = models.CharField("Код запрошення", max_length=6, unique=True, default=make_invite_code)
    created_at = models.DateTimeField("Створено", auto_now_add=True)
    is_public = models.BooleanField("Публічна вікторина", default=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "вікторина"
        verbose_name_plural = "вікторини"

    def __str__(self):
        return self.title

    @property
    def question_count(self):
        return self.questions.count()

class Question(models.Model):
    TEXT = "text"
    IMAGE = "image"
    VIDEO = "video"
    TYPE_CHOICES = [(TEXT, "Текстове"), (IMAGE, "Зображення"), (VIDEO, "Відео")]

    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="questions")
    text = models.CharField("Запитання", max_length=500)
    question_type = models.CharField("Тип запитання", max_length=10, choices=TYPE_CHOICES, default=TEXT)
    image = models.ImageField("Зображення", upload_to="questions/", blank=True, null=True)
    video_url = models.URLField("Посилання на відео", blank=True)
    time_limit = models.PositiveSmallIntegerField("Час на відповідь (сек)", default=20)

    class Meta:
        ordering = ["id"]
        verbose_name = "запитання"
        verbose_name_plural = "запитання"

    def __str__(self):
        return self.text

class AnswerOption(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="options")
    text = models.CharField("Варіант відповіді", max_length=300)
    is_correct = models.BooleanField("Правильна відповідь", default=False)

    def __str__(self):
        return self.text

class Attempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="quiz_attempts")
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name="attempts")
    score = models.PositiveIntegerField("Бали", default=0)
    total = models.PositiveIntegerField("Усього запитань", default=0)
    started_at = models.DateTimeField("Початок", default=timezone.now)
    finished_at = models.DateTimeField("Завершено", null=True, blank=True)

    class Meta:
        ordering = ["-finished_at", "-score"]

    def __str__(self):
        return f"{self.user} — {self.quiz} ({self.score}/{self.total})"

class Response(models.Model):
    attempt = models.ForeignKey(Attempt, on_delete=models.CASCADE, related_name="responses")
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_option = models.ForeignKey(AnswerOption, on_delete=models.SET_NULL, null=True, blank=True)
    is_correct = models.BooleanField(default=False)
