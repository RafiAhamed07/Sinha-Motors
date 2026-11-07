from typing import Any

from django.contrib import admin, messages
from django.db.models import QuerySet
from django.http import HttpRequest
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline

from apps.inventory.forms import CarAdminForm
from apps.inventory.models import (
    BodyType,
    Brand,
    Car,
    CarImage,
    CarModel,
    CarSpec,
    Feature,
)


class CarImageInline(TabularInline):
    model = CarImage
    extra = 1
    fields = [
        "image",
        "thumbnail_preview",
        "is_cover",
        "caption",
        "alt",
        "sort_order",
    ]
    readonly_fields = ["thumbnail_preview"]
    ordering = ["sort_order", "id"]

    def thumbnail_preview(self, obj: CarImage) -> str:
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 72px; height: 54px; object-fit: cover; border-radius: 4px;" alt="{}">',
                obj.image.url,
                obj.alt or "Car photo",
            )
        return format_html('<span style="color: #999;">No image</span>')

    thumbnail_preview.short_description = "Preview"


class CarSpecInline(TabularInline):
    model = CarSpec
    extra = 1
    fields = ["group", "label", "value", "sort_order"]
    ordering = ["sort_order", "id"]


@admin.register(Car)
class CarAdmin(ModelAdmin):
    form = CarAdminForm
    inlines = [CarImageInline, CarSpecInline]

    list_display = [
        "thumbnail_preview",
        "title",
        "price_display",
        "status_badge",
        "is_published",
        "is_featured",
        "year",
        "mileage_display",
        "updated_at",
    ]
    list_filter = [
        "status",
        "is_published",
        "is_featured",
        "condition",
        "brand",
        "fuel",
        "transmission",
        "is_demo",
    ]
    search_fields = [
        "title",
        "stock_number",
        "chassis_last4",
        "brand__name",
        "model__name",
    ]
    readonly_fields = ["published_at", "view_count"]
    actions = [
        "make_published",
        "make_unpublished",
        "mark_sold",
        "mark_available",
        "mark_reserved",
        "mark_featured",
        "duplicate_cars",
    ]

    fieldsets = (
        (
            "Quick Multi-Image Uploader",
            {
                "fields": ("bulk_images",),
                "description": "Upload multiple vehicle photos at once. They will appear in the gallery below.",
            },
        ),
        (
            "Basic Identity",
            {
                "fields": (
                    ("brand", "model"),
                    ("trim", "year"),
                    "body_type",
                    ("title", "slug"),
                ),
            },
        ),
        (
            "Commercial & Pricing",
            {
                "fields": (
                    ("price_bdt", "price_note"),
                    "original_price_bdt",
                    ("condition", "status"),
                    ("stock_number", "is_demo"),
                    ("is_published", "published_at", "is_featured", "is_new_arrival"),
                ),
            },
        ),
        (
            "Specifications",
            {
                "fields": (
                    ("mileage_km", "fuel"),
                    ("transmission", "drive"),
                    ("engine_cc", "power_hp"),
                    ("color_exterior", "color_interior"),
                    ("seats", "doors", "owners_count"),
                    ("registration_year", "registration_city"),
                    ("chassis_last4", "auction_grade", "origin_country"),
                ),
            },
        ),
        (
            "Descriptions & Features",
            {
                "fields": (
                    "short_description",
                    "description",
                    "features",
                    "youtube_url",
                ),
            },
        ),
        (
            "SEO Settings",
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

    def thumbnail_preview(self, obj: Car) -> str:
        cover = obj.cover_image
        if cover and cover.image:
            return format_html(
                '<img src="{}" style="width: 80px; height: 60px; object-fit: cover; border-radius: 4px;" alt="{}">',
                cover.image.url,
                cover.alt or obj.title,
            )
        return format_html('<span style="color: #999;">No image</span>')

    thumbnail_preview.short_description = "Cover"

    def price_display(self, obj: Car) -> str:
        if obj.price_bdt:
            return f"৳ {obj.price_bdt:,.0f}"
        return "Call for Price"

    price_display.short_description = "Price"

    def mileage_display(self, obj: Car) -> str:
        return f"{obj.mileage_km:,} km"

    mileage_display.short_description = "Mileage"

    def status_badge(self, obj: Car) -> str:
        colors = {
            "available": "#16a34a",
            "reserved": "#ca8a04",
            "sold": "#dc2626",
            "coming_soon": "#2563eb",
        }
        color = colors.get(obj.status, "#6b7280")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">{}</span>',
            color,
            obj.get_status_display(),
        )

    status_badge.short_description = "Status"

    def save_model(self, request: HttpRequest, obj: Car, form: Any, change: bool):
        super().save_model(request, obj, form, change)
        bulk_files = request.FILES.getlist("bulk_images")
        if bulk_files:
            current_max_order = CarImage.objects.filter(car=obj).count()
            has_cover = CarImage.objects.filter(car=obj, is_cover=True).exists()
            for index, file in enumerate(bulk_files):
                order = current_max_order + index
                is_cover = (not has_cover) and (index == 0)
                if is_cover:
                    has_cover = True
                CarImage.objects.create(
                    car=obj,
                    image=file,
                    alt=f"{obj.title} - Photo {order + 1}",
                    is_cover=is_cover,
                    sort_order=order,
                )
            messages.success(
                request,
                f"Successfully uploaded {len(bulk_files)} images for {obj.title}.",
            )

    @admin.action(description="Publish selected cars")
    def make_published(self, request: HttpRequest, queryset: QuerySet):
        count = queryset.update(is_published=True)
        self.message_user(request, f"{count} car(s) marked as published.")

    @admin.action(description="Unpublish selected cars")
    def make_unpublished(self, request: HttpRequest, queryset: QuerySet):
        count = queryset.update(is_published=False)
        self.message_user(request, f"{count} car(s) marked as unpublished.")

    @admin.action(description="Mark selected as Sold")
    def mark_sold(self, request: HttpRequest, queryset: QuerySet):
        count = queryset.update(status="sold")
        self.message_user(request, f"{count} car(s) marked as Sold.")

    @admin.action(description="Mark selected as Available")
    def mark_available(self, request: HttpRequest, queryset: QuerySet):
        count = queryset.update(status="available")
        self.message_user(request, f"{count} car(s) marked as Available.")

    @admin.action(description="Mark selected as Reserved")
    def mark_reserved(self, request: HttpRequest, queryset: QuerySet):
        count = queryset.update(status="reserved")
        self.message_user(request, f"{count} car(s) marked as Reserved.")

    @admin.action(description="Mark selected as Featured on Home")
    def mark_featured(self, request: HttpRequest, queryset: QuerySet):
        count = queryset.update(is_featured=True)
        self.message_user(request, f"{count} car(s) marked as Featured.")

    @admin.action(description="Duplicate car (copy fields for fast entry)")
    def duplicate_cars(self, request: HttpRequest, queryset: QuerySet):
        duplicated_count = 0
        for car in queryset:
            car.pk = None
            car.id = None
            car.title = f"{car.title} (Copy)"
            car.slug = ""
            car.stock_number = None
            car.is_published = False
            car.save()
            duplicated_count += 1
        self.message_user(
            request,
            f"Successfully duplicated {duplicated_count} car(s). Please add photos and update stock numbers.",
        )


@admin.register(Brand)
class BrandAdmin(ModelAdmin):
    list_display = [
        "logo_preview",
        "name",
        "slug",
        "is_featured",
        "sort_order",
        "car_count",
    ]
    list_display_links = ["logo_preview", "name"]
    list_editable = ["is_featured", "sort_order"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}
    readonly_fields = ["logo_preview_large"]

    fieldsets = (
        (
            "Brand Details",
            {
                "fields": (
                    ("name", "slug"),
                    ("logo", "logo_preview_large"),
                    ("is_featured", "sort_order"),
                    "description",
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
    )

    def logo_preview(self, obj: Brand) -> str:
        if obj.logo:
            return format_html(
                '<div style="background: #111827; padding: 4px 8px; border-radius: 6px; display: inline-flex; align-items: center; justify-content: center; min-width: 48px; height: 32px; border: 1px solid #374151;">'
                '<img src="{}" style="max-height: 24px; max-width: 64px; object-fit: contain;" alt="{}">'
                "</div>",
                obj.logo.url,
                obj.name,
            )
        return format_html(
            '<div style="background: #1f2937; color: #9ca3af; font-size: 11px; padding: 4px 8px; border-radius: 6px; display: inline-block; border: 1px dashed #4b5563;">No logo</div>'
        )

    logo_preview.short_description = "Logo"

    def logo_preview_large(self, obj: Brand) -> str:
        if obj.logo:
            return format_html(
                '<div style="background: #0f172a; padding: 16px; border-radius: 8px; display: inline-block; border: 1px solid #334155;">'
                '<img src="{}" style="max-height: 80px; max-width: 200px; object-fit: contain; display: block;" alt="{}">'
                '<div style="margin-top: 8px; font-size: 11px; color: #94a3b8;">Uploaded file: {}</div>'
                "</div>",
                obj.logo.url,
                obj.name,
                obj.logo.name,
            )
        return format_html(
            '<div style="color: #94a3b8; font-size: 12px; font-style: italic;">No logo uploaded yet. Supported formats: PNG, SVG, WebP, JPG.</div>'
        )

    logo_preview_large.short_description = "Current Logo Preview"

    def car_count(self, obj: Brand) -> int:
        return obj.cars.count()

    car_count.short_description = "Cars"


@admin.register(CarModel)
class CarModelAdmin(ModelAdmin):
    list_display = ["name", "brand", "slug", "car_count"]
    list_filter = ["brand"]
    search_fields = ["name", "brand__name"]
    prepopulated_fields = {"slug": ("name",)}

    def car_count(self, obj: CarModel) -> int:
        return obj.cars.count()

    car_count.short_description = "Cars"


@admin.register(BodyType)
class BodyTypeAdmin(ModelAdmin):
    list_display = ["name", "slug", "icon", "sort_order", "car_count"]
    list_editable = ["sort_order"]
    search_fields = ["name", "description"]
    prepopulated_fields = {"slug": ("name",)}

    fieldsets = (
        (
            "Body Type Details",
            {
                "fields": (
                    ("name", "slug"),
                    ("icon", "sort_order"),
                    "description",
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
    )

    def car_count(self, obj: BodyType) -> int:
        return obj.cars.count()

    car_count.short_description = "Cars"


@admin.register(Feature)
class FeatureAdmin(ModelAdmin):
    list_display = ["name", "group", "slug"]
    list_filter = ["group"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}
