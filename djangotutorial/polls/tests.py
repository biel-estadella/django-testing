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
        # Per defecte, Django ordena per data, el més recent primer
        self.assertQuerySetEqual(
            response.context["latest_question_list"],
            [question2, question1],
        )

    
    def test_index_view_has_current_time(self):
        #Test Gerard
        """
        La pàgina d'índex ha de tenir una variable 'current_time' al context.
        """
        response = self.client.get(reverse("polls:index"))
        
        # 1. Comprovem que 'current_time' existeix al context
        self.assertIn("current_time", response.context)
        
        # 2. Comprovem que el valor és (aproximadament) el temps actual
        ara = timezone.now()
        self.assertAlmostEqual(
            response.context["current_time"], 
            ara, 
            delta=datetime.timedelta(seconds=1) # Donem 1 segon de marge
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


# --- INICIO: Clases resultantes de la Fusión ---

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
        """
        Comprueba que la página /motivation/ carga correctamente (HTTP 200).
        """
        response = self.client.get(reverse("polls:motivation"))
        self.assertEqual(response.status_code, 200)

    def test_motivation_displays_phrase(self):
        """
        Comprueba que la respuesta contiene al menos una de las frases motivadoras.
        """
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
        """
        La pàgina d'estadístiques ha de carregar i mostrar 0 
        quan no hi ha preguntes, opcions ni vots.
        """
        response = self.client.get(reverse('polls:statistics'))
        
        # 1. Comprova el codi de resposta HTTP (ha de ser 200 OK)
        self.assertEqual(response.status_code, 200)
        
        # 2. Comprova que es fa servir la plantilla correcta
        self.assertTemplateUsed(response, 'polls/statistics.html')
        
        # 3. Comprova que les variables al context són 0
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

        q = Question.objects.create(question_text="Pregunta Test", pub_date=timezone.now())
        c = q.choice_set.create(choice_text="Opció Prova")
        c.votes += 1
        c.save()

        # El format de la data ha de ser compatible amb la plantilla.
        expected_time_str = c.last_voted.strftime("%#d %b %Y %H:%M:%S") 
        url = reverse('polls:results', args=(q.id,))
        response = self.client.get(url)

        expected_substring = f"(Darrera votacio: {expected_time_str})"

        self.assertContains(response, expected_substring)
        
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
        """
        La pàgina d'estadístiques ha de mostrar el recompte correcte
        de preguntes i opcions.
        """
        # Creem una pregunta amb 2 opcions
        q = Question.objects.create(question_text="Test question", pub_date=timezone.now())
        q.choice_set.create(choice_text="Choice 1", votes=0)
        q.choice_set.create(choice_text="Choice 2", votes=0)

        response = self.client.get(reverse("polls:statsnil"))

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
        
        response = self.client.get(reverse("polls:statsnil"))
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total de Preguntes: 0")
        self.assertContains(response, "Total d'Opcions: 0")
        
        # Opcional: Comprovar el context també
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
        """Si no hi ha preguntes, mostra zeros."""
        response = self.client.get(reverse("polls:stats"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total de preguntes: 0")
        self.assertContains(response, "Total de vots: 0")

    def test_stats_view_with_data(self):
        """Mostra correctament les estadístiques amb dades."""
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
        """Comprova que la vista retorna codi 200 i contingut HTML correcte."""
        response = self.client.get(reverse('polls:server_time'))  
        self.assertEqual(response.status_code, 200)

        content = response.content.decode('utf-8')

        # 1 Comprovar que hi ha el títol correcte
        self.assertIn("Hora actual del servidor", content)
        
        self.assertRegex(
            response.text,
            r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}",
            msg="No s’ha trobat la data/hora al contingut."
        )

class ExcusaViewTests(TestCase):
    def test_index_page_returns_200(self):
	#Comprova que la pàgina principal carrega correctament (HTTP 200).
        response = self.client.get(reverse('polls:index'))
        self.assertEqual(response.status_code, 200)

    def test_index_page_contains_excusa(self):
        #Comprova que la pàgina mostra alguna excusa aleatòria.
        response = self.client.get(reverse('polls:index'))
        content = response.content.decode('utf-8')
        self.assertIn("Excusa del dia", content)
        # Comprova que hi ha almenys una frase dins el <p>...</p>
        self.assertRegex(content, r"<p>.*</p>")

class MotivationPolViewTests(TestCase):
    def test_motivation_page_returns_200(self):
        response = self.client.get(reverse("polls:motivationpol"))
        self.assertEqual(response.status_code, 200)

    def test_motivation_displays_phrase(self):
        response = self.client.get(reverse("polls:motivationpol"))
        content = response.content.decode()
        
        self.assertTrue(len(content) > 0)  # Comprova que hi ha text.

# --- FIN: Clases resultantes de la Fusión ---
