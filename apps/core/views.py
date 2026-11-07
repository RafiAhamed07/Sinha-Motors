from django.db.models import Count, Q
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.utils.decorators import method_decorator
from django.views.generic import DetailView, TemplateView

from apps.cms.models import (
    FAQ,
    HeroSlide,
    HomeSection,
    Service,
    Stat,
    TeamMember,
    Testimonial,
    ValueProp,
)
from apps.core.cache_utils import cache_page_anonymous
from apps.core.models import Page
from apps.inventory.models import BodyType, Brand, Car
from apps.leads.forms import ContactForm, SellCarForm


@method_decorator(cache_page_anonymous(timeout=120), name="dispatch")
class HomeView(TemplateView):
    """Dynamic Homepage driven by admin-managed HomeSection order and CMS models."""

    template_name = "pages/home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Admin-controlled active sections ordered by sort_order
        sections = list(
            HomeSection.objects.filter(is_active=True).order_by("sort_order")
        )

        # Fallback if seed has not been run or sections empty
        if not sections:
            default_keys = [
                "hero",
                "quick_search",
                "featured",
                "brands",
                "body_types",
                "why_us",
                "stats",
                "services",
                "latest",
                "testimonials",
                "video",
                "cta",
            ]
            sections = [HomeSection(key=k, is_active=True) for k in default_keys]

        # Hero slides
        hero_slides = list(
            HeroSlide.objects.filter(is_active=True)
            .select_related("link_to_car")
            .order_by("sort_order", "-created_at")
        )

        # Featured cars
        featured_cars = list(
            Car.objects.filter(is_published=True, is_featured=True)
            .select_related("brand", "model", "body_type")
            .prefetch_related("images")
            .order_by("-published_at", "-created_at")[:6]
        )

        # Latest arrivals
        latest_cars = list(
            Car.objects.filter(is_published=True)
            .select_related("brand", "model", "body_type")
            .prefetch_related("images")
            .order_by("-published_at", "-created_at")[:6]
        )

        # Brands (featured ones for the brand strip, all for quick search)
        all_brands = list(Brand.objects.all().order_by("name"))
        featured_brands = list(
            Brand.objects.filter(is_featured=True).order_by("sort_order", "name")
        )
        if not featured_brands:
            featured_brands = all_brands[:8]

        # Body types
        body_types = list(
            BodyType.objects.annotate(
                car_count=Count("cars", filter=Q(cars__is_published=True))
            ).order_by("sort_order", "name")
        )

        # Value props (Why Sinha Motors)
        value_props = list(
            ValueProp.objects.filter(is_active=True).order_by("sort_order")
        )

        # Active showroom stats
        stats = list(Stat.objects.filter(is_active=True).order_by("sort_order"))

        # Automotive services
        services = list(
            Service.objects.filter(is_active=True).order_by("sort_order")[:6]
        )

        # Testimonials
        testimonials = list(
            Testimonial.objects.filter(is_active=True).order_by("sort_order")
        )

        context.update(
            {
                "sections": sections,
                "hero_slides": hero_slides,
                "first_slide": hero_slides[0] if hero_slides else None,
                "featured_cars": featured_cars,
                "latest_cars": latest_cars,
                "all_brands": all_brands,
                "featured_brands": featured_brands,
                "body_types": body_types,
                "value_props": value_props,
                "stats": stats,
                "services": services,
                "testimonials": testimonials,
            }
        )
        return context


class AboutView(TemplateView):
    """About Sinha Motors page with showroom story, stats, team and trust pillars."""

    template_name = "pages/about.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["value_props"] = ValueProp.objects.filter(is_active=True).order_by(
            "sort_order"
        )
        context["stats"] = Stat.objects.filter(is_active=True).order_by("sort_order")
        context["team"] = TeamMember.objects.all().order_by("sort_order", "name")
        context["faqs"] = FAQ.objects.filter(is_active=True, scope="global").order_by(
            "sort_order"
        )
        return context


class ContactView(TemplateView):
    """Showroom contact page with location map, phone, WhatsApp and inquiries."""

    template_name = "pages/contact.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = ContactForm()
        context["faqs"] = FAQ.objects.filter(is_active=True).order_by("sort_order")[:5]
        return context


class SellYourCarView(TemplateView):
    """Sell or trade-in car landing page."""

    template_name = "pages/sell_your_car.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["form"] = SellCarForm()
        context["faqs"] = FAQ.objects.filter(
            is_active=True, scope__in=["sell", "global"]
        ).order_by("sort_order")
        return context


class PageDetailView(DetailView):
    """Render administrative CMS Page (e.g. /privacy/, /terms/)."""

    model = Page
    template_name = "pages/page_detail.html"
    context_object_name = "page_obj"

    def get_queryset(self):
        return Page.objects.filter(is_published=True)


def health_check(request: HttpRequest) -> HttpResponse:
    """Simple 200 OK health check endpoint for monitoring."""
    return HttpResponse("OK", content_type="text/plain")


def custom_404(request: HttpRequest, exception=None) -> HttpResponse:
    """Corporate branded 404 page."""
    return render(request, "pages/404.html", status=404)


def custom_500(request: HttpRequest) -> HttpResponse:
    """Corporate branded 500 error page."""
    return render(request, "pages/500.html", status=500)
