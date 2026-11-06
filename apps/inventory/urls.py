from django.urls import path

from apps.inventory.views import (
    BodyTypeDetailView,
    CarDetailView,
    InventoryView,
)

app_name = "inventory"

urlpatterns = [
    path("", InventoryView.as_view(), name="inventory"),
    path("body/<slug:slug>/", BodyTypeDetailView.as_view(), name="body_type_detail"),
    path("<slug:slug>/", CarDetailView.as_view(), name="car_detail"),
]
