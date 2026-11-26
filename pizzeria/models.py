from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MaxValueValidator, MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone


phone_validator = RegexValidator(
    regex=r"^\+375 \((25|29|33|44)\) \d{3}-\d{2}-\d{2}$",
    message="Телефон должен быть в формате +375 (29) XXX-XX-XX.",
)


def validate_age_18(value):
    today = date.today()
    age = today.year - value.year - ((today.month, today.day) < (value.month, value.day))

    if age < 18:
        raise ValidationError("Клиенты и сотрудники должны быть старше 18 лет.")


class PizzaCategory(models.Model):
    name = models.CharField("Название категории", max_length=100, unique=True)
    description = models.TextField("Описание", blank=True)

    class Meta:
        verbose_name = "Категория пиццы"
        verbose_name_plural = "Категории пицц"
        ordering = ["name"]

    def __str__(self):
        return self.name


class PizzaSize(models.Model):
    name = models.CharField("Размер", max_length=50, unique=True)
    diameter_cm = models.PositiveIntegerField("Диаметр, см")

    class Meta:
        verbose_name = "Размер пиццы"
        verbose_name_plural = "Размеры пиццы"
        ordering = ["diameter_cm"]

    def __str__(self):
        return f"{self.name} ({self.diameter_cm} см)"


class Sauce(models.Model):
    name = models.CharField("Название соуса", max_length=100, unique=True)

    class Meta:
        verbose_name = "Соус"
        verbose_name_plural = "Соусы"
        ordering = ["name"]

    def __str__(self):
        return self.name


class Pizza(models.Model):
    name = models.CharField("Название", max_length=150)
    category = models.ForeignKey(
        PizzaCategory,
        on_delete=models.PROTECT,
        related_name="pizzas",
        verbose_name="Категория",
    )
    size = models.ForeignKey(
        PizzaSize,
        on_delete=models.PROTECT,
        related_name="pizzas",
        verbose_name="Размер",
    )
    sauces = models.ManyToManyField(
        Sauce,
        related_name="pizzas",
        verbose_name="Соусы",
    )
    description = models.TextField("Описание", blank=True)
    unit = models.CharField("Единица измерения", max_length=30, default="шт.")
    price = models.DecimalField(
        "Цена",
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    is_active = models.BooleanField("Доступна к заказу", default=True)
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)
    updated_at = models.DateTimeField("Дата изменения", auto_now=True)

    class Meta:
        verbose_name = "Пицца"
        verbose_name_plural = "Ассортимент пицц"
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} — {self.price} BYN"


class Client(models.Model):
    first_name = models.CharField("Имя", max_length=100)
    last_name = models.CharField("Фамилия", max_length=100)
    birth_date = models.DateField("Дата рождения", validators=[validate_age_18])
    phone = models.CharField("Телефон", max_length=20, validators=[phone_validator])
    email = models.EmailField("Email")
    address = models.CharField("Адрес доставки", max_length=255)
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)
    updated_at = models.DateTimeField("Дата изменения", auto_now=True)

    class Meta:
        verbose_name = "Клиент"
        verbose_name_plural = "Клиенты"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name}"


class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="employee_profile",
        verbose_name="Пользователь",
    )
    birth_date = models.DateField("Дата рождения", validators=[validate_age_18])
    phone = models.CharField("Телефон", max_length=20, validators=[phone_validator])
    position = models.CharField("Должность", max_length=100, default="Сотрудник")
    clients = models.ManyToManyField(
        Client,
        blank=True,
        related_name="employees",
        verbose_name="Клиенты сотрудника",
    )

    class Meta:
        verbose_name = "Профиль сотрудника"
        verbose_name_plural = "Профили сотрудников"

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username} — {self.position}"


class Courier(models.Model):
    first_name = models.CharField("Имя", max_length=100)
    last_name = models.CharField("Фамилия", max_length=100)
    birth_date = models.DateField("Дата рождения", validators=[validate_age_18])
    phone = models.CharField("Телефон", max_length=20, validators=[phone_validator])
    is_active = models.BooleanField("Активен", default=True)

    class Meta:
        verbose_name = "Курьер"
        verbose_name_plural = "Курьеры"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.last_name} {self.first_name}"

    @property
    def full_name(self):
        return f"{self.last_name} {self.first_name}"


class Order(models.Model):
    STATUS_NEW = "new"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_DELIVERED = "delivered"
    STATUS_CANCELLED = "cancelled"

    STATUS_CHOICES = [
        (STATUS_NEW, "Новый"),
        (STATUS_IN_PROGRESS, "В доставке"),
        (STATUS_DELIVERED, "Доставлен"),
        (STATUS_CANCELLED, "Отменён"),
    ]

    client = models.ForeignKey(
        Client,
        on_delete=models.PROTECT,
        related_name="orders",
        verbose_name="Клиент",
    )
    courier = models.ForeignKey(
        Courier,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
        verbose_name="Курьер",
    )
    employee = models.ForeignKey(
        EmployeeProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="orders",
        verbose_name="Сотрудник",
    )
    sale_date = models.DateTimeField("Дата продажи", default=timezone.now)
    delivery_date = models.DateTimeField("Дата доставки")
    status = models.CharField(
        "Статус",
        max_length=20,
        choices=STATUS_CHOICES,
        default=STATUS_NEW,
    )
    comment = models.TextField("Комментарий", blank=True)
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)
    updated_at = models.DateTimeField("Дата изменения", auto_now=True)

    class Meta:
        verbose_name = "Заказ"
        verbose_name_plural = "Заказы"
        ordering = ["-sale_date"]

    def __str__(self):
        return f"Заказ №{self.pk} — {self.client}"

    def clean(self):
        if self.delivery_date and self.sale_date and self.delivery_date < self.sale_date:
            raise ValidationError("Дата доставки не может быть раньше даты продажи.")

    @property
    def total_price(self):
        total = sum(item.total_price for item in self.items.all())
        return total


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="Заказ",
    )
    pizza = models.ForeignKey(
        Pizza,
        on_delete=models.PROTECT,
        related_name="order_items",
        verbose_name="Пицца",
    )
    quantity = models.PositiveIntegerField(
        "Количество",
        validators=[MinValueValidator(1)],
    )
    price_at_sale = models.DecimalField(
        "Цена на момент продажи",
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )

    class Meta:
        verbose_name = "Позиция заказа"
        verbose_name_plural = "Позиции заказа"

    def __str__(self):
        return f"{self.pizza.name} × {self.quantity}"

    def save(self, *args, **kwargs):
        if not self.price_at_sale and self.pizza:
            self.price_at_sale = self.pizza.price
        super().save(*args, **kwargs)

    @property
    def total_price(self):
        return self.quantity * self.price_at_sale
class News(models.Model):
    title = models.CharField('Заголовок', max_length=180)
    summary = models.CharField('Краткое содержание', max_length=260, blank=True)
    image = models.CharField('Путь к изображению', max_length=255, blank=True)
    body = models.TextField('Текст новости')
    published_at = models.DateTimeField('Дата публикации', default=timezone.now)
    is_published = models.BooleanField('Опубликована', default=True)

    class Meta:
        ordering = ['-published_at']
        verbose_name = 'Новость'
        verbose_name_plural = 'Новости'

    def __str__(self):
        return self.title


class Review(models.Model):
    author = models.ForeignKey(User, verbose_name='Автор', on_delete=models.CASCADE)
    text = models.TextField('Текст отзыва')
    rating = models.PositiveSmallIntegerField('Оценка', choices=[(i, str(i)) for i in range(1, 6)])
    created_at = models.DateTimeField('Создан', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'

    def __str__(self):
        return f'{self.author}: {self.rating}/5'


class PromoCode(models.Model):
    code = models.CharField('Код', max_length=30, unique=True)
    description = models.CharField('Описание', max_length=255)
    discount_percent = models.PositiveSmallIntegerField('Скидка, %', validators=[MinValueValidator(1), MaxValueValidator(90)])
    active = models.BooleanField('Активен', default=True)
    expires_at = models.DateField('Действует до', null=True, blank=True)

    class Meta:
        verbose_name = 'Промокод'
        verbose_name_plural = 'Промокоды'

    def __str__(self):
        return self.code


class Vacancy(models.Model):
    title = models.CharField('Должность', max_length=150)
    description = models.TextField('Описание')
    is_active = models.BooleanField('Активна', default=True)

    class Meta:
        verbose_name = 'Вакансия'
        verbose_name_plural = 'Вакансии'

    def __str__(self):
        return self.title


class FAQEntry(models.Model):
    question = models.CharField("Вопрос / термин", max_length=220)
    answer = models.TextField("Развёрнутый ответ")
    created_at = models.DateTimeField("Дата добавления", auto_now_add=True)
    is_published = models.BooleanField("Опубликован", default=True)

    class Meta:
        ordering = ["-created_at", "question"]
        verbose_name = "Вопрос и термин"
        verbose_name_plural = "Словарь и FAQ"

    def __str__(self):
        return self.question


class StaffContact(models.Model):
    name = models.CharField("Имя сотрудника", max_length=120)
    position = models.CharField("Должность", max_length=120)
    description = models.TextField("Обязанности")
    phone = models.CharField("Телефон", max_length=40)
    email = models.EmailField("Электронная почта")
    photo = models.CharField("Путь к фотографии", max_length=255, blank=True)
    sort_order = models.PositiveSmallIntegerField("Порядок отображения", default=0)
    is_active = models.BooleanField("Показывать на сайте", default=True)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name = "Контакт сотрудника"
        verbose_name_plural = "Контакты сотрудников"

    def __str__(self):
        return f"{self.name} — {self.position}"


class Partner(models.Model):
    name = models.CharField("Компания-партнёр", max_length=120)
    website = models.URLField("Сайт партнёра")
    logo = models.CharField("Путь к логотипу", max_length=255)
    description = models.CharField("Описание", max_length=200, blank=True)
    is_active = models.BooleanField("Показывать на сайте", default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "Партнёр"
        verbose_name_plural = "Партнёры"

    def __str__(self):
        return self.name
