from django.db import models
from django.contrib.auth.models import User


class Outlet(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)

    image = models.ImageField(
        upload_to="outlets/",
        blank=True,
        null=True
    )

    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class MenuItem(models.Model):

    CATEGORY_CHOICES = [
        ("pizza", "Pizza"),
        ("burger", "Burger"),
        ("sandwich", "Sandwich"),
        ("south_indian", "South Indian"),
        ("maggi", "Maggi"),
        ("chinese", "Chinese"),
        ("indian", "Indian"),
        ("snacks", "Snacks"),
        ("beverages", "Beverages"),
        ("desserts", "Desserts"),
        ("other", "Other"),
    ]

    outlet = models.ForeignKey(
        Outlet,
        on_delete=models.CASCADE,
        related_name="menu_items"
    )

    name = models.CharField(max_length=150)

    description = models.TextField(blank=True)

    category = models.CharField(
        max_length=30,
        choices=CATEGORY_CHOICES,
        default="other"
    )

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    image = models.ImageField(
        upload_to="menu/",
        blank=True,
        null=True
    )

    is_available = models.BooleanField(default=True)

    # Controls whether this specific item can be customized
    is_customizable = models.BooleanField(default=False)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.outlet.name}"


class Order(models.Model):

    PAYMENT_METHOD_CHOICES = [
        ("unknown", "Not Recorded"),
        ("store", "Pay at Store"),
        ("online", "Pay Online"),
    ]

    PAYMENT_STATUS_CHOICES = [
        ("unknown", "Not Recorded"),
        ("pending", "Payment Pending"),
        ("paid", "Paid"),
    ]

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_METHOD_CHOICES,
        default="unknown"
    )

    payment_status = models.CharField(
        max_length=20,
        choices=PAYMENT_STATUS_CHOICES,
        default="unknown"
    )


    STATUS_CHOICES = [
        ("placed", "Order Placed"),
        ("preparing", "Preparing"),
        ("ready", "Ready for Pickup"),
        ("completed", "Completed"),
        ("cancelled", "Cancelled"),
    ]

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="orders"
    )

    pickup_token = models.CharField(
        max_length=20,
        unique=True
    )

    total = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="placed"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.pickup_token} - {self.user.username}"


class OrderItem(models.Model):

    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name="items"
    )

    menu_item = models.ForeignKey(
        MenuItem,
        on_delete=models.SET_NULL,
        null=True
    )

    item_name = models.CharField(max_length=150)

    price = models.DecimalField(
        max_digits=8,
        decimal_places=2
    )

    quantity = models.PositiveIntegerField()

    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2
    )

    # Stores customization information for customized items
    customization = models.JSONField(
        default=dict,
        blank=True
    )

    def __str__(self):
        return f"{self.item_name} x {self.quantity}"