from django.views import generic
from .models import Question
import random
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse  

def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    # No fem el procés de votar per no complicar res
    return HttpResponseRedirect(reverse("polls:results", args=(question.id,)))


class IndexView(generic.ListView):
    template_name = "polls/index.html"
    context_object_name = "latest_question_list"

    def get_queryset(self):
        return Question.objects.order_by("-pub_date")[:5]


class DetailView(generic.DetailView):
    model = Question
    template_name = "polls/detail.html"


class ResultsView(generic.DetailView):
    model = Question
    template_name = "polls/results.html"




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

def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    return HttpResponseRedirect(reverse("polls:results", args=(question.id,)))



def motivation_view(request):
    return render(request, "polls/motivation.html")
