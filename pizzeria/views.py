"""
Views for the pizzeria application.
"""

import calendar
import statistics
from datetime import timedelta
from decimal import Decimal
from collections import defaultdict
from zoneinfo import ZoneInfo

from django.contrib import messages
from django.db import transaction
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import CheckoutForm, ClientForm, CourierForm, EmployeeRegistrationForm, PizzaForm, ReviewForm
from .models import Client, Courier, EmployeeProfile, FAQEntry, News, Order, OrderItem, Partner, Pizza, PizzaCategory, PromoCode, Review, Sauce, StaffContact, Vacancy
from .services import get_belarus_holidays, get_currency_rates


def home(request):
    currency_data = get_currency_rates()
    holidays_data = get_belarus_holidays()

    context = {
        "currency_data": currency_data,
        "holidays_data": holidays_data,
        "latest_news": News.objects.filter(is_published=True).first(),
        "partners": Partner.objects.filter(is_active=True),
        "featured_pizzas": Pizza.objects.filter(is_active=True).select_related("category", "size")[:6],
    }

    return render(request, "pizzeria/home.html", context)


def pizza_list(request):
    pizzas = (
        Pizza.objects
        .filter(is_active=True)
        .select_related("category", "size")
        .prefetch_related("sauces")
    )

    categories = PizzaCategory.objects.all()
    sauces = Sauce.objects.all()

    query = request.GET.get("q", "").strip()
    category_id = request.GET.get("category", "").strip()
    sauce_id = request.GET.get("sauce", "").strip()
    min_price = request.GET.get("min_price", "").strip()
    max_price = request.GET.get("max_price", "").strip()
    sort = request.GET.get("sort", "name").strip()

    if query:
        pizzas = pizzas.filter(
            Q(name__icontains=query)
            | Q(description__icontains=query)
            | Q(sauces__name__icontains=query)
        ).distinct()

    if category_id:
        pizzas = pizzas.filter(category_id=category_id)

    if sauce_id:
        pizzas = pizzas.filter(sauces__id=sauce_id)

    if min_price:
        try:
            pizzas = pizzas.filter(price__gte=min_price)
        except ValueError:
            pass

    if max_price:
        try:
            pizzas = pizzas.filter(price__lte=max_price)
        except ValueError:
            pass

    allowed_sorting = {
        "name": "name",
        "-name": "-name",
        "price": "price",
        "-price": "-price",
    }

    pizzas = pizzas.order_by(allowed_sorting.get(sort, "name"))

    context = {
        "pizzas": pizzas,
        "categories": categories,
        "sauces": sauces,
        "query": query,
        "selected_category": category_id,
        "selected_sauce": sauce_id,
        "min_price": min_price,
        "max_price": max_price,
        "sort": sort,
    }

    return render(request, "pizzeria/pizza_list.html", context)


def pizza_detail(request, pk):
    pizza = get_object_or_404(
        Pizza.objects.select_related("category", "size").prefetch_related("sauces"),
        pk=pk,
        is_active=True,
    )

    return render(request, "pizzeria/pizza_detail.html", {"pizza": pizza})


def register(request):
    if request.method == "POST":
        form = EmployeeRegistrationForm(request.POST)

        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация выполнена успешно.")
            return redirect("employee_dashboard")
    else:
        form = EmployeeRegistrationForm()

    return render(request, "pizzeria/register.html", {"form": form})


@login_required
def employee_dashboard(request):
    profile = get_object_or_404(EmployeeProfile, user=request.user)

    orders = (
        Order.objects
        .filter(employee=profile)
        .select_related("client", "courier")
        .prefetch_related("items")
    )

    clients = profile.clients.all()

    context = {
        "profile": profile,
        "orders": orders[:5],
        "clients": clients,
        "total_orders": orders.count(),
        "total_sum": sum(order.total_price for order in orders),
    }

    return render(request, "pizzeria/employee_dashboard.html", context)


@login_required
def employee_orders(request):
    profile = get_object_or_404(EmployeeProfile, user=request.user)

    orders = (
        Order.objects
        .filter(employee=profile)
        .select_related("client", "courier")
        .prefetch_related("items__pizza")
        .order_by("-sale_date")
    )

    return render(request, "pizzeria/employee_orders.html", {"orders": orders})


def is_superuser(user):
    return user.is_authenticated and user.is_superuser


@login_required
@user_passes_test(is_superuser)
def statistics_dashboard(request):
    orders = (
        Order.objects
        .select_related("client", "courier")
        .prefetch_related("items__pizza")
        .all()
    )

    pizzas_count = Pizza.objects.count()
    clients_count = Client.objects.count()
    couriers_count = Courier.objects.count()
    orders_count = orders.count()

    order_totals = [order.total_price for order in orders]
    total_sales = sum(order_totals)

    if order_totals:
        average_order = round(total_sales / len(order_totals), 2)
        median_order = statistics.median(order_totals)

        try:
            mode_order = statistics.mode(order_totals)
        except statistics.StatisticsError:
            mode_order = "Нет единственной моды"
    else:
        average_order = 0
        median_order = 0
        mode_order = 0

    client_stats = []
    for client in Client.objects.all():
        client_orders = orders.filter(client=client)
        client_total = sum(order.total_price for order in client_orders)

        client_stats.append(
            {
                "client": client,
                "orders_count": client_orders.count(),
                "total_sum": client_total,
            }
        )

    courier_stats = []
    for courier in Courier.objects.all():
        courier_orders = orders.filter(courier=courier)
        courier_total = sum(order.total_price for order in courier_orders)

        courier_stats.append(
            {
                "courier": courier,
                "orders_count": courier_orders.count(),
                "total_sum": courier_total,
            }
        )

    revenue_by_date = defaultdict(float)

    for order in orders:
        date_label = order.sale_date.strftime("%d/%m/%Y")
        revenue_by_date[date_label] += float(order.total_price)

    context = {
        "pizzas_count": pizzas_count,
        "clients_count": clients_count,
        "couriers_count": couriers_count,
        "orders_count": orders_count,
        "total_sales": total_sales,
        "average_order": average_order,
        "median_order": median_order,
        "mode_order": mode_order,
        "client_stats": client_stats,
        "courier_stats": courier_stats,
        "chart_labels": list(revenue_by_date.keys()),
        "chart_values": list(revenue_by_date.values()),
    }

    return render(request, "pizzeria/statistics.html", context)


@login_required
def api_statistics(request):
    orders = (
        Order.objects
        .select_related("client", "courier")
        .prefetch_related("items__pizza")
        .all()
    )

    order_totals = [order.total_price for order in orders]
    total_sales = sum(order_totals)

    if order_totals:
        average_order = round(total_sales / len(order_totals), 2)
        median_order = statistics.median(order_totals)

        try:
            mode_order = statistics.mode(order_totals)
        except statistics.StatisticsError:
            mode_order = None
    else:
        average_order = 0
        median_order = 0
        mode_order = 0

    data = {
        "pizzas_count": Pizza.objects.count(),
        "clients_count": Client.objects.count(),
        "couriers_count": Courier.objects.count(),
        "orders_count": orders.count(),
        "total_sales": float(total_sales),
        "average_order": float(average_order),
        "median_order": float(median_order),
        "mode_order": float(mode_order) if mode_order is not None else None,
    }

    return JsonResponse(data, json_dumps_params={"ensure_ascii": False})


def time_info(request):
    local_tz = ZoneInfo("Europe/Minsk")

    now_utc = timezone.now()
    now_local = now_utc.astimezone(local_tz)

    pizzas = Pizza.objects.order_by("-updated_at")[:10]

    calendar.setfirstweekday(calendar.MONDAY)
    text_calendar = calendar.month(now_local.year, now_local.month)

    context = {
        "timezone_name": "Europe/Minsk",
        "now_utc": now_utc,
        "now_local": now_local,
        "pizzas": pizzas,
        "text_calendar": text_calendar,
    }

    return render(request, "pizzeria/time_info.html", context)


@login_required
@user_passes_test(is_superuser)
def pizza_manage_list(request):
    pizzas = (
        Pizza.objects
        .select_related("category", "size")
        .prefetch_related("sauces")
        .order_by("name")
    )

    return render(request, "pizzeria/pizza_manage_list.html", {"pizzas": pizzas})


@login_required
@user_passes_test(is_superuser)
def pizza_create(request):
    if request.method == "POST":
        form = PizzaForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Пицца успешно добавлена.")
            return redirect("pizza_manage_list")
    else:
        form = PizzaForm()

    return render(
        request,
        "pizzeria/pizza_form.html",
        {
            "form": form,
            "title": "Добавить пиццу",
            "button_text": "Создать",
        },
    )


@login_required
@user_passes_test(is_superuser)
def pizza_update(request, pk):
    pizza = get_object_or_404(Pizza, pk=pk)

    if request.method == "POST":
        form = PizzaForm(request.POST, instance=pizza)

        if form.is_valid():
            form.save()
            messages.success(request, "Пицца успешно обновлена.")
            return redirect("pizza_manage_list")
    else:
        form = PizzaForm(instance=pizza)

    return render(
        request,
        "pizzeria/pizza_form.html",
        {
            "form": form,
            "title": "Редактировать пиццу",
            "button_text": "Сохранить",
        },
    )


@login_required
@user_passes_test(is_superuser)
def pizza_delete(request, pk):
    pizza = get_object_or_404(Pizza, pk=pk)

    if request.method == "POST":
        pizza.delete()
        messages.success(request, "Пицца успешно удалена.")
        return redirect("pizza_manage_list")

    return render(request, "pizzeria/pizza_confirm_delete.html", {"pizza": pizza})


@login_required
@user_passes_test(is_superuser)
def client_manage_list(request):
    clients = Client.objects.order_by("last_name", "first_name")

    return render(request, "pizzeria/client_manage_list.html", {"clients": clients})


@login_required
@user_passes_test(is_superuser)
def client_create(request):
    if request.method == "POST":
        form = ClientForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Клиент успешно добавлен.")
            return redirect("client_manage_list")
    else:
        form = ClientForm()

    return render(
        request,
        "pizzeria/common_form.html",
        {
            "form": form,
            "title": "Добавить клиента",
            "button_text": "Создать",
            "cancel_url": "client_manage_list",
        },
    )


@login_required
@user_passes_test(is_superuser)
def client_update(request, pk):
    client = get_object_or_404(Client, pk=pk)

    if request.method == "POST":
        form = ClientForm(request.POST, instance=client)

        if form.is_valid():
            form.save()
            messages.success(request, "Клиент успешно обновлён.")
            return redirect("client_manage_list")
    else:
        form = ClientForm(instance=client)

    return render(
        request,
        "pizzeria/common_form.html",
        {
            "form": form,
            "title": "Редактировать клиента",
            "button_text": "Сохранить",
            "cancel_url": "client_manage_list",
        },
    )


@login_required
@user_passes_test(is_superuser)
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)

    if request.method == "POST":
        client.delete()
        messages.success(request, "Клиент успешно удалён.")
        return redirect("client_manage_list")

    return render(
        request,
        "pizzeria/common_confirm_delete.html",
        {
            "object_name": client.full_name,
            "title": "Удаление клиента",
            "cancel_url": "client_manage_list",
        },
    )


@login_required
@user_passes_test(is_superuser)
def courier_manage_list(request):
    couriers = Courier.objects.order_by("last_name", "first_name")

    return render(request, "pizzeria/courier_manage_list.html", {"couriers": couriers})


@login_required
@user_passes_test(is_superuser)
def courier_create(request):
    if request.method == "POST":
        form = CourierForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, "Курьер успешно добавлен.")
            return redirect("courier_manage_list")
    else:
        form = CourierForm()

    return render(
        request,
        "pizzeria/common_form.html",
        {
            "form": form,
            "title": "Добавить курьера",
            "button_text": "Создать",
            "cancel_url": "courier_manage_list",
        },
    )


@login_required
@user_passes_test(is_superuser)
def courier_update(request, pk):
    courier = get_object_or_404(Courier, pk=pk)

    if request.method == "POST":
        form = CourierForm(request.POST, instance=courier)

        if form.is_valid():
            form.save()
            messages.success(request, "Курьер успешно обновлён.")
            return redirect("courier_manage_list")
    else:
        form = CourierForm(instance=courier)

    return render(
        request,
        "pizzeria/common_form.html",
        {
            "form": form,
            "title": "Редактировать курьера",
            "button_text": "Сохранить",
            "cancel_url": "courier_manage_list",
        },
    )


@login_required
@user_passes_test(is_superuser)
def courier_delete(request, pk):
    courier = get_object_or_404(Courier, pk=pk)

    if request.method == "POST":
        courier.delete()
        messages.success(request, "Курьер успешно удалён.")
        return redirect("courier_manage_list")

    return render(
        request,
        "pizzeria/common_confirm_delete.html",
        {
            "object_name": courier.full_name,
            "title": "Удаление курьера",
            "cancel_url": "courier_manage_list",
        },
    )
from django.db.models import Avg


def about(request):
    return render(request, "pizzeria/about.html")


def news_list(request):
    articles = News.objects.filter(is_published=True).order_by("-published_at")
    return render(request, "pizzeria/news_list.html", {"news": articles})


def news_detail(request, pk):
    article = get_object_or_404(News, pk=pk, is_published=True)
    return render(request, "pizzeria/news_detail.html", {"article": article})


def faq(request):
    entries = FAQEntry.objects.filter(is_published=True)
    return render(request, "pizzeria/faq.html", {"entries": entries})


def contacts(request):
    staff = StaffContact.objects.filter(is_active=True)
    return render(request, "pizzeria/contacts.html", {"staff": staff})


def privacy(request):
    return render(request, "pizzeria/privacy.html")


def vacancies(request):
    return render(request, "pizzeria/vacancies.html", {"vacancies": Vacancy.objects.filter(is_active=True)})


def reviews(request):
    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect("login")
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.author = request.user
            review.save()
            messages.success(request, "Отзыв опубликован.")
            return redirect("reviews")
    else:
        form = ReviewForm()
    return render(request, "pizzeria/reviews.html", {
        "reviews": Review.objects.select_related("author"),
        "avg_rating": Review.objects.aggregate(avg=Avg("rating"))["avg"],
        "form": form,
    })


def promo_codes(request):
    today = timezone.localdate()
    active = PromoCode.objects.filter(active=True).filter(Q(expires_at__isnull=True) | Q(expires_at__gte=today))
    archived = PromoCode.objects.filter(Q(active=False) | Q(expires_at__lt=today)).order_by("code")
    return render(request, "pizzeria/promo_codes.html", {"promos": active, "archived_promos": archived})


def check_promo(request):
    if request.method != "POST":
        return JsonResponse({"error": "Метод не поддерживается"}, status=405)
    code = request.POST.get("code", "").strip()
    today = timezone.localdate()
    promo = PromoCode.objects.filter(code__iexact=code, active=True).filter(Q(expires_at__isnull=True) | Q(expires_at__gte=today)).first()
    if promo is None:
        return JsonResponse({"valid": False, "message": "Промокод не найден или истёк."})
    request.session["cart_promo"] = promo.code
    return JsonResponse({"valid": True, "discount": promo.discount_percent, "message": promo.description})


def demo(request):
    return render(request, "pizzeria/demo.html")


def cart_add(request, pk):
    if request.method != "POST":
        return redirect("pizza_detail", pk=pk)
    pizza = get_object_or_404(Pizza, pk=pk, is_active=True)
    try:
        quantity = max(1, min(20, int(request.POST.get("quantity", 1))))
    except (TypeError, ValueError):
        quantity = 1
    cart = request.session.get("cart", {})
    cart[str(pizza.pk)] = min(99, int(cart.get(str(pizza.pk), 0)) + quantity)
    request.session["cart"] = cart
    messages.success(request, f"«{pizza.name}» добавлена в корзину.")
    return redirect("cart")


def cart(request):
    cart_data = request.session.get("cart", {})
    pizzas = Pizza.objects.filter(pk__in=[int(key) for key in cart_data.keys()]).filter(is_active=True)
    rows = []
    subtotal = Decimal("0.00")
    for pizza in pizzas:
        quantity = max(1, int(cart_data.get(str(pizza.pk), 1)))
        line_total = pizza.price * quantity
        subtotal += line_total
        rows.append({"pizza": pizza, "quantity": quantity, "line_total": line_total})
    promo = None
    promo_code = request.session.get("cart_promo")
    if promo_code:
        today = timezone.localdate()
        promo = PromoCode.objects.filter(code=promo_code, active=True).filter(Q(expires_at__isnull=True) | Q(expires_at__gte=today)).first()
    discount_percent = promo.discount_percent if promo else 0
    discount = (subtotal * Decimal(discount_percent) / Decimal("100")).quantize(Decimal("0.01"))
    total = subtotal - discount
    return render(request, "pizzeria/cart.html", {"rows": rows, "subtotal": subtotal, "promo": promo, "discount": discount, "total": total})


def cart_update(request, pk):
    if request.method != "POST":
        return redirect("cart")
    cart_data = request.session.get("cart", {})
    key = str(pk)
    action = request.POST.get("action")
    if key in cart_data:
        if action == "remove":
            cart_data.pop(key, None)
        elif action == "increase":
            cart_data[key] = min(99, int(cart_data[key]) + 1)
        elif action == "decrease":
            cart_data[key] = int(cart_data[key]) - 1
            if cart_data[key] < 1:
                cart_data.pop(key, None)
    request.session["cart"] = cart_data
    return redirect("cart")


def checkout(request):
    cart_data = request.session.get("cart", {})
    if not cart_data:
        messages.info(request, "Корзина пуста.")
        return redirect("pizza_list")
    pizzas = list(Pizza.objects.filter(pk__in=[int(key) for key in cart_data.keys()], is_active=True))
    if not pizzas:
        request.session["cart"] = {}
        return redirect("cart")
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                client = form.save()
                now = timezone.now()
                order = Order.objects.create(client=client, sale_date=now, delivery_date=now + timedelta(hours=1), status=Order.STATUS_NEW, comment=f"Демо-оплата: {form.cleaned_data['payment_method']}. Реальная оплата не выполнялась.")
                promo_code = request.session.get("cart_promo")
                promo = None
                if promo_code:
                    today = timezone.localdate()
                    promo = PromoCode.objects.filter(code=promo_code, active=True).filter(Q(expires_at__isnull=True) | Q(expires_at__gte=today)).first()
                discount_rate = (Decimal(promo.discount_percent) / Decimal("100")) if promo else Decimal("0")
                for pizza in pizzas:
                    quantity = max(1, int(cart_data.get(str(pizza.pk), 1)))
                    sale_price = (pizza.price * (Decimal("1") - discount_rate)).quantize(Decimal("0.01"))
                    OrderItem.objects.create(order=order, pizza=pizza, quantity=quantity, price_at_sale=sale_price)
            request.session["cart"] = {}
            request.session.pop("cart_promo", None)
            messages.success(request, f"Демонстрационный заказ №{order.pk} создан. Реальная оплата не выполнялась.")
            return render(request, "pizzeria/checkout_success.html", {"order": order})
    else:
        form = CheckoutForm()
    return render(request, "pizzeria/checkout.html", {"form": form})
