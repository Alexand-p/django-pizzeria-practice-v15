"""
URL configuration for the pizzeria application.
"""

from django.contrib.auth import views as auth_views
from django.urls import path

from . import views


urlpatterns = [
    path("", views.home, name="home"),

    path("pizzas/", views.pizza_list, name="pizza_list"),
    path("pizzas/<int:pk>/", views.pizza_detail, name="pizza_detail"),

    path(
        "login/",
        auth_views.LoginView.as_view(template_name="pizzeria/login.html"),
        name="login",
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout",
    ),
    path("register/", views.register, name="register"),

    path("employee/", views.employee_dashboard, name="employee_dashboard"),
    path("employee/orders/", views.employee_orders, name="employee_orders"),

    path("statistics/", views.statistics_dashboard, name="statistics_dashboard"),
    path("api/stats/", views.api_statistics, name="api_statistics"),
    path("time-info/", views.time_info, name="time_info"),

    path("manage/pizzas/", views.pizza_manage_list, name="pizza_manage_list"),
    path("manage/pizzas/create/", views.pizza_create, name="pizza_create"),
    path("manage/pizzas/<int:pk>/edit/", views.pizza_update, name="pizza_update"),
    path("manage/pizzas/<int:pk>/delete/", views.pizza_delete, name="pizza_delete"),

    path("manage/clients/", views.client_manage_list, name="client_manage_list"),
    path("manage/clients/create/", views.client_create, name="client_create"),
    path("manage/clients/<int:pk>/edit/", views.client_update, name="client_update"),
    path("manage/clients/<int:pk>/delete/", views.client_delete, name="client_delete"),

    path("manage/couriers/", views.courier_manage_list, name="courier_manage_list"),
    path("manage/couriers/create/", views.courier_create, name="courier_create"),
    path("manage/couriers/<int:pk>/edit/", views.courier_update, name="courier_update"),
    path("manage/couriers/<int:pk>/delete/", views.courier_delete, name="courier_delete"),
]