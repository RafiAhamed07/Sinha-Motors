import pytest
from django.urls import reverse

from apps.core.factories import SiteSettingsFactory
from apps.core.models import SiteSettings
from apps.core.utils import clean_phone_number, whatsapp_link


@pytest.mark.django_db
class TestSiteSettings:
    def test_site_settings_singleton_defaults(self):
        settings = SiteSettings.get_solo()
        assert settings.site_name == "Sinha Motors"
        assert settings.whatsapp_number == "8801711104469"
        assert settings.currency_symbol == "৳"
        assert "Sinha Motors" in str(settings)

    def test_site_settings_factory(self):
        settings = SiteSettingsFactory()
        assert settings.site_name == "Sinha Motors"


class TestWhatsAppHelper:
    def test_clean_phone_number(self):
        assert clean_phone_number("+880 1711-104469") == "8801711104469"
        assert clean_phone_number("01711-104469") == "01711104469"

    @pytest.mark.django_db
    def test_whatsapp_link_default(self):
        url = whatsapp_link()
        assert url == "https://wa.me/8801711104469"

    @pytest.mark.django_db
    def test_whatsapp_link_with_text(self):
        url = whatsapp_link(text="Hello Sinha Motors! How much is the car?")
        assert url.startswith("https://wa.me/8801711104469?text=")
        assert "Hello%20Sinha%20Motors" in url


@pytest.mark.django_db
class TestHomeViewSmoke:
    def test_home_page_status_and_seo(self, client):
        SiteSettingsFactory()
        url = reverse("core:home")
        response = client.get(url)

        assert response.status_code == 200
        html = response.content.decode("utf-8")

        # Smoke check: exactly one <h1>
        h1_count = html.count("<h1")
        assert h1_count == 1, f"Expected exactly one <h1>, found {h1_count}"

        # Smoke check: canonical link present
        assert '<link rel="canonical"' in html

        # Smoke check: title and brand present
        assert "<title>Sinha Motors" in html

        # Smoke check: skip to content link present
        assert 'href="#main-content"' in html

        # Smoke check: floating whatsapp present
        assert "wa.me" in html

    def test_health_check_endpoint(self, client):
        url = reverse("core:health_check")
        response = client.get(url)
        assert response.status_code == 200
        assert response.content == b"OK"

    def test_site_settings_edit_reflects_on_home(self, client, admin_user):
        client.force_login(admin_user)
        settings = SiteSettings.get_solo()
        settings.site_name = "Sinha Motors Test Room"
        settings.tagline = "New Tagline for Luxury"
        settings.save()

        # Public home should immediately reflect updated settings
        response = client.get(reverse("core:home"))
        assert response.status_code == 200
        content = response.content.decode("utf-8")
        assert "Sinha Motors Test Room" in content
        assert "New Tagline for Luxury" in content
