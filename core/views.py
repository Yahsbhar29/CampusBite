import uuid
from decimal import Decimal

from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .models import MenuItem, Outlet, Order, OrderItem


# =========================================================
# HOME
# =========================================================

def home(request):

    outlets = Outlet.objects.filter(
        is_active=True
    )

    cart_data = request.session.get(
        "cart",
        {}
    )

    cart_count = 0

    for value in cart_data.values():

        if isinstance(value, dict):
            cart_count += int(
                value.get("quantity", 1)
            )

        else:
            try:
                cart_count += int(value)
            except (ValueError, TypeError):
                pass

    return render(
        request,
        "core/home.html",
        {
            "outlets": outlets,
            "cart_count": cart_count,
            "ga4_local_test_enabled": (
                __import__("django.conf", fromlist=["settings"]).settings.DEBUG
                and request.get_host() == "127.0.0.1:8002"
                and __import__("os").environ.get("GA4_LOCAL_TEST") == "1"
                and not request.user.is_authenticated
                and not request.GET
            ),
        }
    )


# =========================================================
# CUSTOMIZATION CHECK
# =========================================================

def pizza_is_customizable(item):

    return (
        item.category == "pizza"
        and item.is_customizable
    )


# =========================================================
# SEARCH
# =========================================================

def search(request):

    query = request.GET.get(
        "q",
        ""
    ).strip()

    items = MenuItem.objects.filter(
        is_available=True,
        outlet__is_active=True
    ).select_related(
        "outlet"
    )

    if query:

        items = items.filter(
            Q(name__icontains=query)
            |
            Q(description__icontains=query)
            |
            Q(category__icontains=query)
            |
            Q(outlet__name__icontains=query)
        )

    items = list(items)

    for item in items:

        item.can_customize = pizza_is_customizable(item)

    return render(
        request,
        "core/search.html",
        {
            "query": query,
            "items": items,
        }
    )


# =========================================================
# CATEGORY
# =========================================================

def category(request, category):

    items = list(
        MenuItem.objects.filter(
            category=category,
            is_available=True,
            outlet__is_active=True
        ).select_related(
            "outlet"
        )
    )

    for item in items:

        item.can_customize = pizza_is_customizable(item)

    category_name = dict(
        MenuItem.CATEGORY_CHOICES
    ).get(
        category,
        category.replace(
            "_",
            " "
        ).title()
    )

    return render(
        request,
        "core/category.html",
        {
            "items": items,
            "category_name": category_name,
        }
    )


# =========================================================
# OUTLET DETAIL
# =========================================================

def outlet_detail(request, outlet_id):

    outlet = get_object_or_404(
        Outlet,
        id=outlet_id,
        is_active=True
    )

    items = list(
        MenuItem.objects.filter(
            outlet=outlet,
            is_available=True
        ).select_related(
            "outlet"
        )
    )

    for item in items:

        item.can_customize = pizza_is_customizable(item)

    return render(
        request,
        "core/outlet_detail.html",
        {
            "outlet": outlet,
            "items": items,
        }
    )


# =========================================================
# LOGIN
# =========================================================

def login_view(request):

    if request.user.is_authenticated:

        return redirect("home")

    if request.method == "POST":

        form = AuthenticationForm(
            request,
            data=request.POST
        )

        if form.is_valid():

            login(
                request,
                form.get_user()
            )

            return redirect("home")

    else:

        form = AuthenticationForm()

    return render(
        request,
        "core/login.html",
        {
            "form": form,
        }
    )


# =========================================================
# LOGOUT
# =========================================================

def logout_view(request):

    logout(request)

    return redirect("home")


# =========================================================
# PIZZA CUSTOMIZATION
# =========================================================

def pizza_customize(request, item_id):

    item = get_object_or_404(
        MenuItem,
        id=item_id,
        is_available=True,
        category="pizza"
    )

    if not pizza_is_customizable(item):

        return redirect(
            "add_to_cart",
            item_id=item.id
        )

    size_prices = {

        "regular": Decimal("0"),

        "medium": Decimal("80"),

        "large": Decimal("160"),
    }

    crust_prices = {

        "hand_tossed": Decimal("0"),

        "fresh_pan": Decimal("40"),

        "wheat_thin": Decimal("30"),

        "cheese_burst": Decimal("90"),
    }

    topping_prices = {

        "onion": Decimal("20"),

        "capsicum": Decimal("20"),

        "corn": Decimal("25"),

        "mushroom": Decimal("30"),

        "black_olives": Decimal("30"),

        "jalapeno": Decimal("25"),

        "paneer": Decimal("40"),

        "extra_cheese": Decimal("50"),
    }

    if request.method == "POST":

        size = request.POST.get(
            "size",
            "regular"
        )

        crust = request.POST.get(
            "crust",
            "hand_tossed"
        )

        toppings = request.POST.getlist(
            "toppings"
        )

        # Validate size

        if size not in size_prices:

            size = "regular"

        # Validate crust

        if crust not in crust_prices:

            crust = "hand_tossed"

        # Validate toppings

        toppings = [
            topping
            for topping in toppings
            if topping in topping_prices
        ]

        # Quantity

        try:

            quantity = int(
                request.POST.get(
                    "quantity",
                    1
                )
            )

        except (
            ValueError,
            TypeError
        ):

            quantity = 1

        if quantity < 1:

            quantity = 1

        # Calculate price

        unit_price = Decimal(
            item.price
        )

        unit_price += size_prices[size]

        unit_price += crust_prices[crust]

        for topping in toppings:

            unit_price += topping_prices[topping]

        total_price = (
            unit_price * quantity
        )

        # Create unique cart key

        topping_key = "_".join(
            sorted(toppings)
        )

        cart_key = (
            f"pizza_"
            f"{item.id}_"
            f"{size}_"
            f"{crust}_"
            f"{topping_key}"
        )

        cart_data = request.session.get(
            "cart",
            {}
        )

        # Existing customized pizza

        if cart_key in cart_data:

            cart_data[cart_key]["quantity"] += quantity

            cart_data[cart_key]["total_price"] = float(
                Decimal(
                    str(
                        cart_data[cart_key]["unit_price"]
                    )
                )
                *
                cart_data[cart_key]["quantity"]
            )

        # New customized pizza

        else:

            cart_data[cart_key] = {

                "item_id": item.id,

                "quantity": quantity,

                "size": size,

                "crust": crust,

                "toppings": toppings,

                "unit_price": float(
                    unit_price
                ),

                "total_price": float(
                    total_price
                ),
            }

        request.session["cart"] = cart_data

        request.session.modified = True

        return redirect("cart")

    return render(
        request,
        "core/pizza_customize.html",
        {
            "item": item,
            "size_prices": size_prices,
            "crust_prices": crust_prices,
            "topping_prices": topping_prices,
        }
    )


# =========================================================
# CART
# =========================================================

def cart(request):

    cart_data = request.session.get(
        "cart",
        {}
    )

    cart_items = []

    total = Decimal("0")

    for cart_key, cart_value in cart_data.items():

        # =================================================
        # CUSTOMIZED ITEM
        # =================================================

        if isinstance(
            cart_value,
            dict
        ):

            item_id = cart_value.get(
                "item_id"
            )

            item = MenuItem.objects.filter(
                id=item_id,
                is_available=True
            ).select_related(
                "outlet"
            ).first()

            if not item:

                continue

            try:

                quantity = int(
                    cart_value.get(
                        "quantity",
                        1
                    )
                )

            except (
                ValueError,
                TypeError
            ):

                quantity = 1

            unit_price = Decimal(
                str(
                    cart_value.get(
                        "unit_price",
                        item.price
                    )
                )
            )

            subtotal = (
                unit_price * quantity
            )

            cart_items.append(
                {
                    "cart_key": cart_key,

                    "item": item,

                    "quantity": quantity,

                    "unit_price": unit_price,

                    "subtotal": subtotal,

                    "customized": True,

                    "size": cart_value.get(
                        "size"
                    ),

                    "crust": cart_value.get(
                        "crust"
                    ),

                    "toppings": cart_value.get(
                        "toppings",
                        []
                    ),
                }
            )

            total += subtotal

        # =================================================
        # NORMAL ITEM
        # =================================================

        else:

            try:

                item_id = int(
                    cart_key
                )

                quantity = int(
                    cart_value
                )

            except (
                ValueError,
                TypeError
            ):

                continue

            item = MenuItem.objects.filter(
                id=item_id,
                is_available=True
            ).select_related(
                "outlet"
            ).first()

            if not item:

                continue

            subtotal = (
                item.price * quantity
            )

            cart_items.append(
                {
                    "cart_key": cart_key,

                    "item": item,

                    "quantity": quantity,

                    "unit_price": item.price,

                    "subtotal": subtotal,

                    "customized": False,

                    "size": None,

                    "crust": None,

                    "toppings": [],
                }
            )

            total += subtotal

    cart_count = sum(
        item["quantity"]
        for item in cart_items
    )

    return render(
        request,
        "core/cart.html",
        {
            "cart_items": cart_items,

            "total": total,

            "cart_count": cart_count,
        }
    )


# =========================================================
# ADD TO CART
# =========================================================

def add_to_cart(request, item_id):

    item = get_object_or_404(
        MenuItem,
        id=item_id,
        is_available=True
    )

    # Customizable pizza

    if pizza_is_customizable(item):

        return redirect(
            "pizza_customize",
            item_id=item.id
        )

    cart_data = request.session.get(
        "cart",
        {}
    )

    item_key = str(
        item.id
    )

    if item_key in cart_data:

        if isinstance(
            cart_data[item_key],
            dict
        ):

            cart_data[item_key]["quantity"] += 1

        else:

            cart_data[item_key] += 1

    else:

        cart_data[item_key] = 1

    request.session["cart"] = cart_data

    request.session.modified = True

    return redirect("cart")


# =========================================================
# UPDATE CART
# =========================================================

def update_cart(request, cart_key):

    if request.method != "POST":

        return redirect("cart")

    cart_data = request.session.get(
        "cart",
        {}
    )

    # cart_key is always a string
    cart_key = str(
        cart_key
    )

    if cart_key not in cart_data:

        return redirect("cart")

    try:

        quantity = int(
            request.POST.get(
                "quantity",
                1
            )
        )

    except (
        ValueError,
        TypeError
    ):

        quantity = 1

    # =====================================================
    # REMOVE WHEN QUANTITY = 0
    # =====================================================

    if quantity <= 0:

        del cart_data[cart_key]

    # =====================================================
    # UPDATE QUANTITY
    # =====================================================

    else:

        if isinstance(
            cart_data[cart_key],
            dict
        ):

            cart_data[cart_key]["quantity"] = quantity

            unit_price = Decimal(
                str(
                    cart_data[cart_key]["unit_price"]
                )
            )

            cart_data[cart_key]["total_price"] = float(
                unit_price * quantity
            )

        else:

            cart_data[cart_key] = quantity

    request.session["cart"] = cart_data

    request.session.modified = True

    return redirect("cart")


# =========================================================
# REMOVE FROM CART
# =========================================================

def remove_from_cart(request, cart_key):

    cart_data = request.session.get(
        "cart",
        {}
    )

    cart_key = str(
        cart_key
    )

    if cart_key in cart_data:

        del cart_data[cart_key]

    request.session["cart"] = cart_data

    request.session.modified = True

    return redirect("cart")


# =========================================================
# CHECKOUT
# =========================================================

def checkout(request):

    if not request.user.is_authenticated:

        return redirect("login")

    cart_data = request.session.get(
        "cart",
        {}
    )

    if not cart_data:

        return redirect("cart")

    checkout_items = []

    total = Decimal("0")

    # =====================================================
    # BUILD CHECKOUT
    # =====================================================

    for cart_key, cart_value in cart_data.items():

        # =================================================
        # CUSTOMIZED
        # =================================================

        if isinstance(
            cart_value,
            dict
        ):

            item_id = cart_value.get(
                "item_id"
            )

            item = MenuItem.objects.filter(
                id=item_id,
                is_available=True
            ).select_related(
                "outlet"
            ).first()

            if not item:

                continue

            quantity = int(
                cart_value.get(
                    "quantity",
                    1
                )
            )

            unit_price = Decimal(
                str(
                    cart_value.get(
                        "unit_price",
                        item.price
                    )
                )
            )

            subtotal = (
                unit_price * quantity
            )

            checkout_items.append(
                {
                    "cart_key": cart_key,

                    "item": item,

                    "quantity": quantity,

                    "unit_price": unit_price,

                    "subtotal": subtotal,

                    "customized": True,

                    "size": cart_value.get(
                        "size"
                    ),

                    "crust": cart_value.get(
                        "crust"
                    ),

                    "toppings": cart_value.get(
                        "toppings",
                        []
                    ),
                }
            )

            total += subtotal

        # =================================================
        # NORMAL
        # =================================================

        else:

            try:

                item_id = int(
                    cart_key
                )

                quantity = int(
                    cart_value
                )

            except (
                ValueError,
                TypeError
            ):

                continue

            item = MenuItem.objects.filter(
                id=item_id,
                is_available=True
            ).select_related(
                "outlet"
            ).first()

            if not item:

                continue

            subtotal = (
                item.price * quantity
            )

            checkout_items.append(
                {
                    "cart_key": cart_key,

                    "item": item,

                    "quantity": quantity,

                    "unit_price": item.price,

                    "subtotal": subtotal,

                    "customized": False,

                    "size": None,

                    "crust": None,

                    "toppings": [],
                }
            )

            total += subtotal

    if not checkout_items:

        return redirect("cart")

    # =====================================================
    # PLACE ORDER
    # =====================================================

    if request.method == "POST":

        payment_method = request.POST.get("payment_method")

        if payment_method != "store":
            return redirect("checkout")


        token = (
            "CB-"
            + uuid.uuid4().hex[:6].upper()
        )

        order = Order.objects.create(
            user=request.user,

            pickup_token=token,

            total=total,

            status="placed",
            payment_method="store",
            payment_status="pending"
        )

        # =================================================
        # ORDER ITEMS
        # =================================================

        for checkout_item in checkout_items:

            item = checkout_item["item"]

            customization = {}

            if checkout_item["customized"]:

                customization = {

                    "size": checkout_item["size"],

                    "crust": checkout_item["crust"],

                    "toppings": checkout_item["toppings"],
                }

            OrderItem.objects.create(

                order=order,

                menu_item=item,

                item_name=item.name,

                price=checkout_item["unit_price"],

                quantity=checkout_item["quantity"],

                subtotal=checkout_item["subtotal"],

                customization=customization
            )

        # Clear cart

        request.session["cart"] = {}

        request.session.modified = True

        return redirect(
            "order_success",
            token=token
        )

    return render(
        request,
        "core/checkout.html",
        {
            "checkout_items": checkout_items,

            "total": total,
        }
    )


# =========================================================
# ORDER SUCCESS
# =========================================================

def order_success(request, token):

    if not request.user.is_authenticated:

        return redirect("login")

    order = get_object_or_404(
        Order,

        pickup_token=token,

        user=request.user
    )

    return render(
        request,
        "core/order_success.html",
        {
            "order": order,
        }
    )

# =========================================================
# ABOUT US
# =========================================================

def about(request):
    return render(request, "core/about.html")


# =========================================================
# SEO BLOG
# =========================================================

def blog(request):
    return render(request, "core/blog.html")


# =========================================================
# MY ORDERS
# =========================================================

def my_orders(request):

    if not request.user.is_authenticated:
        return redirect("login")

    orders = Order.objects.filter(
        user=request.user
    ).prefetch_related(
        "items__menu_item__outlet"
    ).order_by("-created_at", "-id")

    response = render(
        request,
        "core/my_orders.html",
        {
            "orders": orders,
        }
    )

    response["Cache-Control"] = "private, no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"

    return response


# Temporary staff-only GA4 verification page
from django.contrib.admin.views.decorators import staff_member_required
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods


@staff_member_required
@never_cache
@csrf_protect
@require_http_methods(["GET", "POST"])
def ga4_live_test(request):
    response = render(
        request,
        "core/ga4_live_test.html",
        {
            "consent": request.method == "POST"
            and request.POST.get("consent") == "yes"
        }
    )
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response
