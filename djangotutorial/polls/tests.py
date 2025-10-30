from django.test import TestCase
from django.urls import reverse

class MenuTests(TestCase):
    def test_menu_links_are_present(self):
        """Comprova que el menú de navegació conté els enllaços principals"""
        response = self.client.get(reverse("polls:index"))
        self.assertContains(response, "Inici")
        self.assertContains(response, "Enquestes")
        self.assertContains(response, "Resultats")
        self.assertContains(response, "Administració")
