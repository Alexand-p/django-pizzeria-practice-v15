"""
Views for the pizzeria application.
"""

from django.shortcuts import render


def home(request):
    """
    Render the public home page.
    """
    return render(request, "pizzeria/home.html")