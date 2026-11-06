import csv

from django.contrib import admin
from django.http import HttpRequest, HttpResponse
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline

from apps.core.utils import build_lead_whatsapp_url, clean_phone_number
from apps.leads.models import Lead, SellCarPhoto


def get_new_leads_badge(request: HttpRequest) -> str:
    """Callback for Unfold sidebar badge showing count of unhandled new leads."""
    try:
        count = Lead.objects.filter(status="new").count()
        return str(count) if count > 0 else ""
    except Exception:
        return ""


class SellCarPhotoInline(TabularInline):
    model = SellCarPhoto
    extra = 0
    readonly_fields = ["thumbnail_preview"]
    fields = ["image", "thumbnail_preview"]

    def thumbnail_preview(self, obj: SellCarPhoto) -> str:
        if obj.image:
            return format_html(
                '<a href="{}" target="_blank">'
                '<img src="{}" style="width: 80px; height: 60px; object-fit: cover; border-radius: 6px; border: 1px solid #334155;" alt="Vehicle photo">'
                "</a>",
                obj.image.url,
                obj.image.url,
            )
        return format_html('<span style="color: #94a3b8;">No image</span>')

    thumbnail_preview.short_description = "Preview"


@admin.register(Lead)
class LeadAdmin(ModelAdmin):
    inlines = [SellCarPhotoInline]

    list_display = [
        "name",
        "phone_with_actions",
        "type_badge",
        "status_badge",
        "car_or_details",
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
        "message",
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
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 9999px; font-size: 11px; font-weight: 600; display: inline-block;">{}</span>',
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
            '<span style="background-color: {}; color: white; padding: 3px 10px; border-radius: 9999px; font-size: 11px; font-weight: 600; display: inline-block;">{}</span>',
            color,
            obj.get_status_display(),
        )

    status_badge.short_description = "Status"

    def phone_with_actions(self, obj: Lead) -> str:
        clean = clean_phone_number(obj.phone)
        wa_url = build_lead_whatsapp_url(obj)
        return format_html(
            '<span style="font-weight: 500;">{}</span> '
            '<span style="margin-left: 8px; white-space: nowrap;">'
            '<a href="{}" target="_blank" rel="noopener" style="background: #16a34a; color: white; padding: 2px 7px; border-radius: 4px; font-size: 11px; text-decoration: none; font-weight: 600;" title="Reply on WhatsApp">💬 WA</a> '
            '<a href="tel:{}" style="background: #2563eb; color: white; padding: 2px 7px; border-radius: 4px; font-size: 11px; text-decoration: none; font-weight: 600;" title="Call Phone">📞 Call</a>'
            "</span>",
            obj.phone,
            wa_url,
            clean,
        )

    phone_with_actions.short_description = "Phone & Quick Actions"

    def car_or_details(self, obj: Lead) -> str:
        if obj.car:
            return format_html(
                '<a href="/cars/{}/" target="_blank" style="color: #3b82f6; text-decoration: underline; font-weight: 500;">{}</a>',
                obj.car.slug,
                obj.car.title,
            )
        elif obj.type == "sell_car":
            car_info = (
                f"{obj.sell_year or ''} {obj.sell_brand or ''} {obj.sell_model or ''}".strip()
                or "Sell Request"
            )
            photo_count = obj.photos.count()
            suffix = f" ({photo_count} photos)" if photo_count else ""
            return format_html(
                '<span style="color: #d97706; font-weight: 500;">{}{}</span>',
                car_info,
                suffix,
            )
        elif obj.message:
            short_msg = (
                obj.message[:40] + "..." if len(obj.message) > 40 else obj.message
            )
            return format_html(
                '<span style="color: #94a3b8; font-size: 12px;">{}</span>',
                short_msg,
            )
        return "-"

    car_or_details.short_description = "Vehicle / Subject"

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
            [
                "ID",
                "Type",
                "Name",
                "Phone",
                "Email",
                "Status",
                "Vehicle",
                "Sell Brand",
                "Sell Model",
                "Sell Year",
                "Sell Price",
                "Message",
                "Created At",
            ]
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
                    lead.sell_brand,
                    lead.sell_model,
                    lead.sell_year or "",
                    lead.sell_expected_price or "",
                    lead.message,
                    lead.created_at.strftime("%Y-%m-%d %H:%M"),
                ]
            )
        return response
