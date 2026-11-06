import factory
from django.utils.text import slugify

from apps.blog.models import Category, Post
from apps.cms.models import HeroSlide
from apps.core.models import Page
from apps.inventory.models import BodyType, Brand, Car, CarImage, CarModel
from apps.leads.models import Lead
from apps.seo.models import Redirect


class BrandFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Brand
        django_get_or_create = ("name",)

    name = factory.Sequence(lambda n: f"Brand {n}")
    slug = factory.LazyAttribute(lambda o: slugify(o.name))


class CarModelFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CarModel
        django_get_or_create = ("brand", "name")

    brand = factory.SubFactory(BrandFactory)
    name = factory.Sequence(lambda n: f"Model {n}")
    slug = factory.LazyAttribute(lambda o: slugify(o.name))


class BodyTypeFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = BodyType
        django_get_or_create = ("name",)

    name = factory.Sequence(lambda n: f"BodyType {n}")
    slug = factory.LazyAttribute(lambda o: slugify(o.name))


class CarFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Car

    brand = factory.SubFactory(BrandFactory)
    model = factory.SubFactory(CarModelFactory, brand=factory.SelfAttribute("..brand"))
    trim = "Deluxe Edition"
    year = 2022
    body_type = factory.SubFactory(BodyTypeFactory)
    price_bdt = 5000000.00
    condition = "reconditioned"
    status = "available"
    is_published = True


class CarImageFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = CarImage

    car = factory.SubFactory(CarFactory)
    image = factory.django.ImageField(color="red", width=800, height=600)
    alt = "Test photo"
    is_cover = False
    sort_order = factory.Sequence(lambda n: n)


class HeroSlideFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = HeroSlide

    image = factory.django.ImageField(color="blue", width=1920, height=1080)
    alt = "Hero test slide"
    headline = "Drive Your Next Chapter"
    is_active = True
    sort_order = factory.Sequence(lambda n: n)


class LeadFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Lead

    name = "Test Buyer"
    phone = "01711104469"
    email = "buyer@example.com"
    type = "inquiry"
    status = "new"


class PageFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Page
        django_get_or_create = ("slug",)

    title = "Test Page"
    slug = "test-page"
    body = "<p>Test page body</p>"
    is_published = True


class CategoryFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Category
        django_get_or_create = ("slug",)

    name = "Guides"
    slug = "guides"


class PostFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Post
        django_get_or_create = ("slug",)

    title = "Test Blog Post"
    slug = "test-blog-post"
    excerpt = "Short excerpt"
    body = "Longer article body with enough content for testing."
    category = factory.SubFactory(CategoryFactory)
    is_published = True


class RedirectFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Redirect
        django_get_or_create = ("old_path",)

    old_path = "/old-url/"
    new_path = "/new-url/"
    is_permanent = True
