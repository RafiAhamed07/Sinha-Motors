import io
import time
from decimal import Decimal

import pytest
from django.contrib.messages.storage.cookie import CookieStorage
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client, RequestFactory
from django.urls import reverse
from PIL import Image

from apps.core.models import SiteSettings
from apps.core.utils import (
    build_lead_whatsapp_message,
    build_lead_whatsapp_url,
    clean_phone_number,
    whatsapp_link,
)
from apps.inventory.models import BodyType, Brand, Car, CarModel
from apps.leads.admin import LeadAdmin, get_new_leads_badge
from apps.leads.forms import ContactForm, SellCarForm
from apps.leads.models import Lead
from apps.leads.security import (
    check_rate_limit,
    get_client_ip,
    get_ip_hash,
    make_time_trap_token,
    signer,
    verify_time_trap,
)


def make_valid_time_token(seconds_ago: int = 5) -> str:
    return signer.sign(str(int(time.time() - seconds_ago)))


def create_test_image(
    filename: str = "test.jpg", format: str = "JPEG"
) -> SimpleUploadedFile:
    file_obj = io.BytesIO()
    image = Image.new("RGB", (100, 100), color=(200, 50, 50))
    image.save(file_obj, format=format)
    file_obj.seek(0)
    return SimpleUploadedFile(
        filename, file_obj.read(), content_type=f"image/{format.lower()}"
    )


@pytest.mark.django_db
class TestWhatsAppHelpers:
    def setup_method(self):
        self.settings = SiteSettings.get_solo()
        self.settings.whatsapp_number = "8801711104469"
        self.settings.whatsapp_car_message_template = "Hello Sinha Motors, I'm interested in the {year} {brand} {model} ({price}). {url}"
        self.settings.save()

    def test_clean_phone_number(self):
        assert clean_phone_number("+880 1711-104469") == "8801711104469"
        assert clean_phone_number("01711-104469") == "01711104469"
        assert clean_phone_number(None) == ""

    def test_whatsapp_link_basic(self):
        url = whatsapp_link()
        assert url == "https://wa.me/8801711104469"

    def test_whatsapp_link_with_text(self):
        url = whatsapp_link(text="Hello Sinha Motors", number="8801711104469")
        assert url == "https://wa.me/8801711104469?text=Hello%20Sinha%20Motors"

    def test_car_whatsapp_url_from_template(self):
        brand = Brand.objects.create(name="Toyota", slug="toyota")
        model = CarModel.objects.create(brand=brand, name="Premio", slug="premio")
        body = BodyType.objects.create(name="Sedan", slug="sedan")
        car = Car.objects.create(
            brand=brand,
            model=model,
            body_type=body,
            year=2019,
            price_bdt=Decimal("3500000"),
            is_published=True,
        )

        wa_url = car.get_whatsapp_url()
        assert "wa.me/8801711104469" in wa_url
        assert "Toyota" in wa_url
        assert "Premio" in wa_url
        assert "2019" in wa_url
        assert (
            "35%2C00%2C000" in wa_url
            or "3500000" in wa_url
            or "3%2C500%2C000" in wa_url
        )

    def test_lead_whatsapp_formatting(self):
        lead = Lead.objects.create(
            type="inquiry",
            name="Rahim Ahmed",
            phone="01711000000",
            message="What is the lowest cash price?",
        )
        msg = build_lead_whatsapp_message(lead)
        assert "Rahim Ahmed" in msg
        assert "01711000000" in msg
        assert "What is the lowest cash price?" in msg

        wa_url = build_lead_whatsapp_url(lead)
        assert "https://wa.me/8801711104469" in wa_url
        assert "Rahim%20Ahmed" in wa_url


@pytest.mark.django_db
class TestSecurityAndAntiSpam:
    def setup_method(self):
        cache.clear()
        self.factory = RequestFactory()

    def test_ip_extraction_and_hash(self):
        req = self.factory.get("/", HTTP_X_FORWARDED_FOR="103.20.10.5, 10.0.0.1")
        ip = get_client_ip(req)
        assert ip == "103.20.10.5"
        ip_hash = get_ip_hash(req)
        assert len(ip_hash) == 64

    def test_time_trap_verification(self):
        # Valid token (> 2 seconds ago)
        token = make_valid_time_token(seconds_ago=5)
        valid, msg = verify_time_trap(token, min_seconds=2)
        assert valid is True
        assert msg == ""

        # Too quick (< 2 seconds)
        fresh_token = make_time_trap_token()
        valid, msg = verify_time_trap(fresh_token, min_seconds=2)
        assert valid is False
        assert "too quickly" in msg

        # Tampered / invalid token
        valid, msg = verify_time_trap("tampered:token:signature")
        assert valid is False

    def test_rate_limiter(self):
        req = self.factory.post("/", REMOTE_ADDR="192.168.1.100")
        for _ in range(5):
            allowed, _ = check_rate_limit(req, limit=5, window_seconds=60)
            assert allowed is True

        # 6th submission should exceed limit
        allowed, err = check_rate_limit(req, limit=5, window_seconds=60)
        assert allowed is False
        assert "Too many submissions" in err

    def test_honeypot_rejection_in_form(self):
        token = make_valid_time_token(seconds_ago=5)
        data = {
            "name": "Bot Spammer",
            "phone": "01711999999",
            "message": "Visit our casino website",
            "website_url_hp": "http://spamsite.com",  # Honeypot filled!
            "time_token": token,
        }
        form = ContactForm(data=data)
        assert not form.is_valid()
        assert "website_url_hp" in form.errors or "__all__" in form.errors


@pytest.mark.django_db
class TestLeadFormsAndViews:
    def setup_method(self):
        cache.clear()
        self.client = Client()
        self.settings = SiteSettings.get_solo()
        self.settings.whatsapp_number = "8801711104469"
        self.settings.lead_notification_email = "leads@sinhamotors.com"
        self.settings.save()

        # Seed minimal car
        self.brand = Brand.objects.create(name="Toyota", slug="toyota")
        self.model = CarModel.objects.create(
            brand=self.brand, name="Allion", slug="allion"
        )
        self.body = BodyType.objects.create(name="Sedan", slug="sedan")
        self.car = Car.objects.create(
            brand=self.brand,
            model=self.model,
            body_type=self.body,
            year=2018,
            price_bdt=Decimal("2650000"),
            is_published=True,
        )

    def test_contact_form_submission_htmx(self):
        url = reverse("leads:contact_submit")
        token = make_valid_time_token(seconds_ago=5)

        data = {
            "name": "Zubaer Hossain",
            "phone": "+880 1711-223344",
            "email": "zubaer@example.com",
            "message": "Do you offer exchange for older sedans?",
            "time_token": token,
            "website_url_hp": "",
        }

        resp = self.client.post(url, data=data, HTTP_HX_REQUEST="true")
        assert resp.status_code == 200
        assert "Message Received!" in resp.content.decode()
        assert "Continue on WhatsApp" in resp.content.decode()

        # Check DB
        lead = Lead.objects.filter(phone="+880 1711-223344").first()
        assert lead is not None
        assert lead.type == "contact"
        assert lead.name == "Zubaer Hossain"
        assert lead.status == "new"

        # Check notification email dispatched
        assert len(mail.outbox) >= 1
        assert "leads@sinhamotors.com" in mail.outbox[-1].to
        assert "Zubaer Hossain" in mail.outbox[-1].subject

    def test_inquiry_form_submission_with_car(self):
        url = reverse("leads:inquiry_submit")
        token = make_valid_time_token(seconds_ago=5)

        data = {
            "name": "Tanvir Rahman",
            "phone": "01811223344",
            "email": "tanvir@example.com",
            "type": "test_drive",
            "car": str(self.car.pk),
            "preferred_date": "2026-11-15",
            "message": "Prefer Saturday morning test drive.",
            "time_token": token,
            "website_url_hp": "",
        }

        resp = self.client.post(url, data=data, HTTP_HX_REQUEST="true")
        assert resp.status_code == 200
        assert "Test Drive Booked!" in resp.content.decode()
        assert "Chat with Sales on WhatsApp" in resp.content.decode()

        lead = Lead.objects.filter(phone="01811223344").first()
        assert lead is not None
        assert lead.type == "test_drive"
        assert lead.car == self.car

    def test_sell_car_submission_with_photos(self):
        url = reverse("leads:sell_car_submit")
        token = make_valid_time_token(seconds_ago=5)

        img1 = create_test_image("front.jpg")
        img2 = create_test_image("interior.png", format="PNG")

        data = {
            "name": "Kamrul Islam",
            "phone": "01911334455",
            "sell_brand": "Honda",
            "sell_model": "Vezel Z Package",
            "sell_year": "2019",
            "sell_mileage": "38000",
            "sell_expected_price": "2950000",
            "message": "First party owner, mint condition.",
            "photos": [img1, img2],
            "time_token": token,
            "website_url_hp": "",
        }

        resp = self.client.post(url, data=data, HTTP_HX_REQUEST="true")
        assert resp.status_code == 200
        assert "Valuation Request Submitted!" in resp.content.decode()
        assert "Follow-up on WhatsApp" in resp.content.decode()

        lead = Lead.objects.filter(phone="01911334455").first()
        assert lead is not None
        assert lead.type == "sell_car"
        assert lead.sell_brand == "Honda"
        assert lead.sell_model == "Vezel Z Package"
        assert lead.photos.count() == 2

    def test_sell_car_rejects_more_than_5_photos(self):
        form = SellCarForm()
        photos = [create_test_image(f"pic_{i}.jpg") for i in range(6)]
        with pytest.raises(Exception) as exc:
            form.clean_photos_list(photos)
        assert "maximum of 5 photos" in str(exc.value)

    def test_sell_car_rejects_invalid_file_extension(self):
        form = SellCarForm()
        bad_file = SimpleUploadedFile(
            "doc.pdf", b"fake-pdf", content_type="application/pdf"
        )
        with pytest.raises(Exception) as exc:
            form.clean_photos_list([bad_file])
        assert "Unsupported file format" in str(exc.value)


@pytest.mark.django_db
class TestLeadAdmin:
    def setup_method(self):
        self.factory = RequestFactory()
        self.lead_admin = LeadAdmin(Lead, None)

    def test_status_badges_and_actions(self):
        lead = Lead.objects.create(
            name="Karim Khan",
            phone="01711888999",
            type="inquiry",
            status="new",
        )

        type_badge = self.lead_admin.type_badge(lead)
        assert "Vehicle Inquiry" in type_badge

        status_badge = self.lead_admin.status_badge(lead)
        assert "New (Pending)" in status_badge

        phone_html = self.lead_admin.phone_with_actions(lead)
        assert "wa.me/8801711104469" in phone_html
        assert "tel:01711888999" in phone_html

        # Test mark actions
        qs = Lead.objects.filter(pk=lead.pk)
        req = self.factory.post("/")
        req._messages = CookieStorage(req)
        self.lead_admin.mark_contacted(req, qs)
        lead.refresh_from_db()
        assert lead.status == "contacted"

        self.lead_admin.mark_won(req, qs)
        lead.refresh_from_db()
        assert lead.status == "won"

    def test_csv_export_action(self):
        Lead.objects.create(
            name="CSV Tester",
            phone="01711001122",
            type="contact",
            status="new",
            message="Testing export",
        )
        req = self.factory.get("/")
        qs = Lead.objects.all()
        response = self.lead_admin.export_as_csv(req, qs)

        assert response.status_code == 200
        assert response["Content-Type"] == "text/csv"
        assert "attachment; filename=" in response["Content-Disposition"]
        content = response.content.decode()
        assert "CSV Tester" in content
        assert "01711001122" in content

    def test_sidebar_new_leads_badge(self):
        Lead.objects.all().delete()
        req = self.factory.get("/")
        assert get_new_leads_badge(req) == ""

        Lead.objects.create(name="Lead 1", phone="01711", status="new")
        Lead.objects.create(name="Lead 2", phone="01712", status="new")
        assert get_new_leads_badge(req) == "2"
