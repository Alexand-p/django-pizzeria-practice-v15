from datetime import date, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase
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
    phone_validator,
    validate_age_18,
)


class ModelTests(TestCase):
    def setUp(self):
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

        self.client = Client.objects.create(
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

    def test_pizza_string_representation(self):
        self.assertIn("Пепперони", str(self.pizza))

    def test_phone_validator_accepts_valid_phone(self):
        try:
            phone_validator("+375 (29) 123-45-67")
        except ValidationError:
            self.fail("Valid phone number was rejected.")

    def test_phone_validator_rejects_invalid_phone(self):
        with self.assertRaises(ValidationError):
            phone_validator("12345")

    def test_validate_age_18_accepts_adult(self):
        try:
            validate_age_18(date(1990, 1, 1))
        except ValidationError:
            self.fail("Adult birth date was rejected.")

    def test_validate_age_18_rejects_minor(self):
        minor_birth_date = date.today() - timedelta(days=365 * 10)

        with self.assertRaises(ValidationError):
            validate_age_18(minor_birth_date)

    def test_order_item_total_price(self):
        order = Order.objects.create(
            client=self.client,
            courier=self.courier,
            sale_date=timezone.now(),
            delivery_date=timezone.now() + timedelta(hours=2),
            status=Order.STATUS_NEW,
        )

        item = OrderItem.objects.create(
            order=order,
            pizza=self.pizza,
            quantity=2,
            price_at_sale=Decimal("25.00"),
        )

        self.assertEqual(item.total_price, Decimal("50.00"))

    def test_order_total_price(self):
        order = Order.objects.create(
            client=self.client,
            courier=self.courier,
            sale_date=timezone.now(),
            delivery_date=timezone.now() + timedelta(hours=2),
            status=Order.STATUS_NEW,
        )

        OrderItem.objects.create(
            order=order,
            pizza=self.pizza,
            quantity=3,
            price_at_sale=Decimal("25.00"),
        )

        self.assertEqual(order.total_price, Decimal("75.00"))

    def test_order_delivery_date_cannot_be_before_sale_date(self):
        order = Order(
            client=self.client,
            courier=self.courier,
            sale_date=timezone.now(),
            delivery_date=timezone.now() - timedelta(hours=2),
            status=Order.STATUS_NEW,
        )

        with self.assertRaises(ValidationError):
            order.clean()