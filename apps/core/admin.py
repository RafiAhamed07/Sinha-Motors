from django.contrib import admin
from solo.admin import SingletonModelAdmin
from unfold.admin import ModelAdmin

from apps.core.models import Page, SiteSettings


@admin.register(Page)
class PageAdmin(ModelAdmin):
    list_display = ["title", "slug", "is_published", "updated_at"]
    list_filter = ["is_published"]
    search_fields = ["title", "body"]
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = [
        (
            "Page Details",
            {
                "fields": (
                    ("title", "slug"),
                    "body",
                    "is_published",
                )
            },
        ),
        (
            "Search Engine Optimization (SEO)",
            {
                "fields": (
                    "meta_title",
                    "meta_description",
                    "og_image",
                    "canonical_override",
                    "noindex",
                ),
                "classes": ["collapse"],
            },
        ),
    ]


@admin.register(SiteSettings)
class SiteSettingsAdmin(ModelAdmin, SingletonModelAdmin):
    fieldsets = (
        (
            "Brand Identity",
            {
                "fields": (
                    "site_name",
                    "tagline",
                    ("logo", "logo_dark"),
                    ("favicon", "og_default_image"),
                )
            },
        ),
        (
            "Contact & Showroom",
            {
                "fields": (
                    ("whatsapp_number", "phone_display"),
                    "email",
                    "address",
                    "opening_hours",
                    ("google_maps_url", "google_map_embed_url"),
                    ("latitude", "longitude"),
                )
            },
        ),
        (
            "Social Media Profiles",
            {
                "fields": (
                    ("facebook_url", "instagram_url"),
                    ("youtube_url", "linkedin_url"),
                    "tiktok_url",
                )
            },
        ),
        (
            "WhatsApp Prefilled Messages",
            {
                "fields": (
                    "whatsapp_default_message",
                    "whatsapp_car_message_template",
                )
            },
        ),
        (
            "Financing & Currency",
            {
                "fields": (
                    ("currency_symbol", "emi_default_rate", "emi_max_years"),
                    "emi_disclaimer",
                )
            },
        ),
        (
            "SEO & Verification",
            {
                "fields": (
                    "default_meta_title_suffix",
                    "default_meta_description",
                    ("google_site_verification", "bing_verification"),
                )
            },
        ),
        (
            "Analytics & Tracking",
            {
                "fields": (
                    "enable_analytics",
                    ("ga4_id", "gtm_id", "meta_pixel_id"),
                )
            },
        ),
        (
            "Notifications & Alerts",
            {"fields": ("lead_notification_email",)},
        ),
        (
            "Footer & Maintenance",
            {
                "fields": (
                    "footer_about_text",
                    "copyright_text",
                    "maintenance_mode",
                )
            },
        ),
    )
