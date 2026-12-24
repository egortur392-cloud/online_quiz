from django.test import TestCase
from models import Book
class BookModelTest (TestCase):
    def setUp(self):
        Book.objects.create(title="Django для профі", author="Guido")

    def test_string_representation (self):
        book = Book.objects.get(id=1)
        self.assertEqual(str(book), "Django для профі")