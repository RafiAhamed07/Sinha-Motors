from datetime import timedelta
from typing import Any

from django.http import HttpRequest
from django.utils import timezone

from apps.core.utils import clean_phone_number, whatsapp_link
from apps.inventory.models import Car
from apps.leads.models import Lead


def dashboard_callback(request: HttpRequest, context: dict[str, Any]) -> dict[str, Any]:
    """Provide KPI cards, latest leads, and data-quality alerts to the admin index."""
    now = timezone.now()
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    week_ago = now - timedelta(days=7)

    try:
        published_cars = Car.objects.filter(is_published=True).count()
        available_cars = Car.objects.filter(
            is_published=True, status="available"
        ).count()
        sold_this_month = Car.objects.filter(
            status="sold", updated_at__gte=month_start
        ).count()
        new_leads = Lead.objects.filter(status="new").count()
        leads_this_week = Lead.objects.filter(created_at__gte=week_ago).count()

        # Quality checklist nudges
        cars_no_images = list(Car.objects.filter(images__isnull=True).distinct()[:5])
        cars_no_price = list(Car.objects.filter(price_bdt__isnull=True)[:5])

        # Latest leads with WhatsApp helper
        latest_leads = list(
            Lead.objects.select_related("car").order_by("-created_at")[:6]
        )
        for lead in latest_leads:
            msg = (
                f"Hello {lead.name}, thank you for contacting Sinha Motors regarding "
                f"{lead.car.title if lead.car else 'our cars'}."
            )
            lead.wa_url = whatsapp_link(text=msg, number=lead.phone)
            lead.clean_phone = clean_phone_number(lead.phone)

    except Exception:
        published_cars = available_cars = sold_this_month = new_leads = (
            leads_this_week
        ) = 0
        cars_no_images = []
        cars_no_price = []
        latest_leads = []

    context.update(
        {
            "kpi_published_cars": published_cars,
            "kpi_available_cars": available_cars,
            "kpi_sold_this_month": sold_this_month,
            "kpi_new_leads": new_leads,
            "kpi_leads_this_week": leads_this_week,
            "checklist_no_images": cars_no_images,
            "checklist_no_price": cars_no_price,
            "latest_leads": latest_leads,
        }
    )
    return context
