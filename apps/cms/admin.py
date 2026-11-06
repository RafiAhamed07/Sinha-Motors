from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin

from apps.cms.models import (
    FAQ,
    HeroSlide,
    HomeSection,
    Service,
    SocialLink,
    Stat,
    TeamMember,
    Testimonial,
    ValueProp,
)


@admin.register(HeroSlide)
class HeroSlideAdmin(ModelAdmin):
    list_display = [
        "thumbnail_preview",
        "headline",
        "eyebrow",
        "primary_cta_label",
        "is_active",
        "sort_order",
        "updated_at",
    ]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["is_active"]
    search_fields = ["headline", "subheadline", "eyebrow"]
    readonly_fields = ["width", "height", "placeholder", "renditions"]

    fieldsets = (
        (
            "Slide Image & Overlay",
            {
                "fields": (
                    ("image", "image_mobile"),
                    "alt",
                    ("overlay_opacity", "text_align"),
                ),
            },
        ),
        (
            "Slide Copy & Callouts",
            {
                "fields": (
                    "eyebrow",
                    "headline",
                    "subheadline",
                ),
            },
        ),
        (
            "Call to Actions",
            {
                "fields": (
                    ("primary_cta_label", "primary_cta_url"),
                    ("secondary_cta_label", "secondary_cta_url"),
                    "link_to_car",
                ),
            },
        ),
        (
            "Publishing & Scheduling",
            {
                "fields": (
                    ("is_active", "sort_order"),
                    ("start_at", "end_at"),
                ),
            },
        ),
        (
            "Image Pipeline Renditions",
            {
                "classes": ("collapse",),
                "fields": (("width", "height"), "placeholder", "renditions"),
            },
        ),
    )

    def thumbnail_preview(self, obj: HeroSlide) -> str:
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 100px; height: 50px; object-fit: cover; border-radius: 4px;" alt="{}">',
                obj.image.url,
                obj.alt or obj.headline,
            )
        return format_html('<span style="color: #999;">No image</span>')

    thumbnail_preview.short_description = "Preview"


@admin.register(HomeSection)
class HomeSectionAdmin(ModelAdmin):
    list_display = [
        "key",
        "title",
        "eyebrow",
        "is_active",
        "sort_order",
        "updated_at",
    ]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["is_active"]
    search_fields = ["key", "title", "eyebrow", "subtitle"]


@admin.register(ValueProp)
class ValuePropAdmin(ModelAdmin):
    list_display = ["title", "icon", "is_active", "sort_order"]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["is_active"]
    search_fields = ["title", "text"]


@admin.register(Stat)
class StatAdmin(ModelAdmin):
    list_display = ["label", "value", "suffix", "is_active", "sort_order"]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["is_active"]
    search_fields = ["label"]


@admin.register(Service)
class ServiceAdmin(ModelAdmin):
    list_display = ["title", "slug", "icon", "is_active", "sort_order"]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["is_active"]
    search_fields = ["title", "summary", "body"]
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (None, {"fields": ("title", "slug", "icon", "summary", "body", "image")}),
        ("Settings", {"fields": ("is_active", "sort_order")}),
        (
            "SEO",
            {
                "classes": ("collapse",),
                "fields": (
                    "meta_title",
                    "meta_description",
                    "og_image",
                    "canonical_override",
                    "noindex",
                ),
            },
        ),
    )


@admin.register(Testimonial)
class TestimonialAdmin(ModelAdmin):
    list_display = [
        "name",
        "role_or_location",
        "rating",
        "car_purchased",
        "is_active",
        "sort_order",
    ]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["rating", "is_active"]
    search_fields = ["name", "role_or_location", "quote", "car_purchased"]


@admin.register(TeamMember)
class TeamMemberAdmin(ModelAdmin):
    list_display = ["name", "role", "phone", "sort_order"]
    list_editable = ["sort_order"]
    search_fields = ["name", "role", "phone"]


@admin.register(FAQ)
class FAQAdmin(ModelAdmin):
    list_display = ["question", "scope", "is_active", "sort_order"]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["scope", "is_active"]
    search_fields = ["question", "answer"]


@admin.register(SocialLink)
class SocialLinkAdmin(ModelAdmin):
    list_display = ["label", "url", "icon", "is_active", "sort_order"]
    list_editable = ["is_active", "sort_order"]
    list_filter = ["is_active"]
    search_fields = ["label", "url"]
