from datetime import date
from decimal import Decimal

from django.test import TestCase
from django.urls import reverse

from pizzeria.models import (
    FAQEntry,
    News,
    Order,
    OrderItem,
    Partner,
    Pizza,
    PizzaCategory,
    PizzaSize,
    PromoCode,
    StaffContact,
)


class SiteCompletionPageTests(TestCase):
    def test_required_public_pages_render(self):
        for route in (
            "about",
            "news_list",
            "faq",
            "contacts",
            "privacy",
            "vacancies",
            "reviews",
            "promo_codes",
            "demo",
            "cart",
        ):
            with self.subTest(route=route):
                response = self.client.get(reverse(route))
                self.assertEqual(response.status_code, 200)

    def test_migration_seeds_seven_or_more_news(self):
        self.assertGreaterEqual(News.objects.filter(is_published=True).count(), 7)

    def test_faq_contacts_and_partners_are_database_backed(self):
        self.assertGreaterEqual(FAQEntry.objects.filter(is_published=True).count(), 1)
        self.assertGreaterEqual(StaffContact.objects.filter(is_active=True).count(), 1)
        self.assertGreaterEqual(Partner.objects.filter(is_active=True).count(), 1)
        self.assertEqual(self.client.get(reverse("faq")).status_code, 200)
        self.assertEqual(self.client.get(reverse("contacts")).status_code, 200)

    def test_promo_check_persists_code_in_session(self):
        promo = PromoCode.objects.create(
            code="TEST15",
            description="Тестовая скидка",
            discount_percent=15,
            active=True,
        )
        response = self.client.post(reverse("check_promo"), {"code": promo.code})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["valid"])
        self.assertEqual(self.client.session["cart_promo"], promo.code)

    def test_cart_add_and_checkout_create_order(self):
        category = PizzaCategory.objects.create(name="Тестовая категория")
        size = PizzaSize.objects.create(name="Тестовый размер", diameter_cm=30)
        pizza = Pizza.objects.create(
            name="Тестовая пицца",
            category=category,
            size=size,
            description="Тест",
            price=Decimal("20.00"),
            is_active=True,
        )
        add_response = self.client.post(reverse("cart_add", args=[pizza.pk]), {"quantity": 2})
        self.assertEqual(add_response.status_code, 302)
        self.assertEqual(self.client.session["cart"][str(pizza.pk)], 2)

        PromoCode.objects.create(
            code="CART10",
            description="Скидка для теста",
            discount_percent=10,
            active=True,
        )
        promo_response = self.client.post(reverse("check_promo"), {"code": "CART10"})
        self.assertTrue(promo_response.json()["valid"])

        checkout_response = self.client.post(
            reverse("checkout"),
            {
                "first_name": "Тест",
                "last_name": "Пользователь",
                "birth_date": date(1990, 1, 1).isoformat(),
                "phone": "+375 (29) 123-45-67",
                "email": "test@example.com",
                "address": "Минск, тестовая улица, 1",
                "payment_method": "cash",
            },
        )
        self.assertEqual(checkout_response.status_code, 200)
        self.assertContains(checkout_response, "Реальная оплата не выполнялась")
        self.assertFalse(self.client.session.get("cart"))
        order = Order.objects.latest("id")
        item = OrderItem.objects.get(order=order)
        self.assertEqual(item.price_at_sale, Decimal("18.00"))
        self.assertEqual(order.total_price, Decimal("36.00"))
