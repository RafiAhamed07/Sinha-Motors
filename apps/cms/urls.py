from django.urls import path

from apps.cms.views import ServiceDetailView, ServiceListView

app_name = "cms"

urlpatterns = [
    path("", ServiceListView.as_view(), name="service_list"),
    path("<slug:slug>/", ServiceDetailView.as_view(), name="service_detail"),
]
