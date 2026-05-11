from datetime import date, timedelta

from django.test import TestCase

from pizzeria.forms import ClientForm, CourierForm


class FormTests(TestCase):
    def test_client_form_valid_data(self):
        form = ClientForm(
            data={
                "first_name": "Иван",
                "last_name": "Петров",
                "birth_date": "1995-01-01",
                "phone": "+375 (29) 123-45-67",
                "email": "ivan@example.com",
                "address": "Минск",
            }
        )

        self.assertTrue(form.is_valid())

    def test_client_form_invalid_phone(self):
        form = ClientForm(
            data={
                "first_name": "Иван",
                "last_name": "Петров",
                "birth_date": "1995-01-01",
                "phone": "12345",
                "email": "ivan@example.com",
                "address": "Минск",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("phone", form.errors)

    def test_client_form_minor_is_invalid(self):
        minor_birth_date = date.today() - timedelta(days=365 * 10)

        form = ClientForm(
            data={
                "first_name": "Иван",
                "last_name": "Петров",
                "birth_date": minor_birth_date.isoformat(),
                "phone": "+375 (29) 123-45-67",
                "email": "ivan@example.com",
                "address": "Минск",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("birth_date", form.errors)

    def test_courier_form_valid_data(self):
        form = CourierForm(
            data={
                "first_name": "Павел",
                "last_name": "Курьер",
                "birth_date": "1992-05-05",
                "phone": "+375 (33) 765-43-21",
                "is_active": "on",
            }
        )

        self.assertTrue(form.is_valid())

    def test_courier_form_invalid_phone(self):
        form = CourierForm(
            data={
                "first_name": "Павел",
                "last_name": "Курьер",
                "birth_date": "1992-05-05",
                "phone": "wrong",
                "is_active": "on",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("phone", form.errors)