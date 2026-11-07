from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from apps.inventory.views import BrandDetailView
from apps.seo.views import robots_txt, sitemap_xml

admin_path = getattr(settings, "ADMIN_URL_PATH", "manage/").strip("/")

urlpatterns = [
    path("robots.txt", robots_txt, name="robots_txt"),
    path("sitemap.xml", sitemap_xml, name="sitemap_xml"),
    path(f"{admin_path}/", admin.site.urls),
    path("brands/<slug:slug>/", BrandDetailView.as_view(), name="brand_detail"),
    path("cars/", include("apps.inventory.urls", namespace="inventory")),
    path("services/", include("apps.cms.urls", namespace="cms")),
    path("leads/", include("apps.leads.urls", namespace="leads")),
    path("blog/", include("apps.blog.urls", namespace="blog")),
    path("seo/", include("apps.seo.urls", namespace="seo")),
    path("", include("apps.core.urls", namespace="core")),
]

handler404 = "apps.core.views.custom_404"
handler500 = "apps.core.views.custom_500"

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
