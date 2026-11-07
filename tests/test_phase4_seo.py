from decimal import Decimal

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import Client
from django.urls import reverse

from apps.blog.models import Category, Post
from apps.cms.models import FAQ, Service
from apps.core.models import Page, SiteSettings
from apps.inventory.models import BodyType, Brand, Car, CarImage, CarModel
from apps.seo.models import Redirect


@pytest.mark.django_db
class TestSEOMixinAndBuilders:
    """Test auto-default title/description builders and SEOMixin behavior."""

    @pytest.fixture(autouse=True)
    def setup_data(self):
        self.brand = Brand.objects.create(name="Toyota", slug="toyota")
        self.model = CarModel.objects.create(
            brand=self.brand, name="Allion", slug="allion"
        )
        self.body_type = BodyType.objects.create(name="Sedan", slug="sedan")
        self.car = Car.objects.create(
            brand=self.brand,
            model=self.model,
            body_type=self.body_type,
            trim="A15",
            year=2020,
            price_bdt=Decimal("2850000"),
            mileage_km=35000,
            condition="reconditioned",
            fuel="octane",
            transmission="automatic",
            is_published=True,
        )

    def test_car_meta_title_and_description_auto_defaults(self):
        # Auto-built on save
        assert "2020 Toyota Allion A15 for Sale" in self.car.get_meta_title()
        assert "৳2,850,000" in self.car.get_meta_title()
        assert "Sinha Motors" in self.car.get_meta_title()

        desc = self.car.get_meta_description()
        assert "2020 Toyota Allion" in desc
        assert "35,000 km" in desc
        assert "Sinha Motors" in desc

    def test_car_meta_title_manual_override(self):
        self.car.meta_title = "Special Custom Title | Sinha Motors"
        self.car.meta_description = "Custom description manually curated by admin."
        self.car.save()

        assert self.car.get_meta_title() == "Special Custom Title | Sinha Motors"
        assert (
            self.car.get_meta_description()
            == "Custom description manually curated by admin."
        )

    def test_brand_meta_title_and_description(self):
        assert (
            self.brand.get_meta_title()
            == "Toyota Cars for Sale in Bangladesh | Sinha Motors"
        )
        assert "Toyota" in self.brand.get_meta_description()
        assert "Sinha Motors" in self.brand.get_meta_description()

    def test_body_type_meta_title_and_description(self):
        assert (
            self.body_type.get_meta_title()
            == "Sedan Cars for Sale in Dhaka | Sinha Motors"
        )
        assert "Sedan" in self.body_type.get_meta_description()

    def test_service_meta_title_and_description(self):
        service = Service.objects.create(
            title="Japanese Auction Pre-Order",
            summary="Direct bidding on USS and TAA auctions.",
        )
        assert (
            service.get_meta_title()
            == "Japanese Auction Pre-Order in Dhaka | Sinha Motors"
        )
        assert (
            service.get_meta_description() == "Direct bidding on USS and TAA auctions."
        )

    def test_post_meta_title_and_description(self):
        post = Post.objects.create(
            title="Car Inspection Guide",
            excerpt="How to inspect Japanese cars before purchase.",
            body="Detailed text content...",
        )
        assert post.get_meta_title() == "Car Inspection Guide | Sinha Motors Blog"
        assert (
            post.get_meta_description()
            == "How to inspect Japanese cars before purchase."
        )

    def test_page_meta_title_and_description(self):
        page = Page.objects.create(
            title="Terms of Service",
            slug="terms-of-service",
            body="These are the terms and conditions for Sinha Motors customers.",
        )
        assert page.get_meta_title() == "Terms of Service | Sinha Motors"
        assert "terms and conditions" in page.get_meta_description()


@pytest.mark.django_db
class TestOnPageSEOMetaAndCanonical:
    """Test rendered meta tags, canonical links, hreflang, and robots in public HTML."""

    @pytest.fixture(autouse=True)
    def setup_data(self):
        self.client = Client()
        self.settings = SiteSettings.get_solo()
        self.settings.google_site_verification = "google-verify-code-xyz"
        self.settings.bing_verification = "bing-verify-code-abc"
        self.settings.save()

        self.brand = Brand.objects.create(name="Honda", slug="honda")
        self.model = CarModel.objects.create(
            brand=self.brand, name="Vezel", slug="vezel"
        )
        self.body_type = BodyType.objects.create(name="SUV", slug="suv")
        self.car = Car.objects.create(
            brand=self.brand,
            model=self.model,
            body_type=self.body_type,
            year=2021,
            price_bdt=Decimal("3400000"),
            mileage_km=21000,
            is_published=True,
        )

    def test_hreflang_tags_present_on_all_pages(self):
        resp = self.client.get(reverse("core:home"))
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert 'hreflang="en-BD"' in content
        assert 'hreflang="x-default"' in content

    def test_verification_meta_tags(self):
        resp = self.client.get(reverse("core:home"))
        content = resp.content.decode("utf-8")
        assert (
            'name="google-site-verification" content="google-verify-code-xyz"'
            in content
        )
        assert 'name="msvalidate.01" content="bing-verify-code-abc"' in content

    def test_inventory_canonical_strips_filter_parameters(self):
        # Query with filters should canonicalize to /cars/
        resp = self.client.get(
            reverse("inventory:inventory") + "?brand=honda&sort=price_asc"
        )
        content = resp.content.decode("utf-8")
        assert '<link rel="canonical" href="http://testserver/cars/">' in content

    def test_inventory_canonical_preserves_page_number(self):
        # Query with page=2 should self-canonicalize with page=2
        resp = self.client.get(reverse("inventory:inventory") + "?brand=honda&page=2")
        content = resp.content.decode("utf-8")
        assert '<link rel="canonical" href="http://testserver/cars/?page=2">' in content

    def test_car_detail_meta_and_og_tags(self):
        resp = self.client.get(self.car.get_absolute_url())
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")
        assert self.car.get_meta_title() in content
        assert (
            f'<link rel="canonical" href="http://testserver{self.car.get_absolute_url()}">'
            in content
        )
        assert '<meta property="og:type" content="website">' in content
        assert '<meta name="twitter:card" content="summary_large_image">' in content

    def test_noindex_tag_when_flagged(self):
        self.car.noindex = True
        self.car.save()

        resp = self.client.get(self.car.get_absolute_url())
        content = resp.content.decode("utf-8")
        assert '<meta name="robots" content="noindex, follow">' in content

    def test_canonical_override_takes_precedence(self):
        self.car.canonical_override = "https://sinhamotors.com/custom-canonical-car/"
        self.car.save()

        resp = self.client.get(self.car.get_absolute_url())
        content = resp.content.decode("utf-8")
        assert (
            '<link rel="canonical" href="https://sinhamotors.com/custom-canonical-car/">'
            in content
        )


@pytest.mark.django_db
class TestStructuredDataJSONLD:
    """Test JSON-LD schema generation and validation."""

    @pytest.fixture(autouse=True)
    def setup_data(self):
        self.client = Client()
        self.brand = Brand.objects.create(name="Nissan", slug="nissan")
        self.model = CarModel.objects.create(
            brand=self.brand, name="X-Trail", slug="x-trail"
        )
        self.body_type = BodyType.objects.create(name="Crossover", slug="crossover")
        self.car = Car.objects.create(
            brand=self.brand,
            model=self.model,
            body_type=self.body_type,
            year=2019,
            price_bdt=Decimal("3800000"),
            mileage_km=42000,
            condition="reconditioned",
            fuel="hybrid",
            transmission="cvt",
            status="available",
            doors=5,
            seats=7,
            engine_cc=2000,
            is_published=True,
        )

    def test_autodealer_and_website_schema_on_home(self):
        resp = self.client.get(reverse("core:home"))
        content = resp.content.decode("utf-8")
        assert '"@type": "AutoDealer"' in content
        assert '"@type": "WebSite"' in content
        assert '"SearchAction"' in content
        assert "cars/?q={search_term_string}" in content
        assert "Baridhara" in content

    def test_vehicle_and_offer_schema_on_car_detail(self):
        resp = self.client.get(self.car.get_absolute_url())
        content = resp.content.decode("utf-8")

        assert '"@type": "Vehicle"' in content
        assert '"@type": "Offer"' in content
        assert '"priceCurrency": "BDT"' in content
        assert '"price": "3800000"' in content
        assert '"https://schema.org/InStock"' in content
        assert '"mileageFromOdometer"' in content
        assert '"engineDisplacement": "2000 cc"' in content
        assert '"BreadcrumbList"' in content

    def test_itemlist_schema_on_inventory(self):
        resp = self.client.get(reverse("inventory:inventory"))
        content = resp.content.decode("utf-8")
        assert '"@type": "ItemList"' in content
        assert '"Cars for Sale"' in content

    def test_faq_schema_on_sell_car_page(self):
        FAQ.objects.create(
            question="How quickly do I get paid for my car?",
            answer="Payment is transferred instantly to your bank account upon inspection.",
            scope="sell",
            sort_order=1,
        )
        resp = self.client.get(reverse("core:sell_your_car"))
        content = resp.content.decode("utf-8")
        assert '"@type": "FAQPage"' in content
        assert "How quickly do I get paid for my car?" in content

    def test_article_schema_on_blog_detail(self):
        category = Category.objects.create(name="Advice", slug="advice")
        post = Post.objects.create(
            title="Essential Car Maintenance in Dhaka",
            slug="essential-car-maintenance-in-dhaka",
            excerpt="Top maintenance practices for Bangladesh driving conditions.",
            body="Full body article text...",
            category=category,
            is_published=True,
        )
        resp = self.client.get(post.get_absolute_url())
        content = resp.content.decode("utf-8")
        assert '"@type": "Article"' in content
        assert "Essential Car Maintenance in Dhaka" in content
        assert '"@type": "BreadcrumbList"' in content


@pytest.mark.django_db
class TestSitemapAndRobotsTxt:
    """Test dynamic robots.txt and sitemap.xml with Google image entries."""

    @pytest.fixture(autouse=True)
    def setup_data(self):
        self.client = Client()
        self.brand = Brand.objects.create(name="Mitsubishi", slug="mitsubishi")
        self.model = CarModel.objects.create(
            brand=self.brand, name="Outlander", slug="outlander"
        )
        self.body_type = BodyType.objects.create(
            name="Crossover SUV", slug="crossover-suv"
        )
        self.car = Car.objects.create(
            brand=self.brand,
            model=self.model,
            body_type=self.body_type,
            year=2020,
            price_bdt=Decimal("4100000"),
            mileage_km=28000,
            is_published=True,
        )
        # Upload a dummy car image
        dummy_img = SimpleUploadedFile(
            "outlander_front.jpg", b"fakeimagecontent", content_type="image/jpeg"
        )
        self.car_img = CarImage.objects.create(
            car=self.car,
            image=dummy_img,
            alt="Mitsubishi Outlander Front Angle",
            is_cover=True,
        )

    def test_robots_txt_rules_and_sitemap_link(self):
        resp = self.client.get("/robots.txt")
        assert resp.status_code == 200
        assert "text/plain" in resp["Content-Type"]
        content = resp.content.decode("utf-8")
        assert "Disallow: /manage/" in content
        assert "Disallow: /*?*q=" in content
        assert "Disallow: /leads/" in content
        assert "Sitemap: http://testserver/sitemap.xml" in content

    def test_robots_txt_maintenance_mode(self):
        settings = SiteSettings.get_solo()
        settings.maintenance_mode = True
        settings.save()

        resp = self.client.get("/robots.txt")
        content = resp.content.decode("utf-8")
        assert "Disallow: /" in content

    def test_sitemap_xml_contains_urls_and_image_tags(self):
        resp = self.client.get("/sitemap.xml")
        assert resp.status_code == 200
        assert "application/xml" in resp["Content-Type"]
        content = resp.content.decode("utf-8")

        assert 'xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"' in content
        assert (
            'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1"' in content
        )

        # Check static URLs
        assert "<loc>http://testserver/</loc>" in content
        assert "<loc>http://testserver/cars/</loc>" in content

        # Check car URL and image entries
        assert f"<loc>http://testserver{self.car.get_absolute_url()}</loc>" in content
        assert "<image:image>" in content
        assert "<image:loc>" in content
        assert "Mitsubishi Outlander Front Angle" in content


@pytest.mark.django_db
class TestRedirectMiddleware:
    """Test 301 and 302 URL redirects and loop protection."""

    @pytest.fixture(autouse=True)
    def setup_data(self):
        self.client = Client()

    def test_permanent_301_redirect(self):
        Redirect.objects.create(
            old_path="/old-toyota-allion/",
            new_path="/cars/",
            is_permanent=True,
        )
        resp = self.client.get("/old-toyota-allion/")
        assert resp.status_code == 301
        assert resp["Location"] == "/cars/"

    def test_temporary_302_redirect(self):
        Redirect.objects.create(
            old_path="/temporary-campaign/",
            new_path="/contact/",
            is_permanent=False,
        )
        resp = self.client.get("/temporary-campaign/")
        assert resp.status_code == 302
        assert resp["Location"] == "/contact/"

    def test_redirect_preserves_query_string(self):
        Redirect.objects.create(
            old_path="/old-promo/",
            new_path="/leads/sell-car/",
            is_permanent=True,
        )
        resp = self.client.get("/old-promo/?utm_source=facebook&utm_campaign=spring")
        assert resp.status_code == 301
        assert (
            resp["Location"]
            == "/leads/sell-car/?utm_source=facebook&utm_campaign=spring"
        )

    def test_redirect_avoids_loop_if_paths_match(self):
        Redirect.objects.create(
            old_path="/cars/",
            new_path="/cars/",
            is_permanent=True,
        )
        resp = self.client.get("/cars/")
        assert resp.status_code == 200  # Served normally, not in infinite loop


@pytest.mark.django_db
class TestAnalyticsAndSeedDrafts:
    """Test analytics toggles and blog draft management command."""

    def test_analytics_snippets_toggled_by_sitesettings(self):
        client = Client()
        settings = SiteSettings.get_solo()
        settings.enable_analytics = False
        settings.ga4_id = "G-12345678"
        settings.gtm_id = "GTM-ABCDEF"
        settings.meta_pixel_id = "987654321"
        settings.save()

        # When disabled, no snippets
        resp = client.get(reverse("core:home"))
        content = resp.content.decode("utf-8")
        assert "G-12345678" not in content
        assert "GTM-ABCDEF" not in content
        assert "987654321" not in content

        # When enabled, all configured snippets render
        settings.enable_analytics = True
        settings.save()

        resp = client.get(reverse("core:home"))
        content = resp.content.decode("utf-8")
        assert "G-12345678" in content
        assert "GTM-ABCDEF" in content
        assert "987654321" in content
        assert "analytics.js" in content

    def test_seed_blog_drafts_command(self):
        call_command("seed_blog_drafts")

        posts = Post.objects.all()
        assert posts.count() >= 6

        # Crucial acceptance check: all seeded articles MUST be flagged as drafts!
        for post in posts:
            assert post.is_published is False, f"Post '{post.title}' must be a draft"

        titles = [p.title for p in posts]
        assert "How to buy a reconditioned car in Bangladesh" in titles
        assert "Understanding auction grades" in titles
        assert "Car registration & tax guide (BRTA)" in titles
        assert "Hybrid vs petrol: what suits Dhaka traffic" in titles
        assert "Pre-purchase inspection checklist" in titles
        assert "Car loan basics" in titles
