from django.contrib import admin
from django.urls import path
from . import views

app_name = "polls"

urlpatterns = [
    path("", views.IndexView.as_view(), name="index"),
    path("<int:pk>/", views.DetailView.as_view(), name="detail"),
    path("<int:pk>/results/", views.ResultsView.as_view(), name="results"),
    path("<int:question_id>/vote/", views.vote, name="vote"),
    # Rutas de HEAD
    path('last/', views.last_question, name='last_question'),
    # Rutas de upstream
    path("motivationpol/", views.MotivationpolView.as_view(), name="motivationpol"),
    path("motivation/", views.MotivationView.as_view(), name="motivation"),
    path('statistics/', views.statics, name='statistics'),
    path("statsnil/", views.StatsnilView.as_as_view(), name="statsnil"),
    path("about/", views.AboutView.as_view(), name="about"),
    path('time/', views.TimeView.as_view(), name='server_time'),
    path("stats/", views.StatsView.as_view(), name="stats"),
]
