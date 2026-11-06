from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin_path = getattr(settings, "ADMIN_URL_PATH", "manage/").strip("/")

urlpatterns = [
    path(f"{admin_path}/", admin.site.urls),
    path("", include("apps.core.urls", namespace="core")),
    path("cars/", include("apps.inventory.urls", namespace="inventory")),
    path("leads/", include("apps.leads.urls", namespace="leads")),
    path("blog/", include("apps.blog.urls", namespace="blog")),
    path("seo/", include("apps.seo.urls", namespace="seo")),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
