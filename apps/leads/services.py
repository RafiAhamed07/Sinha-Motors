import logging
from typing import Any

from django.conf import settings
from django.core.files.uploadedfile import UploadedFile
from django.core.mail import send_mail
from django.http import HttpRequest

from apps.core.models import SiteSettings
from apps.core.utils import build_lead_whatsapp_url
from apps.leads.models import Lead, SellCarPhoto
from apps.leads.security import get_ip_hash

logger = logging.getLogger(__name__)


def create_lead(
    data: dict[str, Any],
    lead_type: str = "inquiry",
    request: HttpRequest | None = None,
    photos: list[UploadedFile] | None = None,
) -> Lead:
    """Create a new Lead record with marketing tracking, files, and notification."""
    source_url = ""
    utm_source = ""
    utm_medium = ""
    utm_campaign = ""
    utm_term = ""
    utm_content = ""
    ip_hash = ""

    if request:
        source_url = request.META.get("HTTP_REFERER", "")[:500]
        utm_source = (request.GET.get("utm_source") or data.get("utm_source", ""))[:100]
        utm_medium = (request.GET.get("utm_medium") or data.get("utm_medium", ""))[:100]
        utm_campaign = (
            request.GET.get("utm_campaign") or data.get("utm_campaign", "")
        )[:100]
        utm_term = (request.GET.get("utm_term") or data.get("utm_term", ""))[:100]
        utm_content = (request.GET.get("utm_content") or data.get("utm_content", ""))[
            :100
        ]
        ip_hash = get_ip_hash(request)

    lead = Lead.objects.create(
        type=lead_type,
        name=data.get("name", "").strip(),
        phone=data.get("phone", "").strip(),
        email=data.get("email", "").strip(),
        message=data.get("message", "").strip(),
        car=data.get("car"),
        preferred_date=data.get("preferred_date"),
        sell_brand=data.get("sell_brand", "").strip(),
        sell_model=data.get("sell_model", "").strip(),
        sell_year=data.get("sell_year"),
        sell_mileage=data.get("sell_mileage"),
        sell_expected_price=data.get("sell_expected_price"),
        source_url=source_url,
        utm_source=utm_source,
        utm_medium=utm_medium,
        utm_campaign=utm_campaign,
        utm_term=utm_term,
        utm_content=utm_content,
        ip_hash=ip_hash,
        status="new",
    )

    if photos:
        for photo in photos:
            SellCarPhoto.objects.create(lead=lead, image=photo)

    # Trigger internal staff notification if configured
    send_lead_notification(lead, request=request)

    return lead


def send_lead_notification(lead: Lead, request: HttpRequest | None = None) -> bool:
    """Send an instant email alert to the showroom mailbox set in SiteSettings."""
    try:
        site_settings = SiteSettings.get_solo()
        recipient = site_settings.lead_notification_email
        if not recipient:
            return False

        subject = f"[Sinha Motors CRM] New {lead.get_type_display()} from {lead.name}"

        lines = [
            f"A new prospect submitted an inquiry on {site_settings.site_name}.",
            "",
            f"Type: {lead.get_type_display()}",
            f"Name: {lead.name}",
            f"Phone: {lead.phone}",
            f"Email: {lead.email or 'N/A'}",
        ]

        if lead.car:
            lines.append(
                f"Vehicle: {lead.car.title} (Stock #{lead.car.stock_number or 'N/A'})"
            )

        if lead.preferred_date:
            lines.append(f"Preferred Date: {lead.preferred_date.strftime('%Y-%m-%d')}")

        if lead.type == "sell_car":
            lines.append(
                f"Sell Vehicle: {lead.sell_year or ''} {lead.sell_brand or ''} {lead.sell_model or ''}"
            )
            if lead.sell_mileage:
                lines.append(f"Mileage: {lead.sell_mileage:,} km")
            if lead.sell_expected_price:
                lines.append(f"Expected Price: BDT {lead.sell_expected_price:,.0f}")
            photo_count = lead.photos.count()
            if photo_count:
                lines.append(f"Attached Photos: {photo_count}")

        if lead.message:
            lines.append("")
            lines.append("Customer Message / Notes:")
            lines.append(lead.message)

        if lead.source_url:
            lines.append("")
            lines.append(f"Origin Page: {lead.source_url}")

        if request:
            admin_url = request.build_absolute_uri(
                f"/manage/leads/lead/{lead.pk}/change/"
            )
            lines.append("")
            lines.append(f"View in Admin Dashboard: {admin_url}")

        body = "\n".join(lines)
        from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "noreply@sinhamotors.com")

        send_mail(
            subject=subject,
            message=body,
            from_email=from_email,
            recipient_list=[recipient],
            fail_silently=True,
        )
        return True

    except Exception as exc:
        logger.warning("Failed to dispatch lead notification email: %s", exc)
        return False


def get_lead_whatsapp_url(lead: Lead, request: HttpRequest | None = None) -> str:
    """Convenience helper to retrieve the prefilled customer WhatsApp URL."""
    return build_lead_whatsapp_url(lead)
