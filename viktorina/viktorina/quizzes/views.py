from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Count, Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from .forms import RegisterForm, ProfileForm, QuizForm, QuestionForm, AnswerOptionForm
from .models import Quiz, Question, AnswerOption, Attempt, Response

def home(request):
    search = request.GET.get("q", "").strip()
    quizzes = Quiz.objects.filter(is_public=True).annotate(total_plays=Count("attempts"))
    if search:
        quizzes = quizzes.filter(Q(title__icontains=search) | Q(description__icontains=search))
    popular = quizzes.order_by("-total_plays", "-created_at")[:6]
    return render(request, "home.html", {"quizzes": quizzes[:20], "popular": popular, "search": search})

def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Акаунт успішно створено!")
            return redirect("home")
    else:
        form = RegisterForm()
    return render(request, "register.html", {"form": form})

@login_required
def profile(request):
    if request.method == "POST":
        form = ProfileForm(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Профіль оновлено.")
            return redirect("profile")
    else:
        form = ProfileForm(instance=request.user)
    return render(request, "profile.html", {"form": form})

@login_required
def quiz_create(request):
    if request.method == "POST":
        form = QuizForm(request.POST)
        if form.is_valid():
            quiz = form.save(commit=False)
            quiz.author = request.user
            quiz.save()
            messages.success(request, "Вікторину створено. Тепер додай запитання.")
            return redirect("question_add", pk=quiz.pk)
    else:
        form = QuizForm()
    return render(request, "form.html", {"form": form, "heading": "Створення вікторини"})

def can_manage(user, quiz):
    return user.is_authenticated and (user.is_staff or quiz.author_id == user.id)

def quiz_detail(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    if not quiz.is_public and not can_manage(request.user, quiz):
        return HttpResponseForbidden("Ця вікторина приватна.")
    return render(request, "quiz_detail.html", {"quiz": quiz})

@login_required
def quiz_edit(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    if not can_manage(request.user, quiz):
        return HttpResponseForbidden("Недостатньо прав.")
    if request.method == "POST":
        form = QuizForm(request.POST, instance=quiz)
        if form.is_valid():
            form.save()
            messages.success(request, "Зміни збережено.")
            return redirect("quiz_detail", pk=pk)
    else:
        form = QuizForm(instance=quiz)
    return render(request, "form.html", {"form": form, "heading": "Редагування вікторини"})

@login_required
def quiz_delete(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    if not can_manage(request.user, quiz):
        return HttpResponseForbidden("Недостатньо прав.")
    if request.method == "POST":
        quiz.delete()
        messages.success(request, "Вікторину видалено.")
        return redirect("home")
    return render(request, "confirm_delete.html", {"quiz": quiz})

@login_required
def question_add(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    if not can_manage(request.user, quiz):
        return HttpResponseForbidden("Недостатньо прав.")
    if request.method == "POST":
        qform = QuestionForm(request.POST, request.FILES)
        answer_forms = [AnswerOptionForm(request.POST, prefix=str(i)) for i in range(4)]
        if qform.is_valid() and all(f.is_valid() for f in answer_forms):
            if not any(f.cleaned_data.get("is_correct") for f in answer_forms if f.cleaned_data.get("text")):
                messages.error(request, "Познач хоча б одну правильну відповідь.")
            elif sum(bool(f.cleaned_data.get("text")) for f in answer_forms) < 2:
                messages.error(request, "Додай щонайменше два варіанти відповіді.")
            else:
                question = qform.save(commit=False)
                question.quiz = quiz
                question.save()
                for f in answer_forms:
                    if f.cleaned_data.get("text"):
                        AnswerOption.objects.create(question=question, **f.cleaned_data)
                messages.success(request, "Запитання додано.")
                return redirect("quiz_detail", pk=quiz.pk)
    else:
        qform = QuestionForm()
        answer_forms = [AnswerOptionForm(prefix=str(i)) for i in range(4)]
    return render(request, "question_form.html", {"quiz": quiz, "form": qform, "answer_forms": answer_forms})

@login_required
def join_quiz(request):
    if request.method == "POST":
        code = request.POST.get("code", "").strip().upper()
        quiz = Quiz.objects.filter(invite_code=code).first()
        if quiz:
            return redirect("quiz_detail", pk=quiz.pk)
        messages.error(request, "Вікторину з таким кодом не знайдено.")
    return render(request, "join.html")

@login_required
def quiz_play(request, pk):
    quiz = get_object_or_404(Quiz, pk=pk)
    questions = list(quiz.questions.prefetch_related("options"))
    if not questions:
        messages.error(request, "У цій вікторині ще немає запитань.")
        return redirect("quiz_detail", pk=pk)

    if request.method == "GET":
        attempt = Attempt.objects.create(user=request.user, quiz=quiz, total=len(questions))
        request.session[f"attempt_{attempt.pk}_started"] = timezone.now().timestamp()
        request.session[f"question_{attempt.pk}_{questions[0].pk}"] = timezone.now().timestamp()
        return render(
            request, "play.html",
            {"quiz": quiz, "question": questions[0], "question_number": 1,
             "total_questions": len(questions), "attempt_id": attempt.pk,
             "started": request.session[f"attempt_{attempt.pk}_started"]}
        )

    attempt_id = request.POST.get("attempt_id")
    attempt = get_object_or_404(Attempt, pk=attempt_id, user=request.user, quiz=quiz, finished_at__isnull=True)
    question_id = request.POST.get("question_id")
    question = get_object_or_404(Question, pk=question_id, quiz=quiz)
    started = request.session.get(f"question_{attempt.pk}_{question.pk}")
    if started is None:
        started = timezone.now().timestamp()
        request.session[f"question_{attempt.pk}_{question.pk}"] = started
    option = AnswerOption.objects.filter(pk=request.POST.get("answer"), question=question).first()
    within_time = timezone.now().timestamp() - float(started) <= question.time_limit + 2
    correct = bool(option and option.is_correct and within_time)
    with transaction.atomic():
        Response.objects.get_or_create(attempt=attempt, question=question,
            defaults={"selected_option": option, "is_correct": correct})
        if correct:
            attempt.score += 1
            attempt.save(update_fields=["score"])
    answered_ids = set(attempt.responses.values_list("question_id", flat=True))
    next_question = next((q for q in questions if q.pk not in answered_ids), None)
    if next_question:
        request.session[f"question_{attempt.pk}_{next_question.pk}"] = timezone.now().timestamp()
        return render(request, "play.html", {
            "quiz": quiz, "question": next_question,
            "question_number": len(answered_ids) + 1, "total_questions": len(questions),
            "attempt_id": attempt.pk, "started": request.session[f"question_{attempt.pk}_{next_question.pk}"]
        })
    attempt.finished_at = timezone.now()
    attempt.save(update_fields=["finished_at"])
    return redirect("attempt_result", pk=attempt.pk)

@login_required
def attempt_result(request, pk):
    attempt = get_object_or_404(Attempt, pk=pk, user=request.user)
    return render(request, "results.html", {"attempt": attempt})

@login_required
def history(request):
    attempts = Attempt.objects.filter(user=request.user, finished_at__isnull=False).select_related("quiz")
    return render(request, "history.html", {"attempts": attempts})

def leaderboard(request, quiz_id):
    quiz = get_object_or_404(Quiz, pk=quiz_id)
    attempts = Attempt.objects.filter(quiz=quiz, finished_at__isnull=False).select_related("user").order_by("-score", "finished_at")
    return render(request, "leaderboard.html", {"quiz": quiz, "attempts": attempts[:20]})
