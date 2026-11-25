from django.urls import path

from . import views


urlpatterns = [
    path("ga4-test/", views.ga4_live_test, name="ga4_live_test"),

    path("my-orders/", views.my_orders, name="my_orders"),

    path("about/", views.about, name="about"),

    path(
        "blog/campus-food-ordering/",
        views.blog,
        name="blog"
    ),


    # =====================================================
    # HOME
    # =====================================================

    path(
        "",
        views.home,
        name="home"
    ),


    # =====================================================
    # SEARCH
    # =====================================================

    path(
        "search/",
        views.search,
        name="search"
    ),


    # =====================================================
    # CATEGORY
    # =====================================================

    path(
        "category/<str:category>/",
        views.category,
        name="category"
    ),


    # =====================================================
    # OUTLET
    # =====================================================

    path(
        "outlet/<int:outlet_id>/",
        views.outlet_detail,
        name="outlet_detail"
    ),


    # =====================================================
    # PIZZA CUSTOMIZATION
    # =====================================================

    path(
        "pizza/<int:item_id>/",
        views.pizza_customize,
        name="pizza_customize"
    ),


    # =====================================================
    # AUTHENTICATION
    # =====================================================

    path(
        "login/",
        views.login_view,
        name="login"
    ),

    path(
        "logout/",
        views.logout_view,
        name="logout"
    ),


    # =====================================================
    # CART
    # =====================================================

    path(
        "cart/",
        views.cart,
        name="cart"
    ),

    path(
        "cart/add/<int:item_id>/",
        views.add_to_cart,
        name="add_to_cart"
    ),

    # IMPORTANT:
    # cart_key is STR because customized pizzas have keys like:
    # pizza_1_medium_cheese_burst_onion

    path(
        "cart/update/<str:cart_key>/",
        views.update_cart,
        name="update_cart"
    ),

    path(
        "cart/remove/<str:cart_key>/",
        views.remove_from_cart,
        name="remove_from_cart"
    ),


    # =====================================================
    # CHECKOUT
    # =====================================================

    path(
        "checkout/",
        views.checkout,
        name="checkout"
    ),

    path(
        "order-success/<str:token>/",
        views.order_success,
        name="order_success"
    ),
]