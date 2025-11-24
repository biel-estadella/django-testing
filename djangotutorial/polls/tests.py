from django.test import LiveServerTestCase
from selenium.webdriver.firefox.webdriver import WebDriver

class IndexPageLiveTest(LiveServerTestCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.selenium = WebDriver()
        cls.selenium.implicitly_wait(10)

    @classmethod
    def tearDownClass(cls):
        cls.selenium.quit()
        super().tearDownClass()

    def test_index_page_contains_enquestes(self):
        self.selenium.get(f"{self.live_server_url}/")
        body_text = self.selenium.find_element("tag name", "body").text
        self.assertIn("Enquestes", body_text)

from django.test import TestCase
from django.urls import reverse

class MotivationViewTests(TestCase):
    def test_motivation_page_returns_200(self):
        response = self.client.get(reverse("motivation"))
        self.assertEqual(response.status_code, 200)

    def test_motivation_displays_phrase(self):
        response = self.client.get(reverse("motivation"))
        content = response.content.decode()
        
        self.assertTrue(len(content) > 0)  # Comprova que hi ha text
