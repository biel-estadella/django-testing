# polls/tests_live.py
from django.test import LiveServerTestCase
from django.http import HttpRequest

class ServerTimeLiveTests(LiveServerTestCase):
    def test_server_time_page_is_accessible(self):
        """Comprova que el servidor real respon correctament a /polls/time/"""
        url = f"{self.live_server_url}/polls/time/"
        response = self.client.get(url)

        # DEBUG opcional:
        # print("HTML:", response.text)

        # 1 Codi 200 -> la pàgina existeix i respon
        self.assertEqual(response.status_code, 200)

        # 2 El contingut conté el títol
        self.assertIn("Hora actual del servidor", response.text)

        # 3 Hi ha una data amb el format correcte
        self.assertRegex(
            response.text,
            r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}",
            msg="No s’ha trobat la data/hora al contingut."
        )
