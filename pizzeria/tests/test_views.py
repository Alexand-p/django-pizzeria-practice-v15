from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from pizzeria.models import Client, Courier, EmployeeProfile, Pizza, PizzaCategory, PizzaSize, Sauce


class ViewTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin12345",
        )

        self.employee_user = User.objects.create_user(
            username="employee",
            email="employee@example.com",
            password="employee12345",
        )

        self.employee_profile = EmployeeProfile.objects.create(
            user=self.employee_user,
            birth_date=date(1995, 1, 1),
            phone="+375 (29) 111-22-33",
            position="Сотрудник",
        )

        self.category = PizzaCategory.objects.create(
            name="Мясные пиццы",
            description="Описание.",
        )

        self.size = PizzaSize.objects.create(
            name="Средняя",
            diameter_cm=30,
        )

        self.sauce = Sauce.objects.create(name="Томатный")

        self.pizza = Pizza.objects.create(
            name="Пепперони",
            category=self.category,
            size=self.size,
            description="Описание.",
            unit="шт.",
            price=Decimal("25.00"),
            is_active=True,
        )
        self.pizza.sauces.add(self.sauce)

        self.client_obj = Client.objects.create(
            first_name="Иван",
            last_name="Петров",
            birth_date=date(1995, 1, 1),
            phone="+375 (29) 123-45-67",
            email="ivan@example.com",
            address="Минск",
        )

        self.courier = Courier.objects.create(
            first_name="Павел",
            last_name="Курьер",
            birth_date=date(1992, 5, 5),
            phone="+375 (33) 765-43-21",
            is_active=True,
        )

    def test_home_page_available_for_guest(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_pizza_list_available_for_guest(self):
        response = self.client.get(reverse("pizza_list"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Пепперони")

    def test_pizza_detail_available_for_guest(self):
        response = self.client.get(reverse("pizza_detail", args=[self.pizza.id]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Пепперони")

    def test_employee_dashboard_requires_login(self):
        response = self.client.get(reverse("employee_dashboard"))
        self.assertEqual(response.status_code, 302)

    def test_employee_dashboard_available_for_employee(self):
        self.client.login(username="employee", password="employee12345")

        response = self.client.get(reverse("employee_dashboard"))

        self.assertEqual(response.status_code, 200)

    def test_api_requires_login(self):
        response = self.client.get(reverse("api_statistics"))
        self.assertEqual(response.status_code, 302)

    def test_api_available_for_authenticated_user(self):
        self.client.login(username="employee", password="employee12345")

        response = self.client.get(reverse("api_statistics"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/json")

    def test_pizza_crud_forbidden_for_guest(self):
        response = self.client.get(reverse("pizza_manage_list"))
        self.assertEqual(response.status_code, 302)

    def test_pizza_crud_available_for_superuser(self):
        self.client.login(username="admin", password="admin12345")

        response = self.client.get(reverse("pizza_manage_list"))

        self.assertEqual(response.status_code, 200)

    def test_client_crud_available_for_superuser(self):
        self.client.login(username="admin", password="admin12345")

        response = self.client.get(reverse("client_manage_list"))

        self.assertEqual(response.status_code, 200)

    def test_courier_crud_available_for_superuser(self):
        self.client.login(username="admin", password="admin12345")

        response = self.client.get(reverse("courier_manage_list"))

        self.assertEqual(response.status_code, 200)