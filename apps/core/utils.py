import re
import urllib.parse
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from apps.leads.models import Lead


def clean_phone_number(number: str) -> str:
    """Strip all non-digits from a phone number."""
    return re.sub(r"\D", "", number or "")


def whatsapp_link(text: str = "", number: str | None = None) -> str:
    """Generate a clean wa.me direct WhatsApp link with optional prefilled message."""
    if not number:
        try:
            from apps.core.models import SiteSettings

            settings = SiteSettings.get_solo()
            number = settings.whatsapp_number or "8801711104469"
        except Exception:
            number = "8801711104469"

    clean_num = clean_phone_number(number)
    base_url = f"https://wa.me/{clean_num}"

    if text:
        encoded_text = urllib.parse.quote(text.strip())
        return f"{base_url}?text={encoded_text}"

    return base_url


def build_lead_whatsapp_message(lead: "Lead") -> str:
    """Build a tailored WhatsApp message summarizing a submitted lead inquiry."""
    lead_type = getattr(lead, "type", "inquiry")

    if lead_type == "test_drive":
        car_name = lead.car.title if lead.car else "a vehicle"
        date_str = (
            f" on {lead.preferred_date.strftime('%d %b %Y')}"
            if lead.preferred_date
            else ""
        )
        msg = (
            f"Hello Sinha Motors, I just booked a test drive for {car_name}{date_str}.\n"
            f"Name: {lead.name}\n"
            f"Phone: {lead.phone}"
        )
        if lead.message:
            msg += f"\nNote: {lead.message}"
        return msg

    elif lead_type == "sell_car":
        details = []
        if lead.sell_year or lead.sell_brand or lead.sell_model:
            car_info = f"{lead.sell_year or ''} {lead.sell_brand or ''} {lead.sell_model or ''}".strip()
            details.append(f"Car: {car_info}")
        if lead.sell_mileage:
            details.append(f"Mileage: {lead.sell_mileage:,} km")
        if lead.sell_expected_price:
            details.append(f"Expected: ৳ {lead.sell_expected_price:,.0f}")

        details_str = ("\n" + "\n".join(details)) if details else ""
        msg = (
            f"Hello Sinha Motors, I submitted a sell/trade-in inquiry on your website.{details_str}\n"
            f"Name: {lead.name}\n"
            f"Phone: {lead.phone}"
        )
        if lead.message:
            msg += f"\nNote: {lead.message}"
        return msg

    elif lead_type == "finance":
        car_name = lead.car.title if lead.car else "a vehicle"
        msg = (
            f"Hello Sinha Motors, I'm inquiring about car financing/EMI options for {car_name}.\n"
            f"Name: {lead.name}\n"
            f"Phone: {lead.phone}"
        )
        if lead.message:
            msg += f"\nMessage: {lead.message}"
        return msg

    elif lead_type == "contact":
        msg = (
            f"Hello Sinha Motors, I sent a message via your website contact form.\n"
            f"Name: {lead.name}\n"
            f"Phone: {lead.phone}"
        )
        if lead.message:
            msg += f"\nMessage: {lead.message}"
        return msg

    else:  # default 'inquiry'
        car_name = lead.car.title if lead.car else "your inventory"
        msg = (
            f"Hello Sinha Motors, I just submitted an inquiry on your website for {car_name}.\n"
            f"Name: {lead.name}\n"
            f"Phone: {lead.phone}"
        )
        if lead.message:
            msg += f"\nMessage: {lead.message}"
        return msg


def build_lead_whatsapp_url(lead: "Lead", number: str | None = None) -> str:
    """Generate wa.me link with prefilled submitted lead details."""
    message = build_lead_whatsapp_message(lead)
    return whatsapp_link(text=message, number=number)
