from django.contrib.auth import get_user_model
from django.db import models

from apps.core.models import TimeStampedModel

User = get_user_model()


class Lead(TimeStampedModel):
    """Customer inquiry, contact request, test drive, or sell-car submission."""

    TYPE_CHOICES = [
        ("contact", "General Contact"),
        ("inquiry", "Vehicle Inquiry"),
        ("test_drive", "Test Drive Booking"),
        ("sell_car", "Sell Your Car Request"),
        ("finance", "Financing / EMI Inquiry"),
    ]

    STATUS_CHOICES = [
        ("new", "New (Pending)"),
        ("contacted", "Contacted / Follow-up"),
        ("won", "Won / Deal Closed"),
        ("lost", "Lost / Closed"),
    ]

    type = models.CharField(
        max_length=20,
        choices=TYPE_CHOICES,
        default="inquiry",
        db_index=True,
    )
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=30)
    email = models.EmailField(blank=True)
    message = models.TextField(blank=True)

    # Optional vehicle reference (never cascade delete when car is removed)
    car = models.ForeignKey(
        "inventory.Car",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="leads",
        help_text="Associated car listing if inquiry originated from a car detail page.",
    )
    preferred_date = models.DateField(
        null=True,
        blank=True,
        help_text="Requested date for showroom visit or test drive.",
    )

    # Marketing & Tracking
    source_url = models.URLField(blank=True, max_length=500)
    utm_source = models.CharField(max_length=100, blank=True)
    utm_medium = models.CharField(max_length=100, blank=True)
    utm_campaign = models.CharField(max_length=100, blank=True)
    utm_term = models.CharField(max_length=100, blank=True)
    utm_content = models.CharField(max_length=100, blank=True)
    ip_hash = models.CharField(max_length=64, blank=True)

    # Internal Staff Handling
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="new",
        db_index=True,
    )
    notes = models.TextField(
        blank=True,
        help_text="Internal showroom staff notes and follow-up status.",
    )
    assigned_to = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_leads",
        help_text="Sales representative handling this lead.",
    )

    # Sell-Car Specific Submissions
    sell_brand = models.CharField(max_length=100, blank=True)
    sell_model = models.CharField(max_length=100, blank=True)
    sell_year = models.PositiveIntegerField(null=True, blank=True)
    sell_mileage = models.PositiveIntegerField(null=True, blank=True)
    sell_expected_price = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="Customer's expected selling price in BDT.",
    )

    class Meta:
        verbose_name = "Lead"
        verbose_name_plural = "Leads"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status", "created_at"]),
            models.Index(fields=["type", "created_at"]),
        ]

    def __str__(self) -> str:
        return f"[{self.get_type_display()}] {self.name} ({self.phone})"


class SellCarPhoto(TimeStampedModel):
    """Customer-uploaded photos for 'Sell Your Car' requests."""

    lead = models.ForeignKey(
        Lead,
        on_delete=models.CASCADE,
        related_name="photos",
    )
    image = models.ImageField(upload_to="leads/sell_car/")

    class Meta:
        verbose_name = "Sell Car Photo"
        verbose_name_plural = "Sell Car Photos"

    def __str__(self) -> str:
        return f"Photo for Lead #{self.lead_id}"
