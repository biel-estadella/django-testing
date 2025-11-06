from django.test import TestCase
from django.urls import reverse

class ExcusaViewTests(TestCase):
    def test_index_page_returns_200(self):
	#Comprova que la pàgina principal carrega correctament (HTTP 200).
        response = self.client.get(reverse('index'))
        self.assertEqual(response.status_code, 200)

    def test_index_page_contains_excusa(self):
        #Comprova que la pàgina mostra alguna excusa aleatòria.
        response = self.client.get(reverse('index'))
        content = response.content.decode('utf-8')
        self.assertIn("Excusa del dia", content)
        self.assertNotIn("No polls are available.", content)
        # Comprova que hi ha almenys una frase dins el <p>...</p>
        self.assertRegex(content, r"<p>.*</p>")
