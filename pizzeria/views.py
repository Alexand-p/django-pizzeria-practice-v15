"""
Views for the pizzeria application.
"""

from django.db.models import Q
from django.shortcuts import get_object_or_404, render

from .models import Pizza, PizzaCategory, Sauce


def home(request):
    """
    Render the public home page.
    """
    return render(request, "pizzeria/home.html")


def pizza_list(request):
    """
    Public pizza catalog with filtering, searching and sorting.
    """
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
    """
    Public pizza detail page.
    """
    pizza = get_object_or_404(
        Pizza.objects.select_related("category", "size").prefetch_related("sauces"),
        pk=pk,
        is_active=True,
    )

    return render(request, "pizzeria/pizza_detail.html", {"pizza": pizza})