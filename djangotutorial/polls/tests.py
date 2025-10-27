import datetime

from django.test import TestCase
from django.utils import timezone

from .models import Question
from django.urls import reverse
import re

class ServerTimeViewTests(TestCase):
    def test_server_time_returns_current_time_format(self):
        """La vista /polls/time/ ha de retornar l’hora amb el format correcte."""
        response = self.client.get(reverse('polls:server_time')) 
        self.assertEqual(response.status_code, 200)

        content = response.content.decode('utf-8')
        match = re.search(r"\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}", content)
        self.assertIsNotNone(match, "No s’ha trobat una data/hora vàlida al contingut.")


'''
class QuestionModelTests(TestCase):
    def test_was_published_recently_with_future_question(self):
        """
        was_published_recently() returns False for questions whose pub_date
        is in the future.
        """
        time = timezone.now() + datetime.timedelta(days=30)
        future_question = Question(pub_date=time)
        self.assertIs(future_question.was_published_recently(), False)*/
        
'''