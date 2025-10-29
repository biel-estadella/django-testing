# polls/tests_live.py
from django.test import LiveServerTestCase
import requests
import re

class ServerTimeLiveTests(LiveServerTestCase):
    def test_server_time_page_is_accessible(self):
        """Comprova que el servidor real respon correctament a /polls/time/"""
        url = f"{self.live_server_url}/polls/time/"
        response = requests.get(url)

        # 1 Codi 200 -> la pàgina existeix i respon
        self.assertEqual(response.status_code, 200)

        # 2 El contingut conté el títol
        self.assertIn("Hora actual del servidor", response.text)

        # 3 Hi ha una data amb el format correcte
        match = re.search(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", response.text)
        self.assertIsNotNone(match, "No s’ha trobat la data/hora al contingut.")
