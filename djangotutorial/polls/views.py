import random
from django.db.models import F, Sum
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import get_object_or_404, render
from django.http import HttpResponse, HttpResponseRedirect
from django.urls import reverse
from django.views import generic
from django.utils import timezone
from .models import Choice, Question

# Función 'statics' añadida desde upstream
def statics(request):
    total_questions = Question.objects.count()
    total_choices = Choice.objects.count()
    total_votes = Choice.objects.aggregate(Sum('votes'))['votes__sum'] or 0

    context = {
        'total_questions' : total_questions,
        'total_choices': total_choices,
        'total_votes': total_votes,
    }
    return render(request, 'polls/statistics.html', context)

class IndexView(generic.ListView):
    template_name = "polls/index.html"
    context_object_name = "latest_question_list"

    def get_queryset(self):
        return Question.objects.filter(pub_date__lte=timezone.now()).order_by("-pub_date")[:5]

    # Método get_context_data añadido desde upstream
    def get_context_data(self, **kwargs):
        """
        Afegeix variables extra al context del template.
        """
        EXCUSES = [
            "Funcionava al meu ordinador.",
            "El servidor va morir just abans del meu commit.",
            "Git va fer alguna cosa rara.",
            "He oblidat el punt i coma.",
            "El meu gat va caminar pel teclat.",
            "No és un bug, és una feature inesperada.",
            "Era un problema del compilador, segur."
        ]
        # Crida la implementació base primer per obtenir el context
        context = super().get_context_data(**kwargs)
        # Afegeix la nova variable de context amb l'hora actual
        context["current_time"] = timezone.now()
        context["excusa"] = random.choice(EXCUSES)
        return context

class DetailView(generic.DetailView):
    model = Question
    def get_context_data(self, **kwargs):
        """
        Afegeix variables extra al context del template.
        """
        # Crida la implementació base primer per obtenir el context
        context = super().get_context_data(**kwargs)
        # Afegeix la nova variable de context amb l'hora actual
        context["current_time"] = timezone.now()
        return context
    template_name = "polls/detail.html"

    def get_queryset(self):
        """Excludes any questions that aren't published yet."""
        return Question.objects.filter(pub_date__lte=timezone.now())


class ResultsView(generic.DetailView):
    model = Question
    template_name = "polls/results.html"
    def get_context_data(self, **kwargs):
        """
        Afegeix variables extra al context del template.
        """
        # Crida la implementació base primer per obtenir el context
        context = super().get_context_data(**kwargs)
        # Afegeix la nova variable de context amb l'hora actual
        context["current_time"] = timezone.now()
        return context

class MotivationpolView(generic.TemplateView):
    template_name = "polls/motivation.html"

    """
    Muestra una frase motivadora aleatoria.
    """
    def get_context_data(self, **kwargs):
        # Obtenim el context base de la ListView
        context = super().get_context_data(**kwargs)
        # Afegim les nostres dades extra
        frases = [
            "Anims amb el fork",
            "Queda poc per les 21:30",
            "Barça>Madrid",
            "La constància és la clau de Python.",
            "Algun dia acabarà aquesta pràctica :')"
        ]
        frase = random.choice(frases)
        context['frase'] = frase

        return context


def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    try:
        selected_choice = question.choice_set.get(pk=request.POST["choice"])
    except (KeyError, Choice.DoesNotExist):
        return render(
            request,
            "polls/detail.html",
            {
                "question": question,
                "error_message": "You didn't select a choice.",
            },
        )
    else:
        selected_choice.votes = F("votes") + 1
        selected_choice.save()
        return HttpResponseRedirect(reverse("polls:results", args=(question.id,)))

def motivation(request):
    phrases = [
        "Never stop learning!",
        "Keep coding and stay curious!",
        "Errors are proof that you are trying.",
    ]
    return HttpResponse(random.choice(phrases))
    
# Función 'last_question' mantenida de HEAD
def last_question(request):
    """
    Devuelve la última pregunta publicada.
    Si no hay preguntas, devuelve un mensaje.
    """
    last_q = Question.objects.filter(pub_date__lte=timezone.now()).order_by('-pub_date').first()

    if last_q:
        return HttpResponse(f"Última pregunta publicada: {last_q.question_text}")

    return HttpResponse("No hay preguntas publicadas todavía.")

# Nuevas clases de Upstream

class MotivationView(generic.TemplateView):
    template_name = "polls/motivationRosales.html"

    """
    Muestra una frase motivadora aleatoria.
    """
    def get_context_data(self, **kwargs):
        # Obtenim el context base de la ListView
        context = super().get_context_data(**kwargs)
        # Afegim les nostres dades extra
        frases = [
            "¡Nunca es tarde para aprender Django!",
            "Los errores son solo pasos hacia el éxito.",
            "Cada test que pasa, un programador sonríe.",
            "Keep calm and code in Python 🐍",
            "Tu código vale más que mil excusas."
        ]
        frase = random.choice(frases)
        context['frase'] = frase

        return context

class StatsnilView(generic.ListView):
    model = Question
    template_name = "polls/statsnil.html"

    def get_context_data(self, **kwargs):
        # Obtenim el context base de la ListView
        context = super().get_context_data(**kwargs)
        # Afegim les nostres dades extra
        context['total_questions'] = Question.objects.count()
        context['total_choices'] = Choice.objects.count()
        context["current_time"] = timezone.now()

        return context

class AboutView(generic.TemplateView):
    template_name = "polls/about.html"
    def get_context_data(self, **kwargs):
        """
        Afegeix variables extra al context del template.
        """
        # Crida la implementació base primer per obtenir el context
        context = super().get_context_data(**kwargs)
        # Afegeix la nova variable de context amb l'hora actual
        context["current_time"] = timezone.now()
        return context

class StatsView(generic.TemplateView):
    template_name = "polls/stats-biel.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # 1. Total de preguntes
        total_questions = Question.objects.count()

        # 2. Total de vots (suma de tots els vots de totes les opcions)
        total_votes = Choice.objects.aggregate(total=Sum("votes"))["total"] or 0

        # 3. Pregunta amb més vots
        most_voted_question = (
            Question.objects.annotate(total_votes=Sum("choice__votes"))
            .order_by("-total_votes")
            .first()
        )

        # Actualitzem el context amb les estadístiques
        context.update({
            "total_questions": total_questions,
            "total_votes": total_votes,
            "most_voted_question": most_voted_question,
            "current_time" : timezone.now()
        })

        return context

class TimeView(generic.TemplateView):
    template_name = "polls/time.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        current_time = timezone.now().strftime("%Y-%m-%d %H:%M:%S")

        context.update({
            "time":current_time,
            "current_time" : timezone.now()
        })

        return context
