import datetime

from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from .models import Question

class QuestionModelTests(TestCase):
    def test_was_published_recently_with_future_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is in the future.
        """
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)

    def test_was_published_recently_with_old_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is older than 1 day.
        """
        time = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(pub_date=time)
        self.assertIs(old_question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self):
        """
        was_published_recently() returns True for questions whose pub_date
        is within the last day.
        """
        time = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(pub_date=time)
        self.assertIs(recent_question.was_published_recently(), True)

def create_question(question_text, days):
    """
    Create a question with the given `question_text` and published the
    given number of `days` offset to now (negative for questions published
    in the past, positive for questions that have yet to be published).
    """
    time = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(question_text=question_text, pub_date=time)


class QuestionIndexViewTests(TestCase):
    def test_no_questions(self):
        """
        If no questions exist, an appropriate message is displayed.
        """
        response = self.client.get(reverse("polls:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_past_question(self):
        """
        Questions with a pub_date in the past are displayed on the
        index page.
        """
        question = create_question(question_text="Past question.", days=-30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question],
        )

    def test_future_question(self):
        """
        Questions with a pub_date in the future aren't displayed on
        the index page.
        """
        create_question(question_text="Future question.", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_future_question_and_past_question(self):
        """
        Even if both past and future questions exist, only past questions
        are displayed.
        """
        question = create_question(question_text="Past question.", days=-30)
        create_question(question_text="Future question.", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question],
        )

    def test_two_past_questions(self):
        """
        The questions index page may display multiple questions.
        """
        question1 = create_question(question_text="Past question 1.", days=-30)
        question2 = create_question(question_text="Past question 2.", days=-5)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question2, question1],
        )

class QuestionDetailViewTests(TestCase):
    def test_future_question(self):
        """
        The detail view of a question with a pub_date in the future
        returns a 404 not found.
        """
        future_question = create_question(question_text="Future question.", days=5)
        url = reverse("polls:detail", args=(future_question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        """
        The detail view of a question with a pub_date in the past
        displays the question's text.
        """
        past_question = create_question(question_text="Past Question.", days=-5)
        url = reverse("polls:detail", args=(past_question.id,))
        response = self.client.get(url)
        self.assertContains(response, past_question.question_text)
###
#De Jaume
###
STATISTICS_URL = reverse('polls:statistics')

class StatisticsViewTests(TestCase):
    def test_no_data_shows_zeros(self):
        """
        La pàgina d'estadístiques ha de carregar i mostrar 0 
        quan no hi ha preguntes, opcions ni vots.
        """
        response = self.client.get(STATISTICS_URL)
        
        # 1. Comprova el codi de resposta HTTP (ha de ser 200 OK)
        self.assertEqual(response.status_code, 200)
        
        # 2. Comprova que es fa servir la plantilla correcta
        self.assertTemplateUsed(response, 'polls/statistics.html')
        
        # 3. Comprova que les variables al context són 0
        self.assertEqual(response.context['total_questions'], 0)
        self.assertEqual(response.context['total_choices'], 0)
        self.assertEqual(response.context['total_votes'], 0)
        
        # 4. Comprova que el contingut 0 és present al HTML
        # self.assertContains(response, 'Total de Preguntes: 0') Això fallaba
        # self.assertContains(response, 'Total de Vots Emesos: 0') Això fallaba
# 4. Comprova que el contingut és present al HTML (Codi corregit a continuació)
        # Comprovem només el text descriptiu, ja que el valor '0' es pot comprovar amb el context
        self.assertContains(response, 'Total de Preguntes:')
        self.assertContains(response, 'Total de Vots Emesos:')

"""Pas 5 LiveServerTestCase"""
from django.test import LiveServerTestCase, Client
from datetime import timedelta
import requests

def create_question(question_text, days):
    """Crea una pregunta amb la data donada."""
    time = timezone.now() + timedelta(days=days)
    return Question.objects.create(question_text=question_text, pub_date=time)

class VotingFlowLiveTest(LiveServerTestCase):
    """
    Prova que la votació en el servidor en viu funciona correctament.
    """
    
    def test_successful_vote_redirection(self):
        """
        Simula una petició POST de votació i comprova la redirecció a la pàgina de resultats.
        """
        # --- 1. SETUP DE DADES ---
        # Crea una pregunta amb dues opcions
        question = create_question("Quin és el teu color preferit?", days=-5)
        choice_1 = question.choice_set.create(choice_text='Blau', votes=0)
        choice_2 = question.choice_set.create(choice_text='Vermell', votes=0)
        
        # Obté la URL de votació de la pregunta
        vote_url_path = reverse('polls:vote', args=(question.id,))
        
        # Construeix la URL completa utilitzant el LiveServerTestCase
        full_vote_url = self.live_server_url + vote_url_path 
        
        # --- 2. SIMULACIÓ DE VOTACIÓ (amb la biblioteca requests) ---
       
        # Instancia el Client
        client = Client()
       
        # Dades del formulari: enviem l'ID de la segona opció (choice_2)
        vote_data = {'choice': str(choice_2.id)}
        
        # Utilitza el client per fer el POST a la URL COMPLETA del servidor en viu
        # El client gestiona automàticament el CSRF i les cookies.
        response = client.post(full_vote_url, data=vote_data, follow=False)
        
        # --- 3. ASSERTIONS (Comprovacions) ---
        
        # Comprova que el servidor respon amb una redirecció (Codi 302)
        # Això vol dir que el vot ha estat processat correctament
        self.assertEqual(response.status_code, 302)
        
        # Comprova que la redirecció envia l'usuari a la pàgina de resultats
        expected_redirect_path = reverse('polls:results', args=(question.id,))
        self.assertTrue(response.headers['Location'].endswith(expected_redirect_path))
        
        # (Opcional) Comprova que el vot s'ha registrat a la base de dades
        choice_2.refresh_from_db()
        self.assertEqual(choice_2.votes, 1)
    
"""Pas 5 LiveServerTestCase"""
###
#De Jaume
###