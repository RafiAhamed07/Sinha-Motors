import csv

from django.contrib import admin
from django.http import HttpRequest, HttpResponse
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline

from apps.core.utils import clean_phone_number, whatsapp_link
from apps.leads.models import Lead, SellCarPhoto


class SellCarPhotoInline(TabularInline):
    model = SellCarPhoto
    extra = 0
    readonly_fields = ["thumbnail_preview"]
    fields = ["image", "thumbnail_preview"]

    def thumbnail_preview(self, obj: SellCarPhoto) -> str:
        if obj.image:
            return format_html(
                '<img src="{}" style="width: 80px; height: 60px; object-fit: cover; border-radius: 4px;" alt="Vehicle photo">',
                obj.image.url,
            )
        return format_html('<span style="color: #999;">No image</span>')

    thumbnail_preview.short_description = "Preview"


@admin.register(Lead)
class LeadAdmin(ModelAdmin):
    inlines = [SellCarPhotoInline]

    list_display = [
        "name",
        "phone_with_actions",
        "type_badge",
        "status_badge",
        "car_link",
        "created_at",
    ]
    list_filter = ["status", "type", "created_at"]
    search_fields = [
        "name",
        "phone",
        "email",
        "notes",
        "sell_brand",
        "sell_model",
    ]
    readonly_fields = [
        "created_at",
        "updated_at",
        "ip_hash",
        "source_url",
        "utm_source",
        "utm_medium",
        "utm_campaign",
        "utm_term",
        "utm_content",
    ]
    actions = ["mark_contacted", "mark_won", "mark_lost", "export_as_csv"]

    fieldsets = (
        (
            "Contact Information",
            {
                "fields": (
                    ("name", "phone"),
                    ("email", "type"),
                    ("status", "assigned_to"),
                    "preferred_date",
                ),
            },
        ),
        (
            "Vehicle & Inquiry Details",
            {
                "fields": (
                    "car",
                    "message",
                    "notes",
                ),
            },
        ),
        (
            "Sell Your Car Submission",
            {
                "classes": ("collapse",),
                "fields": (
                    ("sell_brand", "sell_model"),
                    ("sell_year", "sell_mileage"),
                    "sell_expected_price",
                ),
            },
        ),
        (
            "Marketing & Source Tracking",
            {
                "classes": ("collapse",),
                "fields": (
                    "source_url",
                    ("utm_source", "utm_medium", "utm_campaign"),
                    ("utm_term", "utm_content"),
                    "ip_hash",
                    ("created_at", "updated_at"),
                ),
            },
        ),
    )

    def type_badge(self, obj: Lead) -> str:
        colors = {
            "contact": "#4b5563",
            "inquiry": "#2563eb",
            "test_drive": "#7c3aed",
            "sell_car": "#d97706",
            "finance": "#059669",
        }
        color = colors.get(obj.type, "#6b7280")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">{}</span>',
            color,
            obj.get_type_display(),
        )

    type_badge.short_description = "Type"

    def status_badge(self, obj: Lead) -> str:
        colors = {
            "new": "#dc2626",
            "contacted": "#2563eb",
            "won": "#16a34a",
            "lost": "#6b7280",
        }
        color = colors.get(obj.status, "#6b7280")
        return format_html(
            '<span style="background-color: {}; color: white; padding: 2px 8px; border-radius: 9999px; font-size: 11px; font-weight: 600;">{}</span>',
            color,
            obj.get_status_display(),
        )

    status_badge.short_description = "Status"

    def phone_with_actions(self, obj: Lead) -> str:
        clean = clean_phone_number(obj.phone)
        msg = f"Hello {obj.name}, thank you for contacting Sinha Motors."
        wa_url = whatsapp_link(text=msg, number=clean)
        return format_html(
            "<span>{}</span> "
            '<span style="margin-left: 6px;">'
            '<a href="{}" target="_blank" rel="noopener" style="color: #16a34a; font-weight: 600; text-decoration: none;" title="Chat on WhatsApp">💬 WA</a> | '
            '<a href="tel:{}" style="color: #2563eb; text-decoration: none;" title="Call Customer">📞 Call</a>'
            "</span>",
            obj.phone,
            wa_url,
            clean,
        )

    phone_with_actions.short_description = "Phone & Quick Actions"

    def car_link(self, obj: Lead) -> str:
        if obj.car:
            return format_html(
                '<a href="/cars/{}/" target="_blank" style="color: #2563eb; text-decoration: underline;">{}</a>',
                obj.car.slug,
                obj.car.title,
            )
        return "-"

    car_link.short_description = "Car"

    @admin.action(description="Mark selected leads as Contacted")
    def mark_contacted(self, request: HttpRequest, queryset):
        count = queryset.update(status="contacted")
        self.message_user(request, f"{count} lead(s) marked as Contacted.")

    @admin.action(description="Mark selected leads as Won")
    def mark_won(self, request: HttpRequest, queryset):
        count = queryset.update(status="won")
        self.message_user(request, f"{count} lead(s) marked as Won.")

    @admin.action(description="Mark selected leads as Lost")
    def mark_lost(self, request: HttpRequest, queryset):
        count = queryset.update(status="lost")
        self.message_user(request, f"{count} lead(s) marked as Lost.")

    @admin.action(description="Export selected leads to CSV")
    def export_as_csv(self, request: HttpRequest, queryset):
        response = HttpResponse(content_type="text/csv")
        response["Content-Disposition"] = (
            'attachment; filename="sinha_motors_leads.csv"'
        )
        writer = csv.writer(response)
        writer.writerow(
            ["ID", "Type", "Name", "Phone", "Email", "Status", "Car", "Created At"]
        )
        for lead in queryset:
            writer.writerow(
                [
                    lead.id,
                    lead.get_type_display(),
                    lead.name,
                    lead.phone,
                    lead.email,
                    lead.get_status_display(),
                    lead.car.title if lead.car else "",
                    lead.created_at.strftime("%Y-%m-%d %H:%M"),
                ]
            )
        return response
