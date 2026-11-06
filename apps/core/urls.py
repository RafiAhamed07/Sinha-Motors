from django.urls import path

from apps.core.views import HomeView, health_check

app_name = "core"

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("healthz", health_check, name="health_check"),
]
