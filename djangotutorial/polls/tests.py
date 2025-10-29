import datetime

from django.test import TestCase
from django.urls import reverse
import re

class ServerTimeViewTests(TestCase):
    def test_server_time_returns_valid_response(self):
        """Comprova que la vista retorna codi 200 i contingut HTML correcte."""
        response = self.client.get(reverse('polls:server_time'))  # 👈 important el namespace
        self.assertEqual(response.status_code, 200)

        content = response.content.decode('utf-8')

        # 1️⃣ Comprovar que hi ha el títol correcte
        self.assertIn("Hora actual del servidor", content)

        # 2️⃣ Comprovar que hi ha una data/hora en format esperat
        pattern = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}"
        match = re.search(pattern, content)
        self.assertIsNotNone(match, "No s’ha trobat una data/hora vàlida al contingut.")