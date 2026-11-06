from django.views.generic import DetailView, ListView

from apps.cms.models import Service


class ServiceListView(ListView):
    """Showcase all automotive services offered by Sinha Motors."""

    model = Service
    template_name = "pages/service_list.html"
    context_object_name = "services"

    def get_queryset(self):
        return Service.objects.filter(is_active=True).order_by("sort_order", "title")


class ServiceDetailView(DetailView):
    """Detailed view for a specific showroom service."""

    model = Service
    template_name = "pages/service_detail.html"
    context_object_name = "service"

    def get_queryset(self):
        return Service.objects.filter(is_active=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["other_services"] = (
            Service.objects.filter(is_active=True)
            .exclude(pk=self.object.pk)
            .order_by("sort_order")[:4]
        )
        return context
