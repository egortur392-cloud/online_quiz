from django.contrib import admin
from .models import Quiz, Question, AnswerOption, Attempt, Response

class AnswerInline(admin.TabularInline):
    model = AnswerOption
    extra = 2

class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1

@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "invite_code", "created_at", "is_public")
    search_fields = ("title", "author__username", "invite_code")
    inlines = [QuestionInline]

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "quiz", "question_type", "time_limit")
    inlines = [AnswerInline]

admin.site.register(AnswerOption)
admin.site.register(Attempt)
admin.site.register(Response)
