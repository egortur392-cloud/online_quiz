from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register, name="register"),
    path("login/", auth_views.LoginView.as_view(template_name="login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("profile/", views.profile, name="profile"),
    path("quiz/create/", views.quiz_create, name="quiz_create"),
    path("quiz/<int:pk>/", views.quiz_detail, name="quiz_detail"),
    path("quiz/<int:pk>/edit/", views.quiz_edit, name="quiz_edit"),
    path("quiz/<int:pk>/delete/", views.quiz_delete, name="quiz_delete"),
    path("quiz/<int:pk>/question/add/", views.question_add, name="question_add"),
    path("quiz/<int:pk>/play/", views.quiz_play, name="quiz_play"),
    path("join/", views.join_quiz, name="join_quiz"),
    path("attempt/<int:pk>/", views.attempt_result, name="attempt_result"),
    path("history/", views.history, name="history"),
    path("leaderboard/<int:quiz_id>/", views.leaderboard, name="leaderboard"),
]
