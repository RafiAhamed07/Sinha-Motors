from django.urls import path
from django.views.generic import RedirectView

from apps.core.views import (
    AboutView,
    ContactView,
    HomeView,
    PageDetailView,
    SellYourCarView,
    health_check,
)

app_name = "core"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("healthz", health_check, name="health_check"),
    path("about/", AboutView.as_view(), name="about"),
    path("contact/", ContactView.as_view(), name="contact"),
    path("sell-your-car/", SellYourCarView.as_view(), name="sell_your_car"),
    path(
        "sell/",
        RedirectView.as_view(pattern_name="core:sell_your_car", permanent=True),
        name="sell_redirect",
    ),
    path(
        "privacy/",
        PageDetailView.as_view(),
        {"slug": "privacy"},
        name="privacy",
    ),
    path(
        "terms/",
        PageDetailView.as_view(),
        {"slug": "terms"},
        name="terms",
    ),
    path("<slug:slug>/", PageDetailView.as_view(), name="page_detail"),
]
