from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from pizzeria.models import (
    Client,
    Courier,
    Order,
    OrderItem,
    Pizza,
    PizzaCategory,
    PizzaSize,
    Sauce,
)


class CrudExtraViewTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="admin12345",
        )

        self.category = PizzaCategory.objects.create(
            name="Мясные пиццы",
            description="Пиццы с мясом.",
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
            description="Острая пицца.",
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

        self.order = Order.objects.create(
            client=self.client_obj,
            courier=self.courier,
            sale_date=timezone.now(),
            delivery_date=timezone.now() + timedelta(hours=2),
            status=Order.STATUS_DELIVERED,
        )

        OrderItem.objects.create(
            order=self.order,
            pizza=self.pizza,
            quantity=2,
            price_at_sale=Decimal("25.00"),
        )

    def login_admin(self):
        self.client.login(username="admin", password="admin12345")

    def test_statistics_dashboard_available_for_superuser(self):
        self.login_admin()

        response = self.client.get(reverse("statistics_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Статистика")

    def test_time_info_page_available(self):
        response = self.client.get(reverse("time_info"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Europe/Minsk")

    def test_register_employee_post_valid_data(self):
        response = self.client.post(
            reverse("register"),
            data={
                "username": "new_employee",
                "first_name": "Олег",
                "last_name": "Сотрудник",
                "email": "new_employee@example.com",
                "birth_date": "1995-01-01",
                "phone": "+375 (29) 111-22-33",
                "password": "strongpass12345",
                "password_repeat": "strongpass12345",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(User.objects.filter(username="new_employee").exists())

    def test_create_pizza_as_superuser(self):
        self.login_admin()

        response = self.client.post(
            reverse("pizza_create"),
            data={
                "name": "Новая пицца",
                "category": self.category.id,
                "size": self.size.id,
                "sauces": [self.sauce.id],
                "description": "Описание новой пиццы.",
                "unit": "шт.",
                "price": "30.50",
                "is_active": "on",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(Pizza.objects.filter(name="Новая пицца").exists())

    def test_update_pizza_as_superuser(self):
        self.login_admin()

        response = self.client.post(
            reverse("pizza_update", args=[self.pizza.id]),
            data={
                "name": "Пепперони обновленная",
                "category": self.category.id,
                "size": self.size.id,
                "sauces": [self.sauce.id],
                "description": "Обновленное описание.",
                "unit": "шт.",
                "price": "28.00",
                "is_active": "on",
            },
        )

        self.assertEqual(response.status_code, 302)

        self.pizza.refresh_from_db()
        self.assertEqual(self.pizza.name, "Пепперони обновленная")

    def test_delete_pizza_as_superuser(self):
        self.login_admin()

        pizza = Pizza.objects.create(
            name="Для удаления",
            category=self.category,
            size=self.size,
            description="Будет удалена.",
            unit="шт.",
            price=Decimal("20.00"),
            is_active=True,
        )
        pizza.sauces.add(self.sauce)

        response = self.client.post(reverse("pizza_delete", args=[pizza.id]))

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Pizza.objects.filter(id=pizza.id).exists())

    def test_create_client_as_superuser(self):
        self.login_admin()

        response = self.client.post(
            reverse("client_create"),
            data={
                "first_name": "Анна",
                "last_name": "Сидорова",
                "birth_date": "1998-02-02",
                "phone": "+375 (44) 222-33-44",
                "email": "anna@example.com",
                "address": "Минск, ул. Центральная, 1",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(Client.objects.filter(email="anna@example.com").exists())

    def test_update_client_as_superuser(self):
        self.login_admin()

        response = self.client.post(
            reverse("client_update", args=[self.client_obj.id]),
            data={
                "first_name": "Иван",
                "last_name": "Обновленный",
                "birth_date": "1995-01-01",
                "phone": "+375 (29) 123-45-67",
                "email": "ivan@example.com",
                "address": "Новый адрес",
            },
        )

        self.assertEqual(response.status_code, 302)

        self.client_obj.refresh_from_db()
        self.assertEqual(self.client_obj.last_name, "Обновленный")

    def test_delete_client_as_superuser(self):
        self.login_admin()

        client_for_delete = Client.objects.create(
            first_name="Клиент",
            last_name="Удаляемый",
            birth_date=date(1990, 1, 1),
            phone="+375 (25) 111-22-33",
            email="delete_client@example.com",
            address="Минск",
        )

        response = self.client.post(reverse("client_delete", args=[client_for_delete.id]))

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Client.objects.filter(id=client_for_delete.id).exists())

    def test_create_courier_as_superuser(self):
        self.login_admin()

        response = self.client.post(
            reverse("courier_create"),
            data={
                "first_name": "Николай",
                "last_name": "Новый",
                "birth_date": "1991-03-03",
                "phone": "+375 (25) 333-44-55",
                "is_active": "on",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertTrue(Courier.objects.filter(phone="+375 (25) 333-44-55").exists())

    def test_update_courier_as_superuser(self):
        self.login_admin()

        response = self.client.post(
            reverse("courier_update", args=[self.courier.id]),
            data={
                "first_name": "Павел",
                "last_name": "Обновленный",
                "birth_date": "1992-05-05",
                "phone": "+375 (33) 765-43-21",
                "is_active": "on",
            },
        )

        self.assertEqual(response.status_code, 302)

        self.courier.refresh_from_db()
        self.assertEqual(self.courier.last_name, "Обновленный")

    def test_delete_courier_as_superuser(self):
        self.login_admin()

        courier_for_delete = Courier.objects.create(
            first_name="Курьер",
            last_name="Удаляемый",
            birth_date=date(1990, 1, 1),
            phone="+375 (44) 999-88-77",
            is_active=True,
        )

        response = self.client.post(reverse("courier_delete", args=[courier_for_delete.id]))

        self.assertEqual(response.status_code, 302)
        self.assertFalse(Courier.objects.filter(id=courier_for_delete.id).exists())

    def test_client_crud_forbidden_for_guest(self):
        response = self.client.get(reverse("client_manage_list"))

        self.assertEqual(response.status_code, 302)

    def test_courier_crud_forbidden_for_guest(self):
        response = self.client.get(reverse("courier_manage_list"))

        self.assertEqual(response.status_code, 302)