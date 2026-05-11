from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from pizzeria.models import (
    Client,
    Courier,
    EmployeeProfile,
    Order,
    OrderItem,
    Pizza,
    PizzaCategory,
    PizzaSize,
    Sauce,
)


class Command(BaseCommand):
    help = "Fill database with demo data for the pizzeria project."

    def handle(self, *args, **options):
        self.stdout.write("Creating demo data...")

        # Categories
        category_names = [
            ("Мясные пиццы", "Пиццы с мясом, ветчиной, беконом и колбасками."),
            ("Сырные пиццы", "Пиццы с несколькими видами сыра."),
            ("Вегетарианские пиццы", "Пиццы с овощами, грибами и зеленью."),
            ("Острые пиццы", "Пиццы с острыми соусами и перцем."),
        ]

        categories = {}
        for name, description in category_names:
            category, _ = PizzaCategory.objects.get_or_create(
                name=name,
                defaults={"description": description},
            )
            categories[name] = category

        # Sizes
        size_data = [
            ("Маленькая", 25),
            ("Средняя", 30),
            ("Большая", 35),
        ]

        sizes = {}
        for name, diameter in size_data:
            size, _ = PizzaSize.objects.get_or_create(
                name=name,
                defaults={"diameter_cm": diameter},
            )
            sizes[name] = size

        # Sauces
        sauce_names = [
            "Томатный",
            "Сливочный",
            "Барбекю",
            "Чесночный",
            "Острый чили",
        ]

        sauces = {}
        for name in sauce_names:
            sauce, _ = Sauce.objects.get_or_create(name=name)
            sauces[name] = sauce

        # Pizzas
        pizza_data = [
            {
                "name": "Пепперони",
                "category": "Мясные пиццы",
                "size": "Средняя",
                "price": "24.90",
                "sauces": ["Томатный", "Острый чили"],
                "description": "Классическая пицца с пепперони и сыром моцарелла.",
            },
            {
                "name": "Четыре сыра",
                "category": "Сырные пиццы",
                "size": "Средняя",
                "price": "27.50",
                "sauces": ["Сливочный"],
                "description": "Пицца с моцареллой, дорблю, пармезаном и чеддером.",
            },
            {
                "name": "Маргарита",
                "category": "Сырные пиццы",
                "size": "Маленькая",
                "price": "18.90",
                "sauces": ["Томатный"],
                "description": "Пицца с томатным соусом, сыром и базиликом.",
            },
            {
                "name": "Барбекю Чикен",
                "category": "Мясные пиццы",
                "size": "Большая",
                "price": "31.90",
                "sauces": ["Барбекю"],
                "description": "Пицца с курицей, луком, сыром и соусом барбекю.",
            },
            {
                "name": "Гавайская",
                "category": "Мясные пиццы",
                "size": "Средняя",
                "price": "25.40",
                "sauces": ["Томатный"],
                "description": "Пицца с ветчиной, ананасом и сыром.",
            },
            {
                "name": "Овощная",
                "category": "Вегетарианские пиццы",
                "size": "Средняя",
                "price": "22.30",
                "sauces": ["Томатный", "Чесночный"],
                "description": "Пицца с томатами, перцем, грибами и зеленью.",
            },
            {
                "name": "Грибная",
                "category": "Вегетарианские пиццы",
                "size": "Маленькая",
                "price": "20.00",
                "sauces": ["Сливочный", "Чесночный"],
                "description": "Пицца с шампиньонами и сливочным соусом.",
            },
            {
                "name": "Острая мясная",
                "category": "Острые пиццы",
                "size": "Большая",
                "price": "33.20",
                "sauces": ["Острый чили", "Томатный"],
                "description": "Острая пицца с мясом, перцем халапеньо и соусом чили.",
            },
            {
                "name": "Карбонара",
                "category": "Мясные пиццы",
                "size": "Средняя",
                "price": "28.70",
                "sauces": ["Сливочный"],
                "description": "Пицца с беконом, сыром и сливочным соусом.",
            },
            {
                "name": "Сырная с чесноком",
                "category": "Сырные пиццы",
                "size": "Большая",
                "price": "29.90",
                "sauces": ["Чесночный", "Сливочный"],
                "description": "Большая сырная пицца с чесночным соусом.",
            },
        ]

        pizzas = []
        for item in pizza_data:
            pizza, _ = Pizza.objects.get_or_create(
                name=item["name"],
                defaults={
                    "category": categories[item["category"]],
                    "size": sizes[item["size"]],
                    "price": Decimal(item["price"]),
                    "description": item["description"],
                    "unit": "шт.",
                    "is_active": True,
                },
            )
            pizza.sauces.set([sauces[sauce_name] for sauce_name in item["sauces"]])
            pizzas.append(pizza)

        # Clients
        client_data = [
            ("Иван", "Петров", "1995-04-12", "+375 (29) 111-22-33", "ivan.petrov@example.com", "Минск, ул. Ленина, 10"),
            ("Анна", "Сидорова", "1998-07-21", "+375 (33) 222-33-44", "anna.sidorova@example.com", "Минск, пр. Победителей, 15"),
            ("Сергей", "Козлов", "1990-02-02", "+375 (44) 333-44-55", "sergey.kozlov@example.com", "Минск, ул. Немига, 8"),
            ("Мария", "Иванова", "1997-11-18", "+375 (25) 444-55-66", "maria.ivanova@example.com", "Минск, ул. Сурганова, 22"),
            ("Дмитрий", "Смирнов", "1989-01-30", "+375 (29) 555-66-77", "dmitry.smirnov@example.com", "Минск, ул. Притыцкого, 40"),
            ("Ольга", "Мороз", "1993-09-09", "+375 (33) 666-77-88", "olga.moroz@example.com", "Минск, ул. Якуба Коласа, 5"),
            ("Алексей", "Волков", "1988-12-14", "+375 (44) 777-88-99", "alex.volkov@example.com", "Минск, ул. Кальварийская, 17"),
            ("Елена", "Орлова", "1996-05-25", "+375 (25) 888-99-00", "elena.orlova@example.com", "Минск, ул. Гикало, 12"),
            ("Павел", "Никитин", "1992-06-16", "+375 (29) 123-45-67", "pavel.nikitin@example.com", "Минск, ул. Маяковского, 3"),
            ("Татьяна", "Белова", "1999-08-28", "+375 (33) 234-56-78", "tatiana.belova@example.com", "Минск, ул. Беды, 19"),
        ]

        clients = []
        for first_name, last_name, birth, phone, email, address in client_data:
            client, _ = Client.objects.get_or_create(
                email=email,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "birth_date": date.fromisoformat(birth),
                    "phone": phone,
                    "address": address,
                },
            )
            clients.append(client)

        # Couriers
        courier_data = [
            ("Андрей", "Курилов", "1994-03-10", "+375 (29) 345-67-89"),
            ("Максим", "Лебедев", "1991-10-05", "+375 (33) 456-78-90"),
            ("Николай", "Федоров", "1987-12-22", "+375 (44) 567-89-01"),
        ]

        couriers = []
        for first_name, last_name, birth, phone in courier_data:
            courier, _ = Courier.objects.get_or_create(
                phone=phone,
                defaults={
                    "first_name": first_name,
                    "last_name": last_name,
                    "birth_date": date.fromisoformat(birth),
                    "is_active": True,
                },
            )
            couriers.append(courier)

        # Employee user and profile
        employee_user, _ = User.objects.get_or_create(
            username="employee",
            defaults={
                "first_name": "Олег",
                "last_name": "Сотрудник",
                "email": "employee@example.com",
                "is_staff": False,
            },
        )
        employee_user.set_password("employee12345")
        employee_user.save()

        employee_profile, _ = EmployeeProfile.objects.get_or_create(
            user=employee_user,
            defaults={
                "birth_date": date(1994, 5, 20),
                "phone": "+375 (29) 678-90-12",
                "position": "Сотрудник отдела заказов",
            },
        )
        employee_profile.clients.set(clients[:6])

        # Orders
        for index in range(10):
            sale_date = timezone.now() - timedelta(days=9 - index)
            delivery_date = sale_date + timedelta(hours=2)

            order, created = Order.objects.get_or_create(
                client=clients[index],
                sale_date=sale_date,
                defaults={
                    "courier": couriers[index % len(couriers)],
                    "employee": employee_profile,
                    "delivery_date": delivery_date,
                    "status": Order.STATUS_DELIVERED if index < 8 else Order.STATUS_IN_PROGRESS,
                    "comment": "Демо-заказ для практической работы.",
                },
            )

            if created:
                first_pizza = pizzas[index % len(pizzas)]
                second_pizza = pizzas[(index + 3) % len(pizzas)]

                OrderItem.objects.create(
                    order=order,
                    pizza=first_pizza,
                    quantity=(index % 3) + 1,
                    price_at_sale=first_pizza.price,
                )

                OrderItem.objects.create(
                    order=order,
                    pizza=second_pizza,
                    quantity=1,
                    price_at_sale=second_pizza.price,
                )

        self.stdout.write(self.style.SUCCESS("Demo data created successfully."))
        self.stdout.write("Admin user is not changed.")
        self.stdout.write("Employee login: employee")
        self.stdout.write("Employee password: employee12345")