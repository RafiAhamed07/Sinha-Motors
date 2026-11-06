from django.urls import path

from apps.leads import views

app_name = "leads"

urlpatterns = [
    path("contact/", views.contact_submit_view, name="contact_submit"),
    path("inquiry/", views.inquiry_submit_view, name="inquiry_submit"),
    path("sell/", views.sell_car_submit_view, name="sell_car_submit"),
]
