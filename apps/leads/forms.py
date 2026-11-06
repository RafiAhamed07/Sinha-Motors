import os
import re

from django import forms
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import UploadedFile

from apps.inventory.models import Car
from apps.leads.security import make_time_trap_token, verify_time_trap

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}
MAX_IMAGE_FILE_SIZE = 8 * 1024 * 1024  # 8 MB
MAX_PHOTOS_COUNT = 5


class BaseLeadForm(forms.Form):
    """Base form providing honeypot, time-trap verification, and contact validation."""

    # Anti-bot honeypot field (hidden from real users via CSS)
    website_url_hp = forms.CharField(
        required=False,
        widget=forms.TextInput(
            attrs={
                "tabindex": "-1",
                "autocomplete": "off",
                "style": "display:none !important; position:absolute; left:-9999px;",
                "aria-hidden": "true",
            }
        ),
    )

    # Time trap token
    time_token = forms.CharField(
        required=False,
        widget=forms.HiddenInput(),
    )

    name = forms.CharField(
        max_length=120,
        label="Full Name",
        widget=forms.TextInput(
            attrs={
                "placeholder": "Your Full Name",
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
                "required": True,
            }
        ),
    )

    phone = forms.CharField(
        max_length=30,
        label="Phone / WhatsApp Number",
        widget=forms.TextInput(
            attrs={
                "placeholder": "e.g. +880 1711-104469 or 017XXXXXXXX",
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
                "required": True,
            }
        ),
    )

    email = forms.EmailField(
        required=False,
        label="Email Address (Optional)",
        widget=forms.EmailInput(
            attrs={
                "placeholder": "name@example.com (optional)",
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
            }
        ),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.is_bound:
            self.fields["time_token"].initial = make_time_trap_token()

    def clean_website_url_hp(self) -> str:
        value = self.cleaned_data.get("website_url_hp")
        if value:
            raise ValidationError("Spam detected.")
        return value

    def clean_phone(self) -> str:
        phone = self.cleaned_data.get("phone", "").strip()
        digits = re.sub(r"\D", "", phone)
        if len(digits) < 8:
            raise ValidationError(
                "Please enter a valid phone number (at least 8 digits)."
            )
        return phone

    def clean(self):
        cleaned_data = super().clean()

        # Verify time-trap
        time_token = cleaned_data.get("time_token")
        valid, err_msg = verify_time_trap(time_token)
        if not valid:
            raise ValidationError(err_msg)

        return cleaned_data


class ContactForm(BaseLeadForm):
    """General contact form for /contact/ page."""

    message = forms.CharField(
        required=True,
        label="Message",
        widget=forms.Textarea(
            attrs={
                "placeholder": "How can our showroom team assist you with vehicle selection, paperwork, or inquiries?",
                "rows": 4,
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors resize-y",
                "required": True,
            }
        ),
    )


class InquiryForm(BaseLeadForm):
    """Vehicle detail inquiry or test-drive booking form."""

    type = forms.ChoiceField(
        choices=[
            ("inquiry", "Vehicle Inquiry"),
            ("test_drive", "Book a Test Drive"),
            ("finance", "Financing / EMI Guidance"),
        ],
        initial="inquiry",
        label="Inquiry Type",
        widget=forms.Select(
            attrs={
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
            }
        ),
    )

    car = forms.ModelChoiceField(
        queryset=Car.objects.filter(is_published=True),
        required=False,
        widget=forms.HiddenInput(),
    )

    preferred_date = forms.DateField(
        required=False,
        label="Preferred Showroom Visit Date (Optional)",
        widget=forms.DateInput(
            attrs={
                "type": "date",
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
            }
        ),
    )

    message = forms.CharField(
        required=False,
        label="Notes or Specific Questions (Optional)",
        widget=forms.Textarea(
            attrs={
                "placeholder": "Any specific questions regarding vehicle condition, package, price negotiation, or timing?",
                "rows": 3,
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors resize-y",
            }
        ),
    )


class SellCarForm(BaseLeadForm):
    """'Sell Your Car' or Trade-in evaluation request form with up to 5 photos."""

    sell_brand = forms.CharField(
        max_length=100,
        label="Vehicle Brand",
        widget=forms.TextInput(
            attrs={
                "placeholder": "e.g. Toyota, Honda, Nissan, Mitsubishi",
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
                "required": True,
            }
        ),
    )

    sell_model = forms.CharField(
        max_length=100,
        label="Vehicle Model",
        widget=forms.TextInput(
            attrs={
                "placeholder": "e.g. Premio, Harrier, Vezel, Prado",
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
                "required": True,
            }
        ),
    )

    sell_year = forms.IntegerField(
        min_value=1990,
        max_value=2030,
        label="Model Year",
        widget=forms.NumberInput(
            attrs={
                "placeholder": "e.g. 2018",
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
                "required": True,
            }
        ),
    )

    sell_mileage = forms.IntegerField(
        min_value=0,
        required=False,
        label="Current Mileage (km)",
        widget=forms.NumberInput(
            attrs={
                "placeholder": "e.g. 45000",
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
            }
        ),
    )

    sell_expected_price = forms.DecimalField(
        max_digits=12,
        decimal_places=2,
        required=False,
        label="Expected Price in BDT (Optional)",
        widget=forms.NumberInput(
            attrs={
                "placeholder": "e.g. 2850000",
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors",
            }
        ),
    )

    message = forms.CharField(
        required=False,
        label="Vehicle Details & Condition (Optional)",
        widget=forms.Textarea(
            attrs={
                "placeholder": "Registration year, package, exterior/interior condition, service history...",
                "rows": 3,
                "class": "w-full px-4 py-3 rounded-xl bg-ink-950 border border-ink-800 text-white placeholder-silver-300/50 text-sm focus:outline-none focus:border-brand-red-500 focus:ring-1 focus:ring-brand-red-500 transition-colors resize-y",
            }
        ),
    )

    def clean_photos_list(self, files: list[UploadedFile]) -> list[UploadedFile]:
        """Validate uploaded files list (<= 5 files, <= 8MB, valid image extensions)."""
        if not files:
            return []

        if len(files) > MAX_PHOTOS_COUNT:
            raise ValidationError(
                f"You can upload a maximum of {MAX_PHOTOS_COUNT} photos (you selected {len(files)})."
            )

        for file in files:
            ext = os.path.splitext(file.name)[1].lower()
            if ext not in ALLOWED_IMAGE_EXTENSIONS:
                raise ValidationError(
                    f"Unsupported file format for '{file.name}'. Allowed formats: JPG, PNG, WebP."
                )
            if file.size > MAX_IMAGE_FILE_SIZE:
                raise ValidationError(
                    f"Photo '{file.name}' exceeds the 8 MB size limit."
                )

        return files
