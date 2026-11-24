import json

from django import template
from django.conf import settings
from django.urls import reverse
from django.utils.html import format_html
from django.utils.safestring import mark_safe

register = template.Library()


def render_schema(data):
    payload = json.dumps(data).replace("<", "\\u003c")

    return format_html(
        '<script type="application/ld+json">{}</script>',
        mark_safe(payload)
    )


@register.simple_tag(takes_context=True)
def website_schema(context):
    request = context["request"]
    home_url = request.build_absolute_uri(reverse("home"))

    data = {
        "@context": "https://schema.org",
        "@graph": [
            {
                "@type": "Organization",
                "@id": home_url + "#organization",
                "name": "CampusBite",
                "url": home_url,
                "description": "A student-developed campus food ordering project."
            },
            {
                "@type": "WebSite",
                "@id": home_url + "#website",
                "name": "CampusBite",
                "url": home_url,
                "description": "Campus food ordering website for Bennett University students.",
                "inLanguage": "en",
                "publisher": {
                    "@id": home_url + "#organization"
                }
            }
        ]
    }

    return render_schema(data)


@register.simple_tag(takes_context=True)
def breadcrumb_schema(context, page_name):
    request = context["request"]

    data = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {
                "@type": "ListItem",
                "position": 1,
                "name": "Home",
                "item": request.build_absolute_uri(reverse("home"))
            },
            {
                "@type": "ListItem",
                "position": 2,
                "name": str(page_name),
                "item": request.build_absolute_uri(request.path)
            }
        ]
    }

    return render_schema(data)


@register.simple_tag(takes_context=True)
def article_schema(context):
    request = context["request"]

    home_url = request.build_absolute_uri(reverse("home"))
    article_url = request.build_absolute_uri(reverse("blog"))

    data = {
        "@context": "https://schema.org",
        "@type": "BlogPosting",
        "headline": "Campus Food Ordering: A Smarter Way to Order Food at Bennett University",
        "description": "Discover how digital menus, online ordering and pickup tokens can simplify the student dining experience.",
        "url": article_url,
        "mainEntityOfPage": {
            "@type": "WebPage",
            "@id": article_url
        },
        "datePublished": "2026-11-24T18:58:41+05:30",
        "inLanguage": "en",
        "author": {
            "@type": "Organization",
            "name": "CampusBite Team",
            "url": request.build_absolute_uri(reverse("about"))
        },
        "publisher": {
            "@type": "Organization",
            "name": "CampusBite",
            "url": home_url
        },
        "keywords": [
            "campus food ordering",
            "student food ordering",
            "college food ordering",
            "campus food menu",
            "food pickup system"
        ]
    }

    return render_schema(data)


@register.simple_tag(takes_context=True)
def canonical_url(context):
    request = context["request"]
    site_url = settings.SEO_SITE_URL

    if not site_url:
        return ""

    canonical = site_url + request.path

    return format_html(
        '<link rel="canonical" href="{}">',
        canonical
    )
