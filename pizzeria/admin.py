from django.contrib import admin

from .models import (
    Client,
    Courier,
    EmployeeProfile,
    FAQEntry,
    News,
    Partner,
    PromoCode,
    Review,
    StaffContact,
    Vacancy,
    Order,
    OrderItem,
    Pizza,
    PizzaCategory,
    PizzaSize,
    Sauce,
)


@admin.register(PizzaCategory)
class PizzaCategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "description")
    search_fields = ("name",)


@admin.register(PizzaSize)
class PizzaSizeAdmin(admin.ModelAdmin):
    list_display = ("name", "diameter_cm")
    search_fields = ("name",)
    ordering = ("diameter_cm",)


@admin.register(Sauce)
class SauceAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


@admin.register(Pizza)
class PizzaAdmin(admin.ModelAdmin):
    list_display = (
        "name",
        "category",
        "size",
        "price",
        "unit",
        "is_active",
        "created_at",
        "updated_at",
    )
    list_filter = ("category", "size", "sauces", "is_active")
    search_fields = ("name", "description", "sauces__name")
    filter_horizontal = ("sauces",)
    ordering = ("name",)


@admin.register(Client)
class ClientAdmin(admin.ModelAdmin):
    list_display = (
        "full_name",
        "phone",
        "email",
        "address",
        "created_at",
        "updated_at",
    )
    search_fields = ("first_name", "last_name", "phone", "email", "address")
    list_filter = ("created_at",)
    ordering = ("last_name", "first_name")


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "position", "phone", "birth_date")
    search_fields = ("user__username", "user__first_name", "user__last_name", "phone", "position")
    filter_horizontal = ("clients",)


@admin.register(Courier)
class CourierAdmin(admin.ModelAdmin):
    list_display = ("full_name", "phone", "birth_date", "is_active")
    list_filter = ("is_active",)
    search_fields = ("first_name", "last_name", "phone")
    ordering = ("last_name", "first_name")


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 1
    autocomplete_fields = ("pizza",)
    fields = ("pizza", "quantity", "price_at_sale", "total_price_display")
    readonly_fields = ("total_price_display",)

    def total_price_display(self, obj):
        if obj.pk:
            return obj.total_price
        return "-"

    total_price_display.short_description = "Стоимость позиции"


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = (
        "id",
        "client",
        "courier",
        "employee",
        "status",
        "sale_date",
        "delivery_date",
        "total_price_display",
    )
    list_filter = ("status", "sale_date", "delivery_date", "courier", "employee")
    search_fields = (
        "client__first_name",
        "client__last_name",
        "client__phone",
        "courier__first_name",
        "courier__last_name",
    )
    date_hierarchy = "sale_date"
    inlines = (OrderItemInline,)
    autocomplete_fields = ("client", "courier", "employee")

    def total_price_display(self, obj):
        return obj.total_price

    total_price_display.short_description = "Итоговая стоимость"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ("order", "pizza", "quantity", "price_at_sale", "total_price")
    list_filter = ("pizza",)
    search_fields = ("pizza__name", "order__client__first_name", "order__client__last_name")
    autocomplete_fields = ("order", "pizza")


@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ("title", "published_at", "is_published")
    list_filter = ("is_published",)
    search_fields = ("title", "summary", "body")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ("author", "rating", "created_at")
    list_filter = ("rating",)


@admin.register(PromoCode)
class PromoCodeAdmin(admin.ModelAdmin):
    list_display = ("code", "discount_percent", "active", "expires_at")
    list_filter = ("active",)


@admin.register(Vacancy)
class VacancyAdmin(admin.ModelAdmin):
    list_display = ("title", "is_active")


@admin.register(FAQEntry)
class FAQEntryAdmin(admin.ModelAdmin):
    list_display = ("question", "created_at", "is_published")
    list_filter = ("is_published",)
    search_fields = ("question", "answer")


@admin.register(StaffContact)
class StaffContactAdmin(admin.ModelAdmin):
    list_display = ("name", "position", "phone", "email", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name", "position", "email")


@admin.register(Partner)
class PartnerAdmin(admin.ModelAdmin):
    list_display = ("name", "website", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)
