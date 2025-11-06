from django.shortcuts import render
import random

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
