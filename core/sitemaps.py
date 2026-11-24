
from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from .models import Outlet


# HOMEPAGE SITEMAP
class StaticViewSitemap(Sitemap):

    changefreq = "weekly"
    priority = 0.8

    def items(self):
        return ["home", "about", "blog"]

    def location(self, item):
        return reverse(item)


# FOOD CATEGORY SITEMAP
class CategorySitemap(Sitemap):

    changefreq = "weekly"
    priority = 0.7

    def items(self):
        return [
            "pizza",
            "burger",
            "indian",
            "chinese",
            "maggi",
            "snacks",
            "beverages",
            "desserts",
            "sandwich",
        ]

    def location(self, item):
        return reverse("category", args=[item])


# FOOD OUTLET SITEMAP
class OutletSitemap(Sitemap):

    changefreq = "weekly"
    priority = 0.9

    def items(self):
        return Outlet.objects.order_by("id")

    def location(self, item):
        return reverse("outlet_detail", args=[item.id])
