
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.http import HttpResponse

# SEO Sitemap
from django.contrib.sitemaps.views import sitemap
from core.sitemaps import (
    StaticViewSitemap,
    CategorySitemap,
    OutletSitemap,
)


# ROBOTS.TXT
def robots_txt(request):
    file_path = (
        settings.BASE_DIR
        / 'core'
        / 'static'
        / 'core'
        / 'robots.txt'
    )

    return HttpResponse(
        file_path.read_text(encoding='utf-8'),
        content_type='text/plain'
    )


# SITEMAP CONFIGURATION
sitemaps = {
    'static': StaticViewSitemap,
    'categories': CategorySitemap,
    'outlets': OutletSitemap,
}


# URL PATTERNS
urlpatterns = [

    # Django Admin
    path('admin/', admin.site.urls),

    # SEO - Robots.txt
    path(
        'robots.txt',
        robots_txt,
        name='robots_txt'
    ),

    # SEO - Sitemap.xml
    path(
        'sitemap.xml',
        sitemap,
        {'sitemaps': sitemaps},
        name='django.contrib.sitemaps.views.sitemap'
    ),

    # Campus Bite URLs
    path('', include('core.urls')),

]


# Development Static and Media Files
if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
