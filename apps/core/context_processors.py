from django.http import HttpRequest
from django.utils import timezone

from apps.core.cache_utils import get_cache_version
from apps.core.models import SiteSettings
from apps.core.utils import whatsapp_link


def site_context(request: HttpRequest) -> dict:
    """Inject global site settings and common URLs into all templates."""
    try:
        settings = SiteSettings.get_solo()
    except Exception:
        # Fallback if DB is not migrated yet
        settings = None

    if settings:
        wa_url = whatsapp_link(
            text=settings.whatsapp_default_message,
            number=settings.whatsapp_number,
        )
    else:
        wa_url = "https://wa.me/8801711104469"

    nav_links = [
        {"name": "Home", "url": "/"},
        {"name": "Inventory", "url": "/cars/"},
        {"name": "Sell Your Car", "url": "/sell-your-car/"},
        {"name": "Services", "url": "/services/"},
        {"name": "Blog", "url": "/blog/"},
        {"name": "About", "url": "/about/"},
        {"name": "Contact", "url": "/contact/"},
    ]

    return {
        "site_settings": settings,
        "default_whatsapp_url": wa_url,
        "nav_links": nav_links,
        "current_year": timezone.now().year,
        "cache_version": get_cache_version(),
    }
