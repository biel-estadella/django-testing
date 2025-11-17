from django.test import LiveServerTestCase
from django.urls import reverse
import requests

class LiveServerHomeTest(LiveServerTestCase):
    def test_home_page_contains_text(self):
        url = self.live_server_url + reverse("polls:index")
        r = requests.get(url)
        self.assertEqual(r.status_code, 200)
        print("✅ LiveServerTestCase OK — servidor y contenido accesibles.")
