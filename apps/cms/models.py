from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.urls import reverse

from apps.core.models import SEOMixin, TimeStampedModel


class HeroSlide(TimeStampedModel):
    """Hero carousel slide managed by admin."""

    image = models.ImageField(
        upload_to="hero/",
        help_text="Desktop landscape hero image (16:9, >= 1920px wide).",
    )
    image_mobile = models.ImageField(
        upload_to="hero/mobile/",
        blank=True,
        null=True,
        help_text="Optional mobile crop (4:5 or 9:16 vertical orientation).",
    )
    alt = models.CharField(
        max_length=255,
        help_text="Descriptive image alt text for accessibility and SEO.",
    )
    eyebrow = models.CharField(
        max_length=100,
        default="Sinha Motors",
        blank=True,
        help_text="Small badge text above headline (e.g. Featured Car, New Arrival).",
    )
    headline = models.CharField(
        max_length=200,
        default="Drive Your Next Chapter",
        help_text="Slide main headline (H1 on the active first slide).",
    )
    subheadline = models.TextField(
        blank=True,
        default="Hand-picked cars. Honest paperwork.",
        help_text="Secondary descriptive text under headline.",
    )
    primary_cta_label = models.CharField(
        max_length=60,
        default="Browse Cars",
        blank=True,
    )
    primary_cta_url = models.CharField(
        max_length=255,
        default="/cars/",
        blank=True,
    )
    secondary_cta_label = models.CharField(
        max_length=60,
        default="WhatsApp Us",
        blank=True,
    )
    secondary_cta_url = models.CharField(
        max_length=255,
        default="",
        blank=True,
        help_text="Leave blank to automatically use showroom WhatsApp link.",
    )
    link_to_car = models.ForeignKey(
        "inventory.Car",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="hero_slides",
        help_text="Optionally link this slide directly to an inventory car.",
    )
    overlay_opacity = models.PositiveSmallIntegerField(
        default=40,
        validators=[MinValueValidator(0), MaxValueValidator(90)],
        help_text="Dark gradient overlay percentage (0-90%) to guarantee text readability.",
    )
    text_align = models.CharField(
        max_length=10,
        choices=[("left", "Left aligned"), ("center", "Center aligned")],
        default="left",
    )
    is_active = models.BooleanField(
        default=True,
        help_text="Visible in homepage hero carousel when checked.",
    )
    sort_order = models.PositiveIntegerField(
        default=0,
        db_index=True,
        help_text="Order in hero slideshow (drag-sortable in admin).",
    )
    start_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Optional scheduled display start time.",
    )
    end_at = models.DateTimeField(
        null=True,
        blank=True,
        help_text="Optional scheduled display end time.",
    )
    # Generated metadata
    width = models.PositiveIntegerField(null=True, blank=True)
    height = models.PositiveIntegerField(null=True, blank=True)
    placeholder = models.CharField(max_length=10, default="#07070A")
    renditions = models.JSONField(default=dict, blank=True)

    class Meta:
        verbose_name = "Hero Slide"
        verbose_name_plural = "Hero Slides"
        ordering = ["sort_order", "-created_at"]

    def __str__(self) -> str:
        return self.headline or f"Hero Slide #{self.id}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.image and (not self.renditions or not self.width):
            try:
                from apps.core.services.image_pipeline import process_image_file

                meta = process_image_file(
                    self.image,
                    target_folder="hero",
                    slug_hint=f"hero-{self.pk or self.sort_order}",
                )
                if meta:
                    self.width = meta.get("width")
                    self.height = meta.get("height")
                    self.placeholder = meta.get("placeholder", "#07070A")
                    self.renditions = meta.get("renditions", {})
                    super().save(
                        update_fields=[
                            "width",
                            "height",
                            "placeholder",
                            "renditions",
                        ]
                    )
            except Exception:
                pass


class HomeSection(TimeStampedModel):
    """Configurable homepage blocks controlled by admin."""

    SECTION_KEYS = [
        ("hero", "Hero Slideshow"),
        ("quick_search", "Quick Search Floating Bar"),
        ("featured", "Featured Cars Grid"),
        ("brands", "Browse by Brand Strip"),
        ("body_types", "Browse by Body Type"),
        ("why_us", "Why Choose Sinha Motors (Value Props)"),
        ("stats", "Showroom Statistics Counter"),
        ("services", "Our Automotive Services"),
        ("latest", "Latest Arrivals"),
        ("testimonials", "Client Testimonials"),
        ("video", "Showroom Video Spotlight"),
        ("cta", "Call to Action Banner"),
    ]

    key = models.CharField(
        max_length=50,
        unique=True,
        choices=SECTION_KEYS,
        help_text="Unique section identifier matching homepage template block.",
    )
    title = models.CharField(max_length=150, blank=True)
    eyebrow = models.CharField(max_length=100, blank=True)
    subtitle = models.TextField(blank=True)
    is_active = models.BooleanField(
        default=True,
        help_text="Toggle section visibility on the homepage.",
    )
    sort_order = models.PositiveIntegerField(
        default=0,
        db_index=True,
        help_text="Vertical ordering of blocks on the homepage.",
    )
    config = models.JSONField(
        default=dict,
        blank=True,
        help_text="Section configuration (e.g. {'limit': 6, 'show_filter': true}).",
    )

    class Meta:
        verbose_name = "Home Section"
        verbose_name_plural = "Home Sections"
        ordering = ["sort_order"]

    def __str__(self) -> str:
        return f"{self.get_key_display()} ({'Active' if self.is_active else 'Hidden'})"


class ValueProp(TimeStampedModel):
    """Why-Us / Trust pillar card shown on the homepage."""

    ICON_CHOICES = [
        ("shield-check", "Shield Check (Verified)"),
        ("car", "Car / Vehicle Inspection"),
        ("gauge", "Gauge / Mileage Authenticity"),
        ("pin", "Showroom Pin / Location"),
        ("clock", "Clock / Fast Response"),
        ("wrench", "Wrench / Support"),
    ]

    icon = models.CharField(max_length=50, choices=ICON_CHOICES, default="shield-check")
    title = models.CharField(max_length=100)
    text = models.TextField()
    sort_order = models.PositiveIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Value Proposition"
        verbose_name_plural = "Value Propositions"
        ordering = ["sort_order", "id"]

    def __str__(self) -> str:
        return self.title


class Stat(TimeStampedModel):
    """Numerical counter block on homepage (e.g. 500+ Cars Delivered)."""

    label = models.CharField(max_length=100)
    value = models.PositiveIntegerField(default=0)
    suffix = models.CharField(max_length=20, default="+", blank=True)
    sort_order = models.PositiveIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(
        default=False,
        help_text="Keep inactive until owner confirms verified numbers.",
    )

    class Meta:
        verbose_name = "Showroom Stat"
        verbose_name_plural = "Showroom Stats"
        ordering = ["sort_order", "id"]

    def __str__(self) -> str:
        return f"{self.value}{self.suffix} {self.label}"


class Service(TimeStampedModel, SEOMixin):
    """Showroom automotive services (e.g. Buy, Sell, Pre-order, Inspection)."""

    title = models.CharField(max_length=120)
    slug = models.SlugField(max_length=140, unique=True)
    icon = models.CharField(max_length=50, default="wrench")
    summary = models.TextField(help_text="Short card summary for the homepage grid.")
    body = models.TextField(
        blank=True,
        help_text="Detailed service explanation for the service detail page.",
    )
    image = models.ImageField(upload_to="services/", blank=True, null=True)
    sort_order = models.PositiveIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Service"
        verbose_name_plural = "Services"
        ordering = ["sort_order", "title"]

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self) -> str:
        return reverse("cms:service_detail", kwargs={"slug": self.slug})

    def build_default_meta_title(self) -> str:
        return f"{self.title} in Dhaka | Sinha Motors"[:70]

    def build_default_meta_description(self) -> str:
        from django.utils.html import strip_tags

        if self.summary:
            return " ".join(self.summary.split())[:160]
        if self.body:
            clean = " ".join(strip_tags(self.body).split())
            if clean:
                return clean[:160]
        return (
            f"Professional {self.title} services by Sinha Motors in Dhaka, Bangladesh."[
                :160
            ]
        )

    def get_og_image_url(self) -> str | None:
        if self.og_image:
            return self.og_image.url
        if self.image:
            return self.image.url
        return None

    def save(self, *args, **kwargs):
        from django.utils.text import slugify

        if not self.slug:
            self.slug = slugify(self.title)
        if not self.meta_title:
            self.meta_title = self.build_default_meta_title()
        if not self.meta_description:
            self.meta_description = self.build_default_meta_description()
        super().save(*args, **kwargs)


class Testimonial(TimeStampedModel):
    """Customer review / testimonial."""

    name = models.CharField(max_length=120)
    role_or_location = models.CharField(
        max_length=120,
        blank=True,
        help_text="e.g. Gulshan, Dhaka or Business Owner",
    )
    quote = models.TextField()
    rating = models.PositiveSmallIntegerField(
        default=5,
        validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="Star rating from 1 to 5.",
    )
    photo = models.ImageField(upload_to="testimonials/", blank=True, null=True)
    car_purchased = models.CharField(
        max_length=150,
        blank=True,
        help_text="e.g. Toyota Prado TX 2021",
    )
    sort_order = models.PositiveIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(
        default=False,
        help_text="Auto-hidden until authentic client feedback is added.",
    )

    class Meta:
        verbose_name = "Testimonial"
        verbose_name_plural = "Testimonials"
        ordering = ["sort_order", "-created_at"]

    def __str__(self) -> str:
        return f"{self.name} ({self.rating}★)"


class TeamMember(TimeStampedModel):
    """Showroom sales and management staff."""

    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120)
    photo = models.ImageField(upload_to="team/", blank=True, null=True)
    phone = models.CharField(max_length=50, blank=True)
    sort_order = models.PositiveIntegerField(default=0, db_index=True)

    class Meta:
        verbose_name = "Team Member"
        verbose_name_plural = "Team Members"
        ordering = ["sort_order", "name"]

    def __str__(self) -> str:
        return f"{self.name} - {self.role}"


class FAQ(TimeStampedModel):
    """Frequently Asked Question accordion."""

    SCOPE_CHOICES = [
        ("global", "General / All Pages"),
        ("sell", "Sell Your Car Page"),
        ("finance", "Financing & EMI"),
    ]

    question = models.CharField(max_length=255)
    answer = models.TextField()
    scope = models.CharField(max_length=30, choices=SCOPE_CHOICES, default="global")
    sort_order = models.PositiveIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "FAQ"
        verbose_name_plural = "FAQs"
        ordering = ["sort_order", "id"]

    def __str__(self) -> str:
        return self.question


class SocialLink(TimeStampedModel):
    """Custom additional social / messaging links."""

    label = models.CharField(max_length=60)
    url = models.URLField()
    icon = models.CharField(
        max_length=50,
        default="globe",
        help_text="Icon identifier from SVG sprite.",
    )
    sort_order = models.PositiveIntegerField(default=0, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Social Link"
        verbose_name_plural = "Social Links"
        ordering = ["sort_order", "label"]

    def __str__(self) -> str:
        return self.label
