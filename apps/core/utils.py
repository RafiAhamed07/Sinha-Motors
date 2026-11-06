import re
import urllib.parse


def clean_phone_number(number: str) -> str:
    """Strip all non-digits from a phone number."""
    return re.sub(r"\D", "", number)


def whatsapp_link(text: str = "", number: str | None = None) -> str:
    """Generate a clean wa.me direct WhatsApp link with optional prefilled message."""
    if not number:
        from apps.core.models import SiteSettings

        settings = SiteSettings.get_solo()
        number = settings.whatsapp_number or "8801711104469"

    clean_num = clean_phone_number(number)
    base_url = f"https://wa.me/{clean_num}"

    if text:
        encoded_text = urllib.parse.quote(text.strip())
        return f"{base_url}?text={encoded_text}"

    return base_url
