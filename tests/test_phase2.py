from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse

from apps.blog.models import Category, Post
from apps.cms.models import (
    HeroSlide,
    HomeSection,
    Service,
)
from apps.core.models import Page, SiteSettings
from apps.core.templatetags.currency_tags import (
    bdt,
    bdt_num,
    format_km,
)
from apps.inventory.admin import BrandAdmin
from apps.inventory.models import BodyType, Brand, Car, CarModel


@pytest.mark.django_db
class TestCurrencyTags:
    def test_bdt_formatting(self):
        assert bdt(4500000) == "৳ 45,00,000"
        assert bdt(50000) == "৳ 50,000"
        assert bdt(500) == "৳ 500"
        assert bdt(12345678) == "৳ 1,23,45,678"
        assert bdt(None) == "Call for price"
        assert bdt("") == "Call for price"
        assert bdt(0) == "Call for price"

    def test_bdt_num(self):
        assert bdt_num(4500000) == "45,00,000"
        assert bdt_num(None) == "Call for price"

    def test_format_km(self):
        assert format_km(24500) == "24,500 km"
        assert format_km(0) == "0 km"
        assert format_km(None) == "0 km"


@pytest.mark.django_db
class TestPublicPages:
    @pytest.fixture(autouse=True)
    def setup_data(self):
        self.client = Client()
        self.settings = SiteSettings.get_solo()
        self.settings.site_name = "Sinha Motors"
        self.settings.whatsapp_number = "8801711104469"
        self.settings.phone_display = "+880 1711-104469"
        self.settings.save()

        # Brand & Model
        self.brand = Brand.objects.create(
            name="Toyota", slug="toyota", description="Toyota cars in Dhaka."
        )
        self.car_model = CarModel.objects.create(
            brand=self.brand, name="Prado", slug="prado"
        )
        self.body_type = BodyType.objects.create(name="SUV", slug="suv", icon="car")

        # Car
        self.car = Car.objects.create(
            brand=self.brand,
            model=self.car_model,
            trim="TX L-Package",
            year=2021,
            body_type=self.body_type,
            price_bdt=Decimal("12500000.00"),
            condition="reconditioned",
            status="available",
            fuel="octane",
            transmission="automatic",
            mileage_km=32000,
            is_published=True,
            is_featured=True,
        )

        # Hero slide
        self.slide = HeroSlide.objects.create(
            headline="Drive Your Next Chapter",
            subheadline="Hand-picked cars in Dhaka",
            alt="Hero Slide Test",
            is_active=True,
            sort_order=1,
        )

        # Home sections
        for k in [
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
        ]:
            HomeSection.objects.get_or_create(key=k, defaults={"is_active": True})

        # Service
        self.service = Service.objects.create(
            title="Pre-Order from Japan",
            slug="pre-order-japan",
            summary="Direct auction import support.",
            body="Detailed body about Japanese car auction import.",
            is_active=True,
        )

        # Legal pages
        self.privacy_page = Page.objects.create(
            title="Privacy Policy",
            slug="privacy",
            body="Privacy content text.",
            is_published=True,
        )
        self.terms_page = Page.objects.create(
            title="Terms of Service",
            slug="terms",
            body="Terms content text.",
            is_published=True,
        )

        # Blog post
        self.blog_cat = Category.objects.create(
            name="Buying Guides", slug="buying-guides"
        )
        self.blog_post = Post.objects.create(
            title="Japanese Auction Guide",
            slug="japanese-auction-guide",
            excerpt="How to read auction sheets.",
            body="Comprehensive body of auction guide.",
            category=self.blog_cat,
            is_published=True,
        )

    def test_home_page(self):
        resp = self.client.get(reverse("core:home"))
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert "Sinha Motors" in content
        assert "Drive Your Next Chapter" in content
        assert "Quick Search" in content or "Search Cars" in content
        assert "Toyota" in content
        assert "Prado" in content
        assert "wa.me/8801711104469" in content

    def test_inventory_list_full(self):
        resp = self.client.get(reverse("inventory:inventory"))
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert "Showroom Inventory" in content
        assert "Prado" in content
        assert "৳ 1,25,00,000" in content

    def test_inventory_list_htmx(self):
        resp = self.client.get(
            reverse("inventory:inventory"), headers={"HX-Request": "true"}
        )
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        # Should render partial results component
        assert "inventory-results" in content
        assert "Vehicle" in content
        assert "Prado" in content

    def test_inventory_filtering(self):
        resp = self.client.get(reverse("inventory:inventory") + "?brand=toyota")
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert "Prado" in content

        # Non-existent brand should show empty state
        resp_empty = self.client.get(reverse("inventory:inventory") + "?brand=ferrari")
        assert resp_empty.status_code == 200
        content_empty = resp_empty.content.decode("utf-8")
        assert "Can’t Find What You’re Looking For?" in content_empty

    def test_car_detail_page(self):
        url = reverse("inventory:car_detail", kwargs={"slug": self.car.slug})
        resp = self.client.get(url)
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert self.car.title in content
        assert "৳ 1,25,00,000" in content
        assert "Technical Specifications" in content
        assert "Car Loan & EMI Estimator" in content
        assert "Inquire on WhatsApp" in content

        # Check view count increment
        self.car.refresh_from_db()
        assert self.car.view_count >= 1

    def test_brand_landing_page(self):
        url = reverse("brand_detail", kwargs={"slug": self.brand.slug})
        resp = self.client.get(url)
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert "Toyota Cars in Bangladesh" in content
        assert "Prado" in content

    def test_body_type_landing_page(self):
        url = reverse(
            "inventory:body_type_detail", kwargs={"slug": self.body_type.slug}
        )
        resp = self.client.get(url)
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert "SUV Cars in Bangladesh" in content
        assert "Prado" in content

    def test_about_page(self):
        resp = self.client.get(reverse("core:about"))
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert "About Us" in content
        assert "Hand-Picked Cars" in content

    def test_services_pages(self):
        resp_list = self.client.get(reverse("cms:service_list"))
        assert resp_list.status_code == 200
        assert "Pre-Order from Japan" in resp_list.content.decode("utf-8")

        resp_detail = self.client.get(
            reverse("cms:service_detail", kwargs={"slug": self.service.slug})
        )
        assert resp_detail.status_code == 200
        assert "Pre-Order from Japan" in resp_detail.content.decode("utf-8")

    def test_contact_page(self):
        resp = self.client.get(reverse("core:contact"))
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert "Contact Us" in content
        assert "+880 1711-104469" in content

    def test_sell_your_car_page(self):
        resp = self.client.get(reverse("core:sell_your_car"))
        assert resp.status_code == 200
        assert "Sell or Trade-In Your Vehicle" in resp.content.decode("utf-8")

        # Test redirect /sell/ -> /sell-your-car/
        resp_redirect = self.client.get("/sell/")
        assert resp_redirect.status_code == 301

    def test_legal_pages(self):
        resp_privacy = self.client.get("/privacy/")
        assert resp_privacy.status_code == 200
        assert "Privacy Policy" in resp_privacy.content.decode("utf-8")

        resp_terms = self.client.get("/terms/")
        assert resp_terms.status_code == 200
        assert "Terms of Service" in resp_terms.content.decode("utf-8")

    def test_blog_pages(self):
        resp_list = self.client.get(reverse("blog:post_list"))
        assert resp_list.status_code == 200
        assert "Japanese Auction Guide" in resp_list.content.decode("utf-8")

        resp_detail = self.client.get(
            reverse("blog:post_detail", kwargs={"slug": self.blog_post.slug})
        )
        assert resp_detail.status_code == 200
        assert "Japanese Auction Guide" in resp_detail.content.decode("utf-8")

    def test_custom_404_page(self):
        resp = self.client.get("/non-existent-showroom-url-404/")
        assert resp.status_code == 404
        content = resp.content.decode("utf-8")
        assert "404" in content

    def test_browse_by_brand_with_uploaded_logo(self):
        from django.contrib.admin.sites import site
        from django.core.files.uploadedfile import SimpleUploadedFile

        # Brand with logo uploaded
        logo_file = SimpleUploadedFile(
            "honda_logo.svg",
            b'<svg xmlns="http://www.w3.org/2000/svg"><path d="M0 0"/></svg>',
            content_type="image/svg+xml",
        )
        honda = Brand.objects.create(
            name="Honda Test",
            slug="honda-test",
            logo=logo_file,
            is_featured=True,
            sort_order=1,
        )

        resp = self.client.get(reverse("core:home"))
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert "Browse by Brand" in content
        assert "Honda Test" in content
        assert honda.logo.url in content

        # BrandAdmin previews
        admin_instance = BrandAdmin(Brand, site)
        preview_html = admin_instance.logo_preview(honda)
        assert honda.logo.url in preview_html
        assert "<img" in preview_html

        large_preview_html = admin_instance.logo_preview_large(honda)
        assert honda.logo.url in large_preview_html

        # Brand without logo
        admin_preview_no_logo = admin_instance.logo_preview(self.brand)
        assert "No logo" in admin_preview_no_logo

        # Clean up uploaded test logo
        if honda.logo:
            honda.logo.delete()
        honda.delete()
