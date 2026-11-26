from django.db import migrations, models


def seed_site_content(apps, schema_editor):
    News = apps.get_model("pizzeria", "News")
    FAQEntry = apps.get_model("pizzeria", "FAQEntry")
    StaffContact = apps.get_model("pizzeria", "StaffContact")
    Partner = apps.get_model("pizzeria", "Partner")
    PromoCode = apps.get_model("pizzeria", "PromoCode")
    Vacancy = apps.get_model("pizzeria", "Vacancy")

    articles = [
        ("Как выбрать идеальную пиццу", "Подбираем сочетание теста, соуса и начинки под любой вкус.", "news-pizza-choice.svg", "Выбор пиццы начинается с основы: тонкое или пышное тесто. Затем определите соус и главные ингредиенты. Для первого заказа попробуйте классические сочетания, а затем экспериментируйте с сезонными продуктами."),
        ("Секреты правильного теста", "Рассказываем, почему тесту нужно время для ферментации.", "news-dough.svg", "Хорошее тесто требует точных пропорций, качественной муки и времени. Медленная ферментация помогает раскрыть вкус и получить лёгкую структуру бортиков. Перед выпечкой тесто доводят до комнатной температуры."),
        ("Моцарелла и другие сыры", "Разбираемся, какие сыры лучше всего подходят для пиццы.", "news-cheese.svg", "Моцарелла даёт мягкое плавление, пармезан добавляет солоноватую глубину, а дорблю — выразительную пикантность. Сочетание сыров должно поддерживать начинку, а не перебивать её."),
        ("Овощи в сезонном меню", "Сезонные овощи делают вкус пиццы ярче и разнообразнее.", "news-vegetables.svg", "Сладкий перец, томаты, грибы и зелень добавляют текстуру и свежесть. Овощи с высоким содержанием влаги предварительно подготавливают, чтобы основа оставалась хрустящей."),
        ("Как работает доставка", "Показываем путь заказа от кухни до двери клиента.", "news-delivery.svg", "После подтверждения заказ поступает на кухню. Готовую пиццу упаковывают в термокороб, назначают курьера и передают адресату. Время доставки зависит от расстояния и загрузки кухни."),
        ("Идеи для семейного ужина", "Несколько сочетаний пиццы, которые удобно разделить за одним столом.", "news-family.svg", "Для компании удобно заказать несколько разных вкусов: мясную, сырную и овощную пиццу. Добавьте напитки и лёгкий салат — так каждый найдёт подходящий вариант."),
        ("Как использовать промокоды", "Проверяйте срок действия и условия акций перед оформлением заказа.", "news-promo.svg", "Введите код в поле промокода до подтверждения заказа. Система проверит срок действия и рассчитает скидку. Обычно промокоды не суммируются с другими предложениями."),
    ]
    for title, summary, image, body in articles:
        News.objects.update_or_create(title=title, defaults={"summary": summary, "image": f"images/{image}", "body": body, "is_published": True})
    # Keep any earlier introductory item but make sure it has a useful card summary and image.
    for item in News.objects.filter(summary=""):
        item.summary = "Новости, советы и события нашей учебной пиццерии."
        item.image = "images/news-pizza-choice.svg"
        item.save(update_fields=["summary", "image"])

    faqs = [
        ("Как оформить заказ?", "Откройте каталог, выберите пиццу и добавьте её в корзину. На странице корзины можно изменить количество и перейти к демонстрационному оформлению заказа."),
        ("Какие размеры доступны?", "Диаметр и название размера указаны в карточке каждой пиццы. Ассортимент демонстрационный и редактируется администратором."),
        ("Что такое топпинг?", "Топпинг — дополнительный ингредиент, который добавляют к основной начинке пиццы."),
        ("Можно ли применить промокод?", "Да. Введите код на странице акций или в корзине. Система проверит активность, срок действия и применит процент скидки к сумме."),
        ("Сколько занимает доставка?", "На учебном сайте время не рассчитывается автоматически. Для реального заказа оно зависит от адреса и загрузки курьеров."),
        ("Можно ли оставить отзыв?", "Да. Для публикации отзыва нужно войти в аккаунт, выбрать оценку от 1 до 5 и отправить текст."),
    ]
    for question, answer in faqs:
        FAQEntry.objects.get_or_create(question=question, defaults={"answer": answer, "is_published": True})

    contacts = [
        ("Алексей Орлов", "Администратор проекта", "Поддержка сайта, контроль каталога и обработка обращений.", "+375 (29) 100-00-01", "admin@pizzeria.example", "images/staff-manager.jpg", 1),
        ("Ольга Миронова", "Менеджер заказов", "Консультация по меню, составу пиццы и статусу заказа.", "+375 (29) 100-00-02", "orders@pizzeria.example", "images/staff-orders.jpg", 2),
        ("Андрей Волков", "Координатор доставки", "Координация курьеров и вопросов по доставке.", "+375 (29) 100-00-03", "delivery@pizzeria.example", "images/staff-courier.jpg", 3),
    ]
    for name, position, description, phone, email, photo, order in contacts:
        StaffContact.objects.get_or_create(email=email, defaults={"name": name, "position": position, "description": description, "phone": phone, "photo": photo, "sort_order": order, "is_active": True})

    partners = [
        ("Савушкин продукт", "https://savushkin.by/", "images/partner-greenfield.svg", "Молочные продукты и сыры"),
        ("Евроопт", "https://evroopt.by/", "images/partner-dairy.svg", "Поставщик продуктов"),
        ("Европочта", "https://evropochta.by/", "images/partner-courier.svg", "Логистический партнёр"),
    ]
    for name, website, logo, description in partners:
        Partner.objects.get_or_create(name=name, defaults={"website": website, "logo": logo, "description": description, "is_active": True})

    PromoCode.objects.get_or_create(code="PIZZA10", defaults={"description": "Скидка 10% на демонстрационный заказ", "discount_percent": 10, "active": True})
    PromoCode.objects.get_or_create(code="WELCOME15", defaults={"description": "Приветственная скидка 15%", "discount_percent": 15, "active": True})
    PromoCode.objects.get_or_create(code="OLD5", defaults={"description": "Архивный пример промокода", "discount_percent": 5, "active": False})
    Vacancy.objects.get_or_create(title="Повар-пиццайоло", defaults={"description": "Приготовление пиццы по технологическим картам, контроль качества ингредиентов и чистоты рабочего места.", "is_active": True})
    Vacancy.objects.get_or_create(title="Менеджер заказов", defaults={"description": "Консультация клиентов, приём заказов и координация работы кухни.", "is_active": True})


def noop_reverse(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [("pizzeria", "0003_sample_content")]
    operations = [
        migrations.AddField(model_name="news", name="summary", field=models.CharField(blank=True, max_length=260, verbose_name="Краткое содержание")),
        migrations.AddField(model_name="news", name="image", field=models.CharField(blank=True, max_length=255, verbose_name="Путь к изображению")),
        migrations.CreateModel(name="FAQEntry", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("question", models.CharField(max_length=220, verbose_name="Вопрос / термин")), ("answer", models.TextField(verbose_name="Развёрнутый ответ")), ("created_at", models.DateTimeField(auto_now_add=True, verbose_name="Дата добавления")), ("is_published", models.BooleanField(default=True, verbose_name="Опубликован"))], options={"ordering": ["-created_at", "question"], "verbose_name": "Вопрос и термин", "verbose_name_plural": "Словарь и FAQ"}),
        migrations.CreateModel(name="StaffContact", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("name", models.CharField(max_length=120, verbose_name="Имя сотрудника")), ("position", models.CharField(max_length=120, verbose_name="Должность")), ("description", models.TextField(verbose_name="Обязанности")), ("phone", models.CharField(max_length=40, verbose_name="Телефон")), ("email", models.EmailField(max_length=254, verbose_name="Электронная почта")), ("photo", models.CharField(blank=True, max_length=255, verbose_name="Путь к фотографии")), ("sort_order", models.PositiveSmallIntegerField(default=0, verbose_name="Порядок отображения")), ("is_active", models.BooleanField(default=True, verbose_name="Показывать на сайте"))], options={"ordering": ["sort_order", "name"], "verbose_name": "Контакт сотрудника", "verbose_name_plural": "Контакты сотрудников"}),
        migrations.CreateModel(name="Partner", fields=[("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")), ("name", models.CharField(max_length=120, verbose_name="Компания-партнёр")), ("website", models.URLField(verbose_name="Сайт партнёра")), ("logo", models.CharField(max_length=255, verbose_name="Путь к логотипу")), ("description", models.CharField(blank=True, max_length=200, verbose_name="Описание")), ("is_active", models.BooleanField(default=True, verbose_name="Показывать на сайте"))], options={"ordering": ["name"], "verbose_name": "Партнёр", "verbose_name_plural": "Партнёры"}),
        migrations.RunPython(seed_site_content, noop_reverse),
    ]
