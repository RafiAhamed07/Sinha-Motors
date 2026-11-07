from django.db import models
from django.urls import reverse
from django.utils.text import slugify
from solo.models import SingletonModel


class TimeStampedModel(models.Model):
    """Abstract model providing self-updating created_at and updated_at fields."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SEOMixin(models.Model):
    """Abstract mixin adding standard SEO fields to models."""

    meta_title = models.CharField(
        max_length=70,
        blank=True,
        help_text="Custom meta title (up to ~60-70 chars). Auto-built if empty.",
    )
    meta_description = models.CharField(
        max_length=160,
        blank=True,
        help_text="Custom meta description (up to 160 chars). Auto-built if empty.",
    )
    og_image = models.ImageField(
        upload_to="seo/",
        blank=True,
        null=True,
        help_text="Custom Open Graph image (1200x630 recommended).",
    )
    canonical_override = models.URLField(
        blank=True,
        help_text="Explicit canonical URL override. Leave empty for auto-generated canonical.",
    )
    noindex = models.BooleanField(
        default=False,
        help_text="Instruct search engines not to index this page (robots noindex).",
    )

    class Meta:
        abstract = True

    def get_meta_title(self) -> str:
        """Return custom meta title or auto-generated default."""
        if self.meta_title:
            return self.meta_title
        return self.build_default_meta_title()

    def get_meta_description(self) -> str:
        """Return custom meta description or auto-generated default."""
        if self.meta_description:
            return self.meta_description
        return self.build_default_meta_description()

    def build_default_meta_title(self) -> str:
        """Override in subclasses to provide model-specific title pattern."""
        return str(self)

    def build_default_meta_description(self) -> str:
        """Override in subclasses to provide model-specific description."""
        return ""

    def get_og_image_url(self) -> str | None:
        """Return custom OG image URL or model fallback."""
        if self.og_image:
            return self.og_image.url
        return None

    def get_canonical_url(self, request=None) -> str:
        """Return canonical URL override or absolute URL."""
        if self.canonical_override:
            return self.canonical_override
        if hasattr(self, "get_absolute_url"):
            rel_url = self.get_absolute_url()
            if request:
                return request.build_absolute_uri(rel_url)
            return rel_url
        return ""


class SiteSettings(SingletonModel):
    """Singleton site-wide configuration editable by staff in admin."""

    # Brand
    site_name = models.CharField(max_length=100, default="Sinha Motors")
    tagline = models.CharField(
        max_length=200, default="Drive Your Next Chapter", blank=True
    )
    logo = models.ImageField(
        upload_to="branding/",
        blank=True,
        null=True,
        help_text="White logo on transparent background (used on dark headers/footers).",
    )
    logo_dark = models.ImageField(
        upload_to="branding/",
        blank=True,
        null=True,
        help_text="Dark logo (used on light surfaces/invoices).",
    )
    favicon = models.ImageField(
        upload_to="branding/",
        blank=True,
        null=True,
        help_text="Square icon for browser tabs.",
    )
    og_default_image = models.ImageField(
        upload_to="branding/",
        blank=True,
        null=True,
        help_text="Default 1200x630 social share preview image.",
    )

    # Contact
    whatsapp_number = models.CharField(
        max_length=20,
        default="8801711104469",
        help_text="Digits only with country code, no + or spaces (e.g. 8801711104469).",
    )
    phone_display = models.CharField(
        max_length=50,
        default="+880 1711-104469",
        help_text="Human-readable phone format displayed on site.",
    )
    email = models.EmailField(
        blank=True,
        default="",
        help_text="Showroom contact email address.",
    )
    address = models.TextField(
        blank=True,
        default="Plot no, 248 Rd No. 14 Baridhara J Block, Dhaka 1229",
        help_text="Showroom physical address.",
    )
    google_maps_url = models.URLField(
        blank=True,
        default="https://maps.app.goo.gl/wQdfFTTecsY8sSQy8",
        max_length=500,
        help_text="Direct link to showroom on Google Maps.",
    )
    google_map_embed_url = models.URLField(
        blank=True,
        default="https://maps.google.com/maps?q=23.8038959,90.4234768&hl=en&z=16&output=embed",
        max_length=500,
        help_text="Google Maps iframe embed source URL.",
    )
    latitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        default=23.803896,
        help_text="Showroom latitude for structured data.",
    )
    longitude = models.DecimalField(
        max_digits=9,
        decimal_places=6,
        null=True,
        blank=True,
        default=90.423477,
        help_text="Showroom longitude for structured data.",
    )
    opening_hours = models.CharField(
        max_length=255,
        blank=True,
        default="Sat - Thu: 10:00 AM - 8:00 PM | Friday: Closed",
    )

    # Social Profiles
    facebook_url = models.URLField(
        blank=True,
        default="https://www.facebook.com/sinhamotors2019",
    )
    instagram_url = models.URLField(
        blank=True,
        default="https://www.instagram.com/SinhaMotorsBD",
    )
    youtube_url = models.URLField(
        blank=True,
        default="https://www.youtube.com/@SinhaMotorsBD",
    )
    linkedin_url = models.URLField(
        blank=True,
        default="https://www.linkedin.com/in/sinhamotorsbd/",
    )
    tiktok_url = models.URLField(
        blank=True,
        default="https://www.tiktok.com/@SinhaMotorsBD",
    )

    # WhatsApp Templates
    whatsapp_default_message = models.CharField(
        max_length=255,
        default="Hello Sinha Motors, I'd like to know more about your cars.",
    )
    whatsapp_car_message_template = models.CharField(
        max_length=255,
        default="Hello Sinha Motors, I'm interested in the {year} {brand} {model} ({price}). {url}",
    )

    # Commerce & Finance
    currency_symbol = models.CharField(max_length=10, default="৳")
    emi_default_rate = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=9.50,
        help_text="Annual percentage interest rate for car loans.",
    )
    emi_max_years = models.PositiveSmallIntegerField(
        default=5,
        help_text="Maximum loan tenure in years.",
    )
    emi_disclaimer = models.TextField(
        blank=True,
        default="Estimated EMI calculations are indicative and subject to bank approval and prevailing loan terms.",
    )

    # SEO Defaults
    default_meta_title_suffix = models.CharField(
        max_length=60,
        default=" | Sinha Motors",
    )
    default_meta_description = models.CharField(
        max_length=160,
        default="Hand-picked cars and honest paperwork. Browse premium reconditioned and used cars in Dhaka, Bangladesh at Sinha Motors.",
    )
    google_site_verification = models.CharField(max_length=120, blank=True)
    bing_verification = models.CharField(max_length=120, blank=True)

    # Analytics
    ga4_id = models.CharField(max_length=50, blank=True, help_text="e.g. G-XXXXXXXXXX")
    gtm_id = models.CharField(max_length=50, blank=True, help_text="e.g. GTM-XXXXXXX")
    meta_pixel_id = models.CharField(
        max_length=50, blank=True, help_text="e.g. 1234567890"
    )
    enable_analytics = models.BooleanField(
        default=False,
        help_text="Toggle third-party tracking scripts on or off.",
    )

    # Notifications
    lead_notification_email = models.EmailField(
        blank=True,
        help_text="Showroom mailbox to receive instant lead form alerts.",
    )

    # Footer
    footer_about_text = models.TextField(
        default="Sinha Motors is a trusted premium automobile dealership in Bangladesh, offering hand-picked reconditioned and pre-owned vehicles with transparent paperwork."
    )
    copyright_text = models.CharField(
        max_length=255,
        default="© 2026 Sinha Motors. All rights reserved.",
    )

    # Flags
    maintenance_mode = models.BooleanField(
        default=False,
        help_text="When active, visitors see a corporate maintenance message.",
    )

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"

    def __str__(self) -> str:
        return f"{self.site_name} Settings"

    def save(self, *args, **kwargs):
        # Auto-trim transparent borders from uploaded showroom logos
        for field_name in ["logo", "logo_dark"]:
            logo_field = getattr(self, field_name, None)
            if logo_field and not getattr(self, f"_{field_name}_trimmed", False):
                try:
                    import io
                    from pathlib import Path

                    from django.core.files.base import ContentFile
                    from PIL import Image

                    filename = Path(logo_field.name).name
                    ext = Path(filename).suffix.lower()
                    if ext in [".png", ".webp"]:
                        logo_field.seek(0)
                        raw = logo_field.read()
                        with Image.open(io.BytesIO(raw)) as img:
                            bbox = img.getbbox()
                            if bbox:
                                pad = 6
                                crop_box = (
                                    max(0, bbox[0] - pad),
                                    max(0, bbox[1] - pad),
                                    min(img.width, bbox[2] + pad),
                                    min(img.height, bbox[3] + pad),
                                )
                                if (crop_box[2] - crop_box[0] < img.width * 0.95) or (
                                    crop_box[3] - crop_box[1] < img.height * 0.95
                                ):
                                    cropped = img.crop(crop_box)
                                    buf = io.BytesIO()
                                    fmt = "PNG" if ext == ".png" else "WEBP"
                                    cropped.save(buf, format=fmt, optimize=True)
                                    buf.seek(0)
                                    logo_field.save(
                                        filename,
                                        ContentFile(buf.read(), name=filename),
                                        save=False,
                                    )
                    setattr(self, f"_{field_name}_trimmed", True)
                except Exception:
                    pass
        super().save(*args, **kwargs)


class Page(TimeStampedModel, SEOMixin):
    """Static and legal pages (e.g. Privacy Policy, Terms of Service)."""

    title = models.CharField(max_length=150)
    slug = models.SlugField(max_length=150, unique=True)
    body = models.TextField(
        help_text="Full page content (supports formatted text / HTML)."
    )
    is_published = models.BooleanField(default=True)

    class Meta:
        verbose_name = "Page"
        verbose_name_plural = "Pages"
        ordering = ["title"]

    def __str__(self) -> str:
        return self.title

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        if not self.meta_title:
            self.meta_title = self.build_default_meta_title()
        if not self.meta_description and self.body:
            self.meta_description = self.build_default_meta_description()
        super().save(*args, **kwargs)

    def get_absolute_url(self) -> str:
        if self.slug in ["privacy", "terms"]:
            return f"/{self.slug}/"
        return reverse("core:page_detail", kwargs={"slug": self.slug})

    def build_default_meta_title(self) -> str:
        return f"{self.title} | Sinha Motors"[:70]

    def build_default_meta_description(self) -> str:
        from django.utils.html import strip_tags

        clean_text = " ".join(strip_tags(self.body).split())
        return clean_text[:160]
