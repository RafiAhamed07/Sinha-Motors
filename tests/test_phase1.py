import io
from decimal import Decimal

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.template import Context, Template
from django.test import RequestFactory
from PIL import Image

from apps.blog.models import Category, Post
from apps.cms.models import HeroSlide, HomeSection, Service, ValueProp
from apps.core.dashboard import dashboard_callback
from apps.core.services.image_pipeline import (
    process_image_file,
)
from apps.inventory.models import (
    BodyType,
    Brand,
    Car,
    CarImage,
    CarSpec,
    Feature,
)
from apps.leads.models import Lead, SellCarPhoto
from apps.seo.models import Redirect
from tests.factories import (
    BodyTypeFactory,
    BrandFactory,
    CarFactory,
    CarModelFactory,
    LeadFactory,
)

User = get_user_model()


@pytest.fixture
def sample_image_file():
    """Create an in-memory sample JPEG image for testing."""
    img = Image.new("RGB", (1200, 800), color=(200, 30, 40))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=90)
    buf.seek(0)
    return SimpleUploadedFile(
        "test_vehicle.jpg", buf.getvalue(), content_type="image/jpeg"
    )


@pytest.mark.django_db
class TestInventoryModels:
    def test_brand_carmodel_bodytype_feature_creation(self):
        brand = BrandFactory(name="Toyota")
        model = CarModelFactory(brand=brand, name="Prado")
        body = BodyTypeFactory(name="SUV")
        feature = Feature.objects.create(name="Sunroof", group="comfort")

        assert str(brand) == "Toyota"
        assert str(model) == "Toyota Prado"
        assert str(body) == "SUV"
        assert "Sunroof" in str(feature)

    def test_car_auto_title_slug_and_cover(self, sample_image_file):
        brand = BrandFactory(name="Toyota")
        model = CarModelFactory(brand=brand, name="Allion")
        body = BodyTypeFactory(name="Sedan")

        car = Car.objects.create(
            brand=brand,
            model=model,
            trim="A15 G-Plus",
            year=2019,
            body_type=body,
            price_bdt=Decimal("2850000.00"),
            original_price_bdt=Decimal("3000000.00"),
        )

        assert car.title == "2019 Toyota Allion A15 G-Plus"
        assert car.slug.startswith("2019-toyota-allion")
        assert car.is_discounted is True
        assert car.discount_percent == 5

        # Images and cover
        img1 = CarImage.objects.create(
            car=car, image=sample_image_file, is_cover=False, sort_order=0
        )
        img2 = CarImage.objects.create(
            car=car, image=sample_image_file, is_cover=True, sort_order=1
        )

        assert car.cover_image == img2

        # Setting another image as cover unsets the previous
        img1.is_cover = True
        img1.save()
        img2.refresh_from_db()
        assert img2.is_cover is False
        assert car.cover_image == img1

    def test_car_spec_creation(self):
        car = CarFactory()
        spec = CarSpec.objects.create(
            car=car, group="Engine", label="Displacement", value="2487 cc"
        )
        assert "Engine: Displacement = 2487 cc" in str(spec)


@pytest.mark.django_db
class TestCMSModels:
    def test_hero_slide_pipeline_and_defaults(self, sample_image_file):
        slide = HeroSlide.objects.create(
            image=sample_image_file,
            headline="Drive Your Next Chapter",
            sort_order=1,
        )
        assert str(slide) == "Drive Your Next Chapter"
        assert slide.width is not None
        assert slide.height is not None
        assert slide.placeholder.startswith("#")

    def test_home_section_and_value_prop(self):
        section = HomeSection.objects.create(
            key="hero",
            title="Hero Slideshow",
            sort_order=0,
            is_active=True,
        )
        prop = ValueProp.objects.create(
            icon="shield-check",
            title="100% Genuine Documents",
            text="BRTA papers verified.",
        )
        assert "Hero Slideshow" in str(section)
        assert str(prop) == "100% Genuine Documents"


@pytest.mark.django_db
class TestLeadsAndCRM:
    def test_lead_creation_and_sell_car(self, sample_image_file):
        car = CarFactory()
        lead = Lead.objects.create(
            type="inquiry",
            name="Karim Ullah",
            phone="01711104469",
            email="karim@example.com",
            message="Is this unit available for test drive?",
            car=car,
            status="new",
        )
        photo = SellCarPhoto.objects.create(lead=lead, image=sample_image_file)

        assert "[Vehicle Inquiry]" in str(lead)
        assert "Karim Ullah" in str(lead)
        assert lead.photos.count() == 1
        assert "Lead" in str(photo)

        # Deleting car must NOT cascade-delete the lead (protecting lead history)
        car.delete()
        lead.refresh_from_db()
        assert lead.car is None


@pytest.mark.django_db
class TestBlogAndSEO:
    def test_blog_post_reading_time(self):
        cat = Category.objects.create(name="Buying Guides")
        # 450 words -> approx 3 min
        body_text = " ".join(["word"] * 450)
        post = Post.objects.create(
            title="Essential Reconditioned Car Guide",
            category=cat,
            body=body_text,
            is_published=True,
        )
        assert post.reading_time_minutes == 3
        assert post.slug == "essential-reconditioned-car-guide"

    def test_seo_redirect(self):
        redirect = Redirect.objects.create(
            old_path="/old-car-deal/",
            new_path="/cars/",
            is_permanent=True,
        )
        assert "/old-car-deal/ -> /cars/ (301)" in str(redirect)


class TestImagePipeline:
    def test_image_pipeline_processing(self, sample_image_file):
        meta = process_image_file(
            sample_image_file, target_folder="test", slug_hint="test-unit"
        )
        assert meta["width"] == 1200
        assert meta["height"] == 800
        assert meta["placeholder"].startswith("#")
        assert "jpeg" in meta["renditions"]
        assert "webp" in meta["renditions"]
        # Breakpoint widths generated up to 1080 and 1200
        assert "480" in meta["renditions"]["jpeg"]
        assert "768" in meta["renditions"]["jpeg"]

    def test_responsive_image_templatetag(self, sample_image_file):
        template = Template(
            "{% load image_tags %}"
            "{% responsive_image img alt='Luxury Sedan' css_class='rounded-lg' %}"
        )
        context = Context({"img": sample_image_file})
        rendered = template.render(context)

        assert "<picture" in rendered
        assert 'alt="Luxury Sedan"' in rendered
        assert 'class="w-full h-full object-cover' in rendered


@pytest.mark.django_db
class TestAdminDashboardAndUnfold:
    def test_admin_dashboard_callback(self):
        _car = CarFactory(is_published=True, status="available")
        _lead = LeadFactory(status="new", phone="01711104469")

        factory = RequestFactory()
        request = factory.get("/manage/")
        ctx = dashboard_callback(request, {})

        assert ctx["kpi_published_cars"] >= 1
        assert ctx["kpi_available_cars"] >= 1
        assert ctx["kpi_new_leads"] >= 1
        assert len(ctx["latest_leads"]) >= 1
        assert "wa.me" in ctx["latest_leads"][0].wa_url

    def test_admin_manage_index_view(self, client, admin_user):
        client.force_login(admin_user)
        response = client.get("/manage/")
        assert response.status_code == 200
        content = response.content.decode("utf-8")
        assert "Sinha Motors" in content
        assert "Showroom Dashboard" in content
        assert "Published Cars" in content
        assert "Available Units" in content

    def test_car_admin_actions(self, admin_user):
        from django.contrib.admin.sites import AdminSite
        from django.contrib.messages.storage.fallback import FallbackStorage

        from apps.inventory.admin import CarAdmin

        site = AdminSite()
        admin_instance = CarAdmin(Car, site)

        car = CarFactory(is_published=False, status="available")
        rf = RequestFactory()
        req = rf.post("/manage/inventory/car/")
        req.user = admin_user
        req.session = {}
        req._messages = FallbackStorage(req)

        # Make published
        admin_instance.make_published(req, Car.objects.filter(pk=car.pk))
        car.refresh_from_db()
        assert car.is_published is True

        # Mark sold
        admin_instance.mark_sold(req, Car.objects.filter(pk=car.pk))
        car.refresh_from_db()
        assert car.status == "sold"

        # Duplicate car
        admin_instance.duplicate_cars(req, Car.objects.filter(pk=car.pk))
        copies = Car.objects.filter(title__contains="(Copy)")
        assert copies.exists()


@pytest.mark.django_db
class TestRolesAndPermissions:
    def test_setup_groups_command(self):
        call_command("setup_groups")

        manager = Group.objects.get(name="Manager")
        sales = Group.objects.get(name="Sales")

        assert manager.permissions.count() > 50
        assert sales.permissions.count() >= 10

        # Manager has car change permission
        manager_codenames = set(manager.permissions.values_list("codename", flat=True))
        assert "change_car" in manager_codenames
        assert "change_lead" in manager_codenames
        # Manager does not have user creation permission
        assert "add_user" not in manager_codenames

        # Sales has limited permissions
        sales_codenames = set(sales.permissions.values_list("codename", flat=True))
        assert "change_car" in sales_codenames
        assert "change_lead" in sales_codenames
        assert "delete_post" not in sales_codenames


@pytest.mark.django_db
class TestManagementCommands:
    def test_seed_site_command(self):
        call_command("seed_site")
        assert Brand.objects.count() >= 10
        assert BodyType.objects.count() >= 5
        assert Feature.objects.count() >= 10
        assert HomeSection.objects.count() >= 10
        assert Service.objects.count() >= 4

    def test_seed_demo_and_purge_demo_lifecycle(self):
        call_command("seed_demo_cars")
        demo_count = Car.objects.filter(is_demo=True).count()
        assert demo_count >= 6

        # Dry run purge does not delete
        call_command("purge_demo", "--dry-run")
        assert Car.objects.filter(is_demo=True).count() == demo_count

        # Real purge removes demo cars
        call_command("purge_demo")
        assert Car.objects.filter(is_demo=True).count() == 0
