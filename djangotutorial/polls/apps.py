from django.apps import AppConfig


class PollsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'polls'

#nova funcionalitat afegida
import random
from django.shortcuts import render

EXCUSES = [
    "Funcionava al meu ordinador.",
    "El servidor va morir just abans del meu commit.",
    "Git va fer alguna cosa rara.",
    "He oblidat el punt i coma.",
    "El meu gat va caminar pel teclat.",
    "No és un bug, és una feature inesperada.",
    "Era un problema del compilador, segur."
]

def index(request):
    excusa = random.choice(EXCUSES)
    return render(request, 'polls/index.html', {'excusa': excusa})


