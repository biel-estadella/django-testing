import random
from django.http import HttpResponse

PHRASES = [
    "Anims amb el fork",
    "Queda poc per les 21:30",
    "Barça>Madrid",
    "La constància és la clau de Python.",
    "Algun dia acabarà aquesta pràctica :')"
]

def motivation(request):
    phrase = random.choice(PHRASES)
    return HttpResponse(phrase)

