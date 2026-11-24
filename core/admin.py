from django.contrib import admin

from .models import (
    Outlet,
    MenuItem,
    Order,
    OrderItem,
)


@admin.register(Outlet)
class OutletAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "is_active",
    )

    list_filter = (
        "is_active",
    )

    search_fields = (
        "name",
        "description",
    )


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):

    list_display = (
        "name",
        "outlet",
        "category",
        "price",
        "is_customizable",
        "is_available",
    )

    list_filter = (
        "outlet",
        "category",
        "is_customizable",
        "is_available",
    )

    search_fields = (
        "name",
        "description",
        "outlet__name",
    )


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):

    list_display = (
        "pickup_token",
        "user",
        "total",
        "status",
        "payment_method",
        "payment_status",
        "created_at",
    )

    list_filter = (
        "status",
        "payment_method",
        "payment_status",
        "created_at",
    )

    search_fields = (
        "pickup_token",
        "user__username",
    )


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):

    list_display = (
        "item_name",
        "order",
        "quantity",
        "price",
        "subtotal",
    )

    search_fields = (
        "item_name",
        "order__pickup_token",
    )