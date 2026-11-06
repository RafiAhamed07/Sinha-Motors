from django import forms

from apps.inventory.models import Car


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.FileField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        single_file_clean = super().clean
        if isinstance(data, (list, tuple)):
            result = [single_file_clean(d, initial) for d in data]
        else:
            result = single_file_clean(data, initial)
        return result


class CarAdminForm(forms.ModelForm):
    bulk_images = MultipleFileField(
        required=False,
        help_text="Select multiple photos at once (desktop or mobile) to bulk-upload to the gallery.",
    )

    class Meta:
        model = Car
        fields = [
            "title",
            "slug",
            "brand",
            "model",
            "trim",
            "year",
            "body_type",
            "price_bdt",
            "price_note",
            "original_price_bdt",
            "condition",
            "status",
            "stock_number",
            "mileage_km",
            "fuel",
            "transmission",
            "engine_cc",
            "power_hp",
            "drive",
            "color_exterior",
            "color_interior",
            "seats",
            "doors",
            "owners_count",
            "registration_year",
            "registration_city",
            "chassis_last4",
            "auction_grade",
            "origin_country",
            "short_description",
            "description",
            "features",
            "youtube_url",
            "is_published",
            "published_at",
            "is_featured",
            "is_new_arrival",
            "is_demo",
            "meta_title",
            "meta_description",
            "og_image",
            "canonical_override",
            "noindex",
        ]
