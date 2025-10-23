from django.test import LiveServerTestCase
from django.urls import reverse

class PollsLiveServerTests(LiveServerTestCase):
    def test_homepage_status(self):
        response = self.client.get(reverse("polls:index"))
        self.assertEqual(response.status_code, 200)
