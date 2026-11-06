from django.http import HttpRequest, HttpResponse
from django.views.generic import TemplateView


class HomeView(TemplateView):
    """Public home page view."""

    template_name = "pages/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        # Phase 0 empty branded home context
        return context


def health_check(request: HttpRequest) -> HttpResponse:
    """Simple 200 OK health check endpoint for monitoring."""
    return HttpResponse("OK", content_type="text/plain")
