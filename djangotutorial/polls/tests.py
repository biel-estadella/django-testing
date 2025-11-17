import datetime

from django.test import TestCase
from django.utils import timezone
from django.urls import reverse

from .models import Question

from django.test import LiveServerTestCase
import urllib.request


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


class StatsViewTests(TestCase):
    def test_stats_page_exists_and_uses_correct_template(self):
        """
        La pàgina d'estadístiques ha d'existir (retornar un 200)
        i fer servir la plantilla 'polls/stats.html'.
        """
        response = self.client.get(reverse("polls:stats"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "polls/statsnil.html")

    def test_stats_page_displays_correct_counts(self):
        """
        La pàgina d'estadístiques ha de mostrar el recompte correcte
        de preguntes i opcions.
        """
        # Creem una pregunta amb 2 opcions
        q = Question.objects.create(question_text="Test question", pub_date=timezone.now())
        q.choice_set.create(choice_text="Choice 1", votes=0)
        q.choice_set.create(choice_text="Choice 2", votes=0)

        response = self.client.get(reverse("polls:stats"))

        # Comprovem que el context enviat a la plantilla sigui correcte
        self.assertEqual(response.context["total_questions"], 1)
        self.assertEqual(response.context["total_choices"], 2)

        # Comprovem que aquests números apareixen a l'HTML
        self.assertContains(response, "Total de Preguntes: 1")
        self.assertContains(response, "Total d'Opcions: 2")

    def test_stats_page_with_empty_db(self):
        """
        La pàgina d'estadístiques ha de funcionar correctament (retornar 200
        i mostrar zeros) quan no hi ha dades a la base de dades.
        """
        # No creem cap pregunta ni opció (BD buida per defecte al test)
        
        response = self.client.get(reverse("polls:stats"))
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total de Preguntes: 0")
        self.assertContains(response, "Total d'Opcions: 0")
        
        # Opcional: Comprovar el context també
        self.assertEqual(response.context["total_questions"], 0)
        self.assertEqual(response.context["total_choices"], 0)


class AdminLiveTests(LiveServerTestCase):
    def test_admin_login_page_loads_on_live_server(self):
        """
        Comprova que la pàgina de login de l'admin es carrega
        correctament quan s'hi accedeix des d'un client HTTP real
        a través del servidor de proves.
        """
        # Construïm la URL completa cap a la pàgina de login de l'admin
        admin_url = self.live_server_url + '/admin/login/'

        print(f"\n[LiveServerTest] Provant URL: {admin_url}")

        try:
            response = urllib.request.urlopen(admin_url)

            # Comprovem que el servidor real ha respost amb un 200 OK
            self.assertEqual(response.getcode(), 200)

            # Comprovem que el contingut (en bytes) conté el títol esperat
            self.assertIn(b"Django administration", response.read())

        except Exception as e:
            # Si falla, fem que el test falli amb un missatge clar
            self.fail(f"No s'ha pogut obrir la URL de l'admin: {e}")
