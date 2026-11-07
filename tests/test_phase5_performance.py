import gzip
from pathlib import Path

import pytest
from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client
from django.urls import reverse
from django.utils import timezone

from apps.cms.models import HeroSlide, HomeSection
from apps.core.cache_utils import (
    bump_cache_version,
    get_cache_version,
)
from apps.core.models import SiteSettings
from apps.inventory.models import BodyType, Brand, Car, CarImage, CarModel

User = get_user_model()


@pytest.fixture
def sample_inventory_db(db):
    """Seed test database with brands, body types, and multiple cars with images."""
    cache.clear()
    SiteSettings.get_solo()
    brand = Brand.objects.create(name="Toyota", slug="toyota", is_featured=True)
    carmodel = CarModel.objects.create(brand=brand, name="Prado")
    body_type = BodyType.objects.create(name="SUV", slug="suv")

    cars = []
    for i in range(10):
        car = Car.objects.create(
            title=f"202{i} Toyota Prado TX {i}",
            slug=f"202{i}-toyota-prado-tx-{i}",
            brand=brand,
            model=carmodel,
            body_type=body_type,
            year=2020 + i,
            price_bdt=15000000 + (i * 500000),
            condition="reconditioned",
            status="available",
            is_published=True,
            is_featured=(i < 3),
            published_at=timezone.now(),
        )
        # Create 3 images per car
        for j in range(3):
            CarImage.objects.create(
                car=car,
                image=f"cars/sample_{i}_{j}.jpg",
                alt=f"Sample car {i} image {j}",
                sort_order=j,
                is_cover=(j == 0),
            )
        cars.append(car)

    HeroSlide.objects.create(
        headline="Drive Your Ambition",
        subheadline="Finest selection of cars in Dhaka",
        is_active=True,
        sort_order=1,
    )

    HomeSection.objects.create(key="hero", is_active=True, sort_order=1)
    HomeSection.objects.create(key="featured", is_active=True, sort_order=2)
    HomeSection.objects.create(key="brands", is_active=True, sort_order=3)

    return {"brand": brand, "cars": cars, "body_type": body_type}


@pytest.mark.django_db
class TestNPlusOneQueries:
    """Verify database query counts remain O(1) regardless of number of cars/images."""

    def test_inventory_query_efficiency(self, client: Client, sample_inventory_db):
        cache.clear()
        # Query count on /cars/ must not scale with the 10 cars & 30 images
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        with CaptureQueriesContext(connection) as queries:
            resp = client.get(reverse("inventory:inventory"))
            assert resp.status_code == 200

        # Query count must be strictly bounded (< 15 queries)
        assert len(queries) < 15, f"Too many queries on inventory: {len(queries)}"

    def test_home_page_query_efficiency(self, client: Client, sample_inventory_db):
        cache.clear()
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        with CaptureQueriesContext(connection) as queries:
            resp = client.get(reverse("core:home"))
            assert resp.status_code == 200

        # Home page with all CMS blocks & featured cars must be under 20 queries
        assert len(queries) < 20, f"Too many queries on home page: {len(queries)}"

    def test_car_detail_query_efficiency(self, client: Client, sample_inventory_db):
        cache.clear()
        car = sample_inventory_db["cars"][0]
        from django.db import connection
        from django.test.utils import CaptureQueriesContext

        with CaptureQueriesContext(connection) as queries:
            resp = client.get(car.get_absolute_url())
            assert resp.status_code == 200

        # Detail page must be under 15 queries
        assert len(queries) < 15, f"Too many queries on car detail: {len(queries)}"


@pytest.mark.django_db
class TestCachingAndInvalidationSignals:
    """Verify cache storage, versioning, and auto-invalidation on model save/delete."""

    def test_cache_version_bumps(self):
        v1 = get_cache_version()
        assert isinstance(v1, int)

        v2 = bump_cache_version()
        assert v2 >= v1

    def test_model_save_invalidates_cache(self, sample_inventory_db):
        v_before = get_cache_version()

        # Save an existing car
        car = sample_inventory_db["cars"][0]
        car.price_bdt = 17500000
        car.save()

        v_after = get_cache_version()
        assert v_after > v_before or v_after != v_before

    def test_cms_slide_save_invalidates_cache(self):
        v_before = get_cache_version()

        HeroSlide.objects.create(
            headline="New Showroom Arrival",
            is_active=True,
        )

        v_after = get_cache_version()
        assert v_after > v_before or v_after != v_before

    def test_page_caching_for_anonymous_visitors(
        self, client: Client, sample_inventory_db
    ):
        cache.clear()
        url = reverse("core:home")

        # First visit: generates and caches page
        resp1 = client.get(url)
        assert resp1.status_code == 200

        # Modify a car in DB without firing signals (via raw queryset update)
        Car.objects.filter(pk=sample_inventory_db["cars"][0].pk).update(
            title="Sneaky Updated Prado Title"
        )

        # Second visit: should be served from cache (still has old title)
        resp2 = client.get(url)
        assert resp2.status_code == 200
        assert b"Sneaky Updated Prado Title" not in resp2.content

        # Reload instance and save -> triggers signal and bumps version
        car = Car.objects.get(pk=sample_inventory_db["cars"][0].pk)
        car.save()

        # Third visit: cache was invalidated, new title appears!
        resp3 = client.get(url)
        assert resp3.status_code == 200
        assert b"Sneaky Updated Prado Title" in resp3.content


@pytest.mark.django_db
class TestConditionalGetAndETags:
    """Verify HTTP 304 Not Modified headers and ConditionalGetMiddleware."""

    def test_car_detail_etag_and_last_modified(
        self, client: Client, sample_inventory_db
    ):
        car = sample_inventory_db["cars"][0]
        resp = client.get(car.get_absolute_url())
        assert resp.status_code == 200

        etag = resp.headers.get("ETag")
        last_modified = resp.headers.get("Last-Modified")

        assert etag is not None
        assert last_modified is not None

        # Send conditional GET with If-None-Match
        conditional_resp = client.get(
            car.get_absolute_url(),
            HTTP_IF_NONE_MATCH=etag,
        )
        assert conditional_resp.status_code == 304


class TestFrontendBudgetsAndAssets:
    """Verify bundle size budgets, font fallbacks, view transitions, and a11y assets."""

    def test_js_bundle_gzip_budget(self):
        """All vendor and app JS files combined must be <= 90 KB gzip."""
        js_files = [
            Path("static/vendor/htmx.min.js"),
            Path("static/vendor/alpine.min.js"),
            Path("static/vendor/embla-carousel.umd.js"),
            Path("static/js/app.js"),
            Path("static/js/analytics.js"),
        ]

        total_gzip = 0
        for f in js_files:
            assert f.exists(), f"Missing required JS file: {f}"
            content = f.read_bytes()
            compressed = gzip.compress(content)
            total_gzip += len(compressed)

        # Target: <= 90 KB (92,160 bytes)
        assert (
            total_gzip <= 92160
        ), f"Total JS gzip {total_gzip} bytes exceeds 90 KB budget"

    def test_css_bundle_gzip_budget(self):
        """Compiled Tailwind CSS must be <= 35 KB gzip."""
        css_file = Path("static/css/dist/styles.css")
        assert css_file.exists(), "Compiled styles.css missing"
        compressed = gzip.compress(css_file.read_bytes())
        # Target: <= 35 KB (35,840 bytes)
        assert (
            len(compressed) <= 35840
        ), f"CSS gzip {len(compressed)} bytes exceeds 35 KB budget"

    def test_fonts_budget(self):
        """Fonts <= 4 files, <= 80 KB total."""
        font_dir = Path("static/fonts")
        fonts = list(font_dir.glob("*.woff2"))
        assert len(fonts) <= 4, f"More than 4 font files: {len(fonts)}"
        total_size = sum(f.stat().st_size for f in fonts)
        assert (
            total_size <= 81920
        ), f"Fonts total size {total_size} bytes exceeds 80 KB budget"

    def test_font_fallback_and_motion_rules_in_css(self):
        """Styles must include font fallbacks to prevent CLS, and reduced motion styles."""
        css_content = Path("static/css/dist/styles.css").read_text(
            encoding="utf-8", errors="ignore"
        )
        assert "Playfair Display Fallback" in css_content
        assert "Manrope Fallback" in css_content
        assert "prefers-reduced-motion" in css_content
        assert "view-transition" in css_content

    def test_base_template_performance_markers(self, client: Client, db):
        """base.html must have view-transition meta, preloaded fonts, defer on scripts."""
        resp = client.get(reverse("core:home"))
        assert resp.status_code == 200
        content = resp.content.decode("utf-8")

        assert 'name="view-transition"' in content
        assert 'rel="preload"' in content
        assert "manrope-latin.woff2" in content
        assert "playfair-display-latin.woff2" in content
        assert 'src="/static/js/app.js"' in content

    def test_inventory_full_page_vs_htmx_partial(
        self, client: Client, sample_inventory_db
    ):
        """Inventory must return full page for navigation, and partial only for targeted filter swaps."""
        # 1. Standard navigation to /cars/ must return the full page with header and filters
        nav_resp = client.get(reverse("inventory:inventory"))
        assert nav_resp.status_code == 200
        assert b"Filter & Search Vehicles" in nav_resp.content
        assert b"<header" in nav_resp.content

        # 2. HTMX filter swap targetting #inventory-results must return only partial
        filter_resp = client.get(
            reverse("inventory:inventory"),
            HTTP_HX_REQUEST="true",
            HTTP_HX_TARGET="inventory-results",
        )
        assert filter_resp.status_code == 200
        assert b'id="inventory-results"' in filter_resp.content
        assert b"<header" not in filter_resp.content

        # 3. Boosted or general navigation with HX-Request must still return full page
        boost_resp = client.get(
            reverse("inventory:inventory"),
            HTTP_HX_REQUEST="true",
            HTTP_HX_BOOSTED="true",
        )
        assert boost_resp.status_code == 200
        assert b"<header" in boost_resp.content
