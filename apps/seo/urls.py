from django.urls import path

from apps.seo.views import robots_txt, sitemap_xml

app_name = "seo"

urlpatterns = [
    path("robots.txt", robots_txt, name="robots_txt"),
    path("sitemap.xml", sitemap_xml, name="sitemap_xml"),
]
