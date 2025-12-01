from django.test import LiveServerTestCase
from django.urls import reverse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from django.utils import timezone
from polls.models import Question

class PollsLiveServerTests(LiveServerTestCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        options = Options()
        options.add_argument("--headless")
        cls.browser = webdriver.Chrome(options=options)

    @classmethod
    def tearDownClass(cls):
        cls.browser.quit()
        super().tearDownClass()

    def test_index_loads_correctly(self):
        Question.objects.create(
            question_text="Live test question",
            pub_date=timezone.now()
        )
        url = f"{self.live_server_url}/polls/"
        self.browser.get(url)
        page_text = self.browser.page_source
        self.assertIn("Live test question", page_text)
