from pathlib import Path
from typing import Optional

from django.core.validators import FileExtensionValidator, MinValueValidator
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.core.models import SEOMixin, TimeStampedModel


class Brand(TimeStampedModel, SEOMixin):
    """Car manufacturer / brand (e.g. Toyota, Honda, Nissan, BMW)."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)
    logo = models.FileField(
        upload_to="brands/",
        blank=True,
        null=True,
        validators=[
            FileExtensionValidator(
                allowed_extensions=["png", "jpg", "jpeg", "webp", "svg", "avif"]
            )
        ],
        help_text="Brand emblem / vector badge (PNG, SVG, WebP, JPG).",
    )
    description = models.TextField(
        blank=True,
        help_text="Editorial description for brand landing page SEO.",
    )
    is_featured = models.BooleanField(
        default=False,
        help_text="Show in homepage brand strip.",
    )
    sort_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        verbose_name = "Brand"
        verbose_name_plural = "Brands"
        ordering = ["sort_order", "name"]

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("brand_detail", kwargs={"slug": self.slug})

    def build_default_meta_title(self) -> str:
        return f"{self.name} Cars for Sale in Bangladesh | Sinha Motors"[:70]

    def build_default_meta_description(self) -> str:
        from django.utils.html import strip_tags

        if self.description:
            clean = " ".join(strip_tags(self.description).split())
            if clean:
                return clean[:160]
        return f"Explore premium reconditioned and used {self.name} cars for sale in Bangladesh at Sinha Motors. Verified inspection, genuine auction sheets, and best deals."[
            :160
        ]

    def get_og_image_url(self) -> str | None:
        if self.og_image:
            return self.og_image.url
        if self.logo:
            return self.logo.url
        return None

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.meta_title:
            self.meta_title = self.build_default_meta_title()
        if not self.meta_description:
            self.meta_description = self.build_default_meta_description()
        if self.logo and not getattr(self, "_logo_optimized", False):
            try:
                from apps.inventory.services import optimize_brand_logo

                optimized = optimize_brand_logo(self.logo)
                if optimized is not self.logo:
                    base_name = Path(self.logo.name).name
                    self.logo.save(base_name, optimized, save=False)
                self._logo_optimized = True
            except Exception:
                pass
        super().save(*args, **kwargs)


class CarModel(TimeStampedModel):
    """Specific model under a brand (e.g. Premio, Prado, Vezel)."""

    brand = models.ForeignKey(
        Brand,
        on_delete=models.CASCADE,
        related_name="models",
    )
    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120)

    class Meta:
        verbose_name = "Car Model"
        verbose_name_plural = "Car Models"
        unique_together = [("brand", "name")]
        ordering = ["brand", "name"]

    def __str__(self) -> str:
        return f"{self.brand.name} {self.name}"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class BodyType(TimeStampedModel, SEOMixin):
    """Vehicle body category (e.g. Sedan, SUV, Microbus, Hatchback)."""

    name = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=80, unique=True)
    icon = models.CharField(
        max_length=50,
        default="car",
        help_text="Sprite icon name matching static SVG sprite.",
    )
    description = models.TextField(blank=True)
    sort_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        verbose_name = "Body Type"
        verbose_name_plural = "Body Types"
        ordering = ["sort_order", "name"]

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("inventory:body_type_detail", kwargs={"slug": self.slug})

    def build_default_meta_title(self) -> str:
        return f"{self.name} Cars for Sale in Dhaka | Sinha Motors"[:70]

    def build_default_meta_description(self) -> str:
        from django.utils.html import strip_tags

        if self.description:
            clean = " ".join(strip_tags(self.description).split())
            if clean:
                return clean[:160]
        return f"Browse quality {self.name} cars for sale in Dhaka, Bangladesh at Sinha Motors. Reliable, verified pre-owned & reconditioned vehicles."[
            :160
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        if not self.meta_title:
            self.meta_title = self.build_default_meta_title()
        if not self.meta_description:
            self.meta_description = self.build_default_meta_description()
        super().save(*args, **kwargs)


class Feature(TimeStampedModel):
    """Vehicle feature or specification tag (e.g. 360 Camera, Sunroof, Leather Seats)."""

    GROUP_CHOICES = [
        ("safety", "Safety & Driver Assist"),
        ("comfort", "Comfort & Convenience"),
        ("tech", "Audio & Technology"),
        ("exterior", "Exterior & Styling"),
        ("performance", "Performance & Suspension"),
    ]

    name = models.CharField(max_length=100)
    slug = models.SlugField(max_length=120, unique=True)
    group = models.CharField(
        max_length=30,
        choices=GROUP_CHOICES,
        default="comfort",
    )

    class Meta:
        verbose_name = "Feature"
        verbose_name_plural = "Features"
        ordering = ["group", "name"]

    def __str__(self) -> str:
        return f"{self.name} ({self.get_group_display()})"

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Car(TimeStampedModel, SEOMixin):
    """Showroom vehicle listing."""

    CONDITION_CHOICES = [
        ("reconditioned", "Reconditioned"),
        ("used", "Used / Pre-Owned"),
        ("new", "Brand New"),
    ]

    STATUS_CHOICES = [
        ("available", "Available"),
        ("reserved", "Reserved"),
        ("sold", "Sold"),
        ("coming_soon", "Coming Soon"),
    ]

    FUEL_CHOICES = [
        ("octane", "Octane"),
        ("hybrid", "Hybrid"),
        ("petrol", "Petrol"),
        ("diesel", "Diesel"),
        ("electric", "Electric"),
        ("cng", "CNG"),
        ("lpg", "LPG"),
    ]

    TRANSMISSION_CHOICES = [
        ("automatic", "Automatic"),
        ("cvt", "CVT"),
        ("manual", "Manual"),
        ("dct", "Dual-Clutch (DCT)"),
    ]

    DRIVE_CHOICES = [
        ("fwd", "Front-Wheel Drive (FWD)"),
        ("rwd", "Rear-Wheel Drive (RWD)"),
        ("awd", "All-Wheel Drive (AWD)"),
        ("4wd", "Four-Wheel Drive (4WD)"),
    ]

    # Identity
    title = models.CharField(
        max_length=200,
        blank=True,
        help_text="Vehicle display title. Auto-generated if empty (e.g. '2020 Toyota Prado TX').",
    )
    slug = models.SlugField(
        max_length=220,
        unique=True,
        blank=True,
        help_text="URL slug. Auto-generated from title if blank.",
    )
    brand = models.ForeignKey(
        Brand,
        on_delete=models.PROTECT,
        related_name="cars",
    )
    model = models.ForeignKey(
        CarModel,
        on_delete=models.PROTECT,
        related_name="cars",
    )
    trim = models.CharField(
        max_length=100,
        blank=True,
        help_text="Package or edition (e.g. TX L-Package, G-Package, RS, Sport).",
    )
    year = models.PositiveIntegerField(
        validators=[MinValueValidator(1980)],
        help_text="Model manufacturing year.",
    )
    body_type = models.ForeignKey(
        BodyType,
        on_delete=models.PROTECT,
        related_name="cars",
    )

    # Commercial
    price_bdt = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Asking price in Bangladeshi Taka. Leave empty for 'Call for Price'.",
    )
    price_note = models.CharField(
        max_length=100,
        blank=True,
        help_text="e.g. Negotiable, Fixed, + Registration, Ready in Port",
    )
    original_price_bdt = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Original price for strikethrough badge if discounted.",
    )
    condition = models.CharField(
        max_length=20,
        choices=CONDITION_CHOICES,
        default="reconditioned",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="available",
        db_index=True,
    )
    stock_number = models.CharField(
        max_length=50,
        blank=True,
        unique=True,
        null=True,
        help_text="Internal showroom inventory ID / stock code.",
    )

    # Specifications
    mileage_km = models.PositiveIntegerField(
        default=0,
        help_text="Total odometer reading in kilometers.",
    )
    fuel = models.CharField(
        max_length=20,
        choices=FUEL_CHOICES,
        default="octane",
    )
    transmission = models.CharField(
        max_length=20,
        choices=TRANSMISSION_CHOICES,
        default="automatic",
    )
    engine_cc = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Engine displacement in CC (e.g. 1500, 2000, 2700).",
    )
    power_hp = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Horsepower rating (HP).",
    )
    drive = models.CharField(
        max_length=10,
        choices=DRIVE_CHOICES,
        default="fwd",
    )
    color_exterior = models.CharField(max_length=50, blank=True)
    color_interior = models.CharField(max_length=50, blank=True)
    seats = models.PositiveSmallIntegerField(default=5)
    doors = models.PositiveSmallIntegerField(default=4)
    owners_count = models.PositiveSmallIntegerField(
        default=1,
        help_text="Number of registered owners (0 for fresh import/reconditioned).",
    )
    registration_year = models.PositiveIntegerField(
        null=True,
        blank=True,
        help_text="Year of Bangladesh registration (blank for un-registered / port unit).",
    )
    registration_city = models.CharField(
        max_length=50,
        default="Dhaka",
        blank=True,
    )
    chassis_last4 = models.CharField(
        max_length=10,
        blank=True,
        help_text="Last 4 digits of chassis number (public verification safe).",
    )
    auction_grade = models.CharField(
        max_length=10,
        blank=True,
        help_text="Auction inspection point (e.g. 4.5, 4, 5, S, R).",
    )
    origin_country = models.CharField(
        max_length=50,
        default="Japan",
        blank=True,
    )

    # Content
    short_description = models.CharField(
        max_length=220,
        blank=True,
        help_text="Brief 1-2 sentence card summary (up to 200 chars).",
    )
    description = models.TextField(
        blank=True,
        help_text="Detailed vehicle condition, features, history, and notes.",
    )
    features = models.ManyToManyField(
        Feature,
        blank=True,
        related_name="cars",
    )
    youtube_url = models.URLField(
        blank=True,
        help_text="Walkaround video YouTube URL.",
    )

    # Flags & Stats
    is_published = models.BooleanField(
        default=True,
        db_index=True,
        help_text="Listing is publicly visible on the website.",
    )
    published_at = models.DateTimeField(
        null=True,
        blank=True,
        db_index=True,
    )
    is_featured = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Display prominently on homepage featured grid.",
    )
    is_new_arrival = models.BooleanField(
        default=False,
        help_text="Mark with 'New Arrival' ribbon.",
    )
    is_demo = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Generated demo vehicle (can be bulk-deleted with purge_demo).",
    )
    view_count = models.PositiveIntegerField(default=0)

    class Meta:
        verbose_name = "Car"
        verbose_name_plural = "Cars"
        ordering = ["-is_featured", "-published_at", "-created_at"]
        indexes = [
            models.Index(fields=["is_published", "status", "-published_at"]),
            models.Index(fields=["brand", "is_published"]),
            models.Index(fields=["price_bdt"]),
            models.Index(fields=["year"]),
        ]

    def __str__(self) -> str:
        return self.title or f"{self.year} {self.brand.name} {self.model.name}"

    def build_title(self) -> str:
        parts = [str(self.year), self.brand.name, self.model.name]
        if self.trim:
            parts.append(self.trim)
        return " ".join(parts)

    @property
    def image_count(self) -> int:
        """Return number of images using prefetched cache if present to prevent N+1 queries."""
        if (
            hasattr(self, "_prefetched_objects_cache")
            and "images" in self._prefetched_objects_cache
        ):
            return len(self._prefetched_objects_cache["images"])
        return self.images.count()

    def clean(self):
        super().clean()
        if not self.title:
            self.title = self.build_title()

    def build_default_meta_title(self) -> str:
        price_text = f"৳{self.price_bdt:,.0f}" if self.price_bdt else "Call for Price"
        trim_part = f" {self.trim}" if self.trim else ""
        brand_name = self.brand.name if self.brand else ""
        model_name = self.model.name if self.model else ""
        title = f"{self.year} {brand_name} {model_name}{trim_part} for Sale – {price_text} | Sinha Motors"
        clean = " ".join(title.split())
        return clean[:70]

    def build_default_meta_description(self) -> str:
        condition_str = (
            self.get_condition_display()
            if hasattr(self, "get_condition_display")
            else self.condition
        )
        trans_str = (
            self.get_transmission_display()
            if hasattr(self, "get_transmission_display")
            else self.transmission
        )
        fuel_str = (
            self.get_fuel_display() if hasattr(self, "get_fuel_display") else self.fuel
        )
        brand_name = self.brand.name if self.brand else ""
        model_name = self.model.name if self.model else ""
        desc = (
            f"Buy {self.year} {brand_name} {model_name} in Dhaka, Bangladesh. "
            f"{condition_str}, {trans_str}, {fuel_str}, {self.mileage_km:,} km. Verified documents & best price at Sinha Motors."
        )
        return " ".join(desc.split())[:160]

    def get_og_image_url(self) -> str | None:
        if self.og_image:
            return self.og_image.url
        cover = self.cover_image
        if cover and cover.image:
            return cover.image.url
        return None

    def save(self, *args, **kwargs):
        if not self.title:
            self.title = self.build_title()

        if not self.slug:
            base_slug = slugify(self.title)
            candidate_slug = base_slug
            counter = 1
            while Car.objects.filter(slug=candidate_slug).exclude(pk=self.pk).exists():
                candidate_slug = f"{base_slug}-{counter}"
                counter += 1
            self.slug = candidate_slug

        if self.is_published and not self.published_at:
            self.published_at = timezone.now()

        # Auto SEO fallbacks if not manually provided
        if not self.meta_title:
            self.meta_title = self.build_default_meta_title()
        if not self.meta_description:
            self.meta_description = self.build_default_meta_description()

        super().save(*args, **kwargs)

    @property
    def cover_image(self) -> Optional["CarImage"]:
        """Return designated cover image, or the first image by sort_order without extra DB query."""
        if (
            hasattr(self, "_prefetched_objects_cache")
            and "images" in self._prefetched_objects_cache
        ):
            imgs = self._prefetched_objects_cache["images"]
            for img in imgs:
                if img.is_cover:
                    return img
            return imgs[0] if imgs else None

        cover = self.images.filter(is_cover=True).first()
        if not cover:
            cover = self.images.order_by("sort_order", "id").first()
        return cover

    @property
    def is_discounted(self) -> bool:
        return bool(
            self.original_price_bdt
            and self.price_bdt
            and self.original_price_bdt > self.price_bdt
        )

    @property
    def discount_percent(self) -> int:
        if not self.is_discounted or not self.original_price_bdt:
            return 0
        diff = self.original_price_bdt - self.price_bdt
        return int(round((diff / self.original_price_bdt) * 100))

    def get_absolute_url(self) -> str:
        return reverse("inventory:car_detail", kwargs={"slug": self.slug})

    def get_whatsapp_url(self, request=None) -> str:
        """Build direct WhatsApp wa.me link with prefilled car details."""
        from apps.core.models import SiteSettings
        from apps.core.utils import whatsapp_link

        try:
            settings = SiteSettings.get_solo()
            tpl = (
                settings.whatsapp_car_message_template
                or "Hello Sinha Motors, I'm interested in the {year} {brand} {model} ({price}). {url}"
            )
            number = settings.whatsapp_number
        except Exception:
            tpl = "Hello Sinha Motors, I'm interested in the {year} {brand} {model} ({price}). {url}"
            number = "8801711104469"

        price_str = f"৳ {self.price_bdt:,.0f}" if self.price_bdt else "Call for price"
        if request:
            full_url = request.build_absolute_uri(self.get_absolute_url())
        else:
            full_url = self.get_absolute_url()

        message = tpl.format(
            year=self.year,
            brand=self.brand.name if self.brand else "",
            model=self.model.name if self.model else "",
            price=price_str,
            car=self.title,
            url=full_url,
        )
        return whatsapp_link(text=message, number=number)


class CarImage(TimeStampedModel):
    """Multi-image gallery item for a car listing."""

    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="images",
    )
    image = models.ImageField(
        upload_to="cars/",
        help_text="High-resolution vehicle photo (JPG, PNG, WebP ≤ 8MB).",
    )
    alt = models.CharField(
        max_length=255,
        blank=True,
        help_text="Accessible alt description (auto-filled if empty).",
    )
    caption = models.CharField(
        max_length=255,
        blank=True,
        help_text="Optional caption (e.g. Cockpit, Front Angle, Rear Seats).",
    )
    is_cover = models.BooleanField(
        default=False,
        help_text="Primary card thumbnail and hero gallery image.",
    )
    sort_order = models.PositiveIntegerField(
        default=0,
        db_index=True,
        help_text="Display order in gallery and card slideshow.",
    )

    # Generated image pipeline metadata
    width = models.PositiveIntegerField(null=True, blank=True)
    height = models.PositiveIntegerField(null=True, blank=True)
    placeholder = models.CharField(max_length=10, default="#15151B")
    renditions = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Car Image"
        verbose_name_plural = "Car Images"
        ordering = ["sort_order", "id"]

    def __str__(self) -> str:
        return f"Image for {self.car.title} (#{self.sort_order})"

    def save(self, *args, **kwargs):
        if not self.alt:
            self.alt = f"{self.car.title} - Photo {self.sort_order + 1}"

        # If this is set as cover, un-cover all others for this car
        if self.is_cover and self.car_id:
            CarImage.objects.filter(car_id=self.car_id, is_cover=True).exclude(
                pk=self.pk
            ).update(is_cover=False)

        super().save(*args, **kwargs)

        # Trigger responsive renditions if image is present and not yet processed
        if self.image and (not self.renditions or not self.width):
            try:
                from apps.core.services.image_pipeline import process_image_file

                meta = process_image_file(
                    self.image,
                    target_folder="inventory",
                    slug_hint=f"{self.car.slug}-img-{self.pk or self.sort_order}",
                )
                if meta:
                    self.width = meta.get("width")
                    self.height = meta.get("height")
                    self.placeholder = meta.get("placeholder", "#15151B")
                    self.renditions = meta.get("renditions", {})
                    super().save(
                        update_fields=["width", "height", "placeholder", "renditions"]
                    )
            except Exception:
                pass


class CarSpec(TimeStampedModel):
    """Custom technical specification item for a car."""

    car = models.ForeignKey(
        Car,
        on_delete=models.CASCADE,
        related_name="extra_specs",
    )
    group = models.CharField(
        max_length=60,
        default="General",
        help_text="Spec group header (e.g. Dimensions, Engine & Transmission, Suspension).",
    )
    label = models.CharField(max_length=100, help_text="e.g. Ground Clearance")
    value = models.CharField(max_length=200, help_text="e.g. 215 mm")
    sort_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        verbose_name = "Extra Specification"
        verbose_name_plural = "Extra Specifications"
        ordering = ["sort_order", "id"]

    def __str__(self) -> str:
        return f"{self.group}: {self.label} = {self.value}"
