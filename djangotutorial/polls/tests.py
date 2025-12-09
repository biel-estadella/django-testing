from django.test import TestCase
from django.urls import reverse
import datetime
from django.utils import timezone
from .models import Question, Choice
import time 


class QuestionModelTests(TestCase):

    def test_was_published_recently_with_future_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is in the future.
        """
        time_pub = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time_pub)
        self.assertIs(future_question.was_published_recently(), False)
            
    def test_was_published_recently_with_old_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is older than 1 day.
        """
        time_pub = timezone.now() - datetime.timedelta(days=1, seconds=1)
        old_question = Question(pub_date=time_pub)
        self.assertIs(old_question.was_published_recently(), False)

    def test_was_published_recently_with_recent_question(self):
        """
        was_published_recently() returns True for questions whose pub_date
        is within the last day.
        """
        time_pub = timezone.now() - datetime.timedelta(hours=23, minutes=59, seconds=59)
        recent_question = Question(pub_date=time_pub)
        self.assertIs(recent_question.was_published_recently(), True)


def create_question(question_text, days):
    """
    Create a question with the given question_text and published the
    given number of days offset to now (negative for questions published
    in the past, positive for questions that have yet to be published).
    """
    time_pub = timezone.now() + datetime.timedelta(days=days)
    return Question.objects.create(question_text=question_text, pub_date=time_pub)

class QuestionIndexViewTests(TestCase):

    def test_no_questions(self):
        response = self.client.get(reverse("polls:index"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_past_question(self):
        question = create_question(question_text="Past question.", days=-30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [question])

    def test_future_question(self):
        create_question(question_text="Future question.", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, "No polls are available.")
        self.assertQuerySetEqual(response.context["latest_question_list"], [])

    def test_future_question_and_past_question(self):
        question = create_question(question_text="Past question.", days=-30)
        create_question(question_text="Future question.", days=30)
        response = self.client.get(reverse("polls:index"))
        self.assertQuerySetEqual(response.context["latest_question_list"], [question])

    def test_two_past_questions(self):
        question1 = create_question(question_text="Past question 1.", days=-30)
        question2 = create_question(question_text="Past question 2.", days=-5)
        response = self.client.get(reverse("polls:index"))
        # Per defecte, Django ordena per data, el més recent primer
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question2, question1],
        )
  
    def test_index_view_has_current_time(self):
        response = self.client.get(reverse("polls:index"))
        self.assertIn("current_time", response.context)
        ara = timezone.now()
        self.assertAlmostEqual(
            response.context["current_time"], 
            ara, 
            delta=datetime.timedelta(seconds=1)
        )

class QuestionDetailViewTests(TestCase):

    def test_future_question(self):
        future_question = create_question(question_text="Future question.", days=5)
        url = reverse("polls:detail", args=(future_question.id,))
        response = self.client.get(url)
        self.assertEqual(response.status_code, 404)

    def test_past_question(self):
        past_question = create_question(question_text="Past Question.", days=-5)
        url = reverse("polls:detail", args=(past_question.id,))
        response = self.client.get(url)
        self.assertContains(response, past_question.question_text)

class LastQuestionViewTests(TestCase):

    def test_last_question_no_questions(self):
        """Si no hay preguntas publicadas, muestra el mensaje correcto."""
        url = reverse("polls:last_question")
        response = self.client.get(url)
        self.assertContains(response, "No hay preguntas publicadas todavía.")

    def test_last_question_only_future_question(self):
        """Si solo existen preguntas futuras, también debe decir que no hay preguntas."""
        create_question(question_text="Future question", days=5)
        url = reverse("polls:last_question")
        response = self.client.get(url)
        self.assertContains(response, "No hay preguntas publicadas todavía.")

    def test_last_question_shows_latest(self):
        """Debe mostrar la última pregunta publicada."""
        q1 = create_question("Pregunta antigua", days=-10)
        q2 = create_question("Pregunta reciente", days=-1)  # Esta es la última publicada

        url = reverse("polls:last_question")
        response = self.client.get(url)

        self.assertContains(response, "Pregunta reciente")
        self.assertNotContains(response, "Pregunta antigua")

    def test_last_question_multiple_mixed(self):
        """Ignora preguntas futuras y selecciona la última válida."""
        q1 = create_question("Antigua", days=-5)
        q2 = create_question("Reciente válida", days=-1)
        q3 = create_question("Futura", days=10)

        url = reverse("polls:last_question")
        response = self.client.get(url)

        self.assertContains(response, "Reciente válida")
        self.assertNotContains(response, "Futura")

class MotivationViewTests(TestCase):

    def test_motivation_page_loads(self):
        response = self.client.get(reverse("polls:motivation"))
        self.assertEqual(response.status_code, 200)

    def test_motivation_displays_phrase(self):
        frases = [
            "¡Nunca es tarde para aprender Django!",
            "Los errores son solo pasos hacia el éxito.",
            "Cada test que pasa, un programador sonríe.",
            "Keep calm and code in Python 🐍",
            "Tu código vale más que mil excusas."
        ]
        response = self.client.get(reverse("polls:motivation"))
        contenido = response.content.decode()
        self.assertTrue(any(frase in contenido for frase in frases))

class ModoOscuroTests(TestCase):

    def test_boton_modo_oscuro_existe(self):
        # Aseguramos que la página principal se carga correctamente
        response = self.client.get(reverse('polls:index'))
        self.assertEqual(response.status_code, 200)
        # Verificamos que el botón del modo oscuro está presente en el HTML
        self.assertContains(response, 'id="botonModoOscuro"')


class StatisticsViewTests(TestCase):

    def test_no_data_shows_zeros(self):
        response = self.client.get(reverse('polls:statistics'))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'polls/statistics.html')
        self.assertEqual(response.context['total_questions'], 0)
        self.assertEqual(response.context['total_choices'], 0)
        self.assertEqual(response.context['total_votes'], 0)
        self.assertContains(response, 'Total de Preguntes:')
        self.assertContains(response, 'Total de Vots Emesos:')


class ChoiceModelLastVotedTest(TestCase):
    def test_last_voted_updates_on_vote(self):
        """
        Comprova que el camp last_voted s'actualitza després de guardar un vot.
        """
        q = Question.objects.create(question_text="Test votació", pub_date=timezone.now())
        c = q.choice_set.create(choice_text="Opció A")
        initial_time = c.last_voted
        time.sleep(0.005)
        c.votes += 1
        c.save()
        self.assertGreater(c.last_voted, initial_time)
        
    def test_last_voted_display_in_results(self):
        """
        Comprova que la data de l'últim vot es mostra correctament a la pàgina de resultats.
        """

    def test_last_voted_display_in_results(self):
        q = Question.objects.create(question_text="Pregunta Test", pub_date=timezone.now())
        c = q.choice_set.create(choice_text="Opció Prova")
        c.votes += 1
        c.save()

        expected_time_str = c.last_voted.strftime("%d %b %Y %H:%M:%S")
        url = reverse('polls:results', args=(q.id,))
        response = self.client.get(url)
        expected_substring = f"(Darrera votacio: {expected_time_str})"
        self.assertContains(response, expected_substring, status_code=200)


class StatsnilViewTests(TestCase):

    def test_stats_page_exists_and_uses_correct_template(self):
        """
        La pàgina d'estadístiques ha d'existir (retornar un 200)
        i fer servir la plantilla 'polls/statsnil.html'.
        """
        response = self.client.get(reverse("polls:statsnil"))
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "polls/statsnil.html")

    def test_stats_page_displays_correct_counts(self):
        q = Question.objects.create(question_text="Test question", pub_date=timezone.now())
        q.choice_set.create(choice_text="Choice 1", votes=0)
        q.choice_set.create(choice_text="Choice 2", votes=0)
        response = self.client.get(reverse("polls:statsnil"))
        self.assertEqual(response.context["total_questions"], 1)
        self.assertEqual(response.context["total_choices"], 2)
        self.assertContains(response, "Total de Preguntes: 1")
        self.assertContains(response, "Total d'Opcions: 2")

    def test_stats_page_with_empty_db(self):
        response = self.client.get(reverse("polls:statsnil"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total de Preguntes: 0")
        self.assertContains(response, "Total d'Opcions: 0")
        self.assertEqual(response.context["total_questions"], 0)
        self.assertEqual(response.context["total_choices"], 0)


class AboutPageTest(TestCase):

    def test_about_status_code(self):
        url = reverse("polls:about")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_about_template_used(self):
        url = reverse("polls:about")
        response = self.client.get(url)
        self.assertTemplateUsed(response, "polls/about.html")

    def test_about_contains_expected_text(self):
        url = reverse("polls:about")
        response = self.client.get(url)
        self.assertContains(
            response,
            "Página «About» de la aplicación de votaciones del tutorial de Django."
        )


class StatsViewTests(TestCase):

    def test_stats_view_no_data(self):
        response = self.client.get(reverse("polls:stats"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total de preguntes: 0")
        self.assertContains(response, "Total de vots: 0")

    def test_stats_view_with_data(self):
        q1 = create_question("Pregunta 1", days=-1)
        q2 = create_question("Pregunta 2", days=-1)
        Choice.objects.create(question=q1, choice_text="Sí", votes=5)
        Choice.objects.create(question=q1, choice_text="No", votes=3)
        Choice.objects.create(question=q2, choice_text="Potser", votes=2)
        response = self.client.get(reverse("polls:stats"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total de preguntes: 2")
        self.assertContains(response, "Total de vots: 10")
        self.assertContains(response, 'Pregunta amb més vots: "Pregunta 1"')


class ServerTimeViewTests(TestCase):

    def test_server_time_returns_valid_response(self):
        response = self.client.get(reverse('polls:server_time'))
        self.assertEqual(response.status_code, 200)
        content = response.content.decode('utf-8')
        self.assertIn("Hora actual del servidor", content)
        self.assertRegex(
            response.text,
            r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}"
        )


class ExcusaViewTests(TestCase):

    def test_index_page_returns_200(self):
	    #Comprova que la pàgina principal carrega correctament (HTTP 200).
        response = self.client.get(reverse('polls:index'))
        self.assertEqual(response.status_code, 200)

    def test_index_page_contains_excusa(self):
        response = self.client.get(reverse('polls:index'))
        content = response.content.decode('utf-8')
        self.assertIn("Excusa del dia", content)
        self.assertRegex(content, r"<p>.*</p>")

class MotivationPolViewTests(TestCase):
    
    def test_motivation_page_returns_200(self):
        response = self.client.get(reverse("polls:motivationpol"))
        self.assertEqual(response.status_code, 200)

    def test_motivation_displays_phrase(self):
        response = self.client.get(reverse("polls:motivationpol"))
        content = response.content.decode()
        
        self.assertTrue(len(content) > 0)  # Comprova que hi ha text.

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.webdriver import WebDriver

class MySeleniumTests(StaticLiveServerTestCase):
    fixtures = ["user-data.json"]

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.selenium = WebDriver()
        cls.selenium.implicitly_wait(10)

    @classmethod
    def tearDownClass(cls):
        cls.selenium.quit()
        super().tearDownClass()

    def test_login(self):
        self.selenium.get(f"{self.live_server_url}/admin/login/")
        username_input = self.selenium.find_element(By.NAME, "username")
        username_input.send_keys("admin")
        password_input = self.selenium.find_element(By.NAME, "password")
        password_input.send_keys("power")
        time.sleep(2)
        self.selenium.find_element(By.XPATH, '//input[@value="Log in"]').click()
        time.sleep(2)
