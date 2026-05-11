"""
URL configuration for the pizzeria application.
"""

from django.urls import path

from . import views


urlpatterns = [
    path("", views.home, name="home"),
]