"""
URL configuration for the pizzeria application.
"""

from django.contrib.auth import views as auth_views
from django.urls import path

from . import views


urlpatterns = [
    path('about/', views.about, name='about'),
    path('news/', views.news_list, name='news_list'),
    path('news/<int:pk>/', views.news_detail, name='news_detail'),
    path('faq/', views.faq, name='faq'),
    path('contacts/', views.contacts, name='contacts'),
    path('privacy/', views.privacy, name='privacy'),
    path('vacancies/', views.vacancies, name='vacancies'),
    path('reviews/', views.reviews, name='reviews'),
    path('promos/', views.promo_codes, name='promo_codes'),
    path('promos/check/', views.check_promo, name='check_promo'),
    path('demo/', views.demo, name='demo'),
    path('cart/', views.cart, name='cart'),
    path('cart/add/<int:pk>/', views.cart_add, name='cart_add'),
    path('cart/update/<int:pk>/', views.cart_update, name='cart_update'),
    path('checkout/', views.checkout, name='checkout'),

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
