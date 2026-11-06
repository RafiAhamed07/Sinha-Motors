from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views.decorators.http import require_http_methods

from apps.inventory.models import Car
from apps.leads.forms import ContactForm, InquiryForm, SellCarForm
from apps.leads.security import check_rate_limit
from apps.leads.services import create_lead, get_lead_whatsapp_url


@require_http_methods(["GET", "POST"])
def contact_submit_view(request: HttpRequest) -> HttpResponse:
    """Handle contact message submissions with HTMX and rate-limiting."""
    if request.method == "GET":
        form = ContactForm()
        return render(request, "leads/contact_form.html", {"form": form})

    # Rate limiting
    allowed, rate_msg = check_rate_limit(request)
    if not allowed:
        form = ContactForm(request.POST)
        form.add_error(None, rate_msg)
        return render(
            request,
            "leads/contact_form.html",
            {"form": form},
            status=429 if not request.headers.get("HX-Request") else 200,
        )

    form = ContactForm(request.POST)
    if form.is_valid():
        lead = create_lead(
            form.cleaned_data,
            lead_type="contact",
            request=request,
        )
        wa_url = get_lead_whatsapp_url(lead, request=request)
        return render(
            request,
            "leads/success_state.html",
            {
                "lead": lead,
                "wa_url": wa_url,
                "heading": "Message Received!",
                "message": (
                    f"Thank you, {lead.name}. Our showroom team has received your message "
                    f"and will reach out via phone ({lead.phone}) shortly."
                ),
                "wa_cta_label": "Continue on WhatsApp",
            },
        )

    return render(
        request,
        "leads/contact_form.html",
        {"form": form},
        status=422 if not request.headers.get("HX-Request") else 200,
    )


@require_http_methods(["GET", "POST"])
def inquiry_submit_view(request: HttpRequest) -> HttpResponse:
    """Handle vehicle inquiry and test-drive requests."""
    car_id = request.GET.get("car") or request.POST.get("car")
    car = None
    if car_id:
        try:
            car = Car.objects.filter(is_published=True).get(pk=car_id)
        except (Car.DoesNotExist, ValueError):
            car = None

    if request.method == "GET":
        initial = {}
        if car:
            initial["car"] = car
        if request.GET.get("type"):
            initial["type"] = request.GET.get("type")
        form = InquiryForm(initial=initial)
        return render(
            request,
            "leads/inquiry_form.html",
            {"form": form, "car": car},
        )

    allowed, rate_msg = check_rate_limit(request)
    if not allowed:
        form = InquiryForm(request.POST)
        form.add_error(None, rate_msg)
        return render(
            request,
            "leads/inquiry_form.html",
            {"form": form, "car": car},
            status=429 if not request.headers.get("HX-Request") else 200,
        )

    form = InquiryForm(request.POST)
    if form.is_valid():
        lead_type = form.cleaned_data.get("type", "inquiry")
        lead = create_lead(
            form.cleaned_data,
            lead_type=lead_type,
            request=request,
        )
        wa_url = get_lead_whatsapp_url(lead, request=request)

        if lead_type == "test_drive":
            heading = "Test Drive Booked!"
            msg = (
                f"Thank you, {lead.name}. We've received your test drive request "
                f"for {lead.car.title if lead.car else 'the vehicle'}. "
                "Our team will call you to confirm your schedule."
            )
        else:
            heading = "Inquiry Received!"
            msg = (
                f"Thank you, {lead.name}. We have logged your inquiry for "
                f"{lead.car.title if lead.car else 'our inventory'}. "
                "A sales consultant will contact you promptly."
            )

        return render(
            request,
            "leads/success_state.html",
            {
                "lead": lead,
                "wa_url": wa_url,
                "heading": heading,
                "message": msg,
                "wa_cta_label": "Chat with Sales on WhatsApp",
            },
        )

    return render(
        request,
        "leads/inquiry_form.html",
        {"form": form, "car": car},
        status=422 if not request.headers.get("HX-Request") else 200,
    )


@require_http_methods(["GET", "POST"])
def sell_car_submit_view(request: HttpRequest) -> HttpResponse:
    """Handle 'Sell Your Car' requests with photo uploads."""
    if request.method == "GET":
        form = SellCarForm()
        return render(request, "leads/sell_car_form.html", {"form": form})

    allowed, rate_msg = check_rate_limit(request)
    if not allowed:
        form = SellCarForm(request.POST, request.FILES)
        form.add_error(None, rate_msg)
        return render(
            request,
            "leads/sell_car_form.html",
            {"form": form},
            status=429 if not request.headers.get("HX-Request") else 200,
        )

    form = SellCarForm(request.POST, request.FILES)
    photos = []
    if form.is_valid():
        try:
            raw_photos = request.FILES.getlist("photos")
            photos = form.clean_photos_list(raw_photos)
        except Exception as e:
            form.add_error(None, str(e))

    if form.is_valid() and not form.errors:
        lead = create_lead(
            form.cleaned_data,
            lead_type="sell_car",
            request=request,
            photos=photos,
        )
        wa_url = get_lead_whatsapp_url(lead, request=request)
        return render(
            request,
            "leads/success_state.html",
            {
                "lead": lead,
                "wa_url": wa_url,
                "heading": "Valuation Request Submitted!",
                "message": (
                    f"Thank you, {lead.name}. Our valuation specialists will review "
                    f"your {lead.sell_year} {lead.sell_brand} {lead.sell_model} "
                    "and contact you with an offer and inspection schedule."
                ),
                "wa_cta_label": "Send Photos / Follow-up on WhatsApp",
            },
        )

    return render(
        request,
        "leads/sell_car_form.html",
        {"form": form},
        status=422 if not request.headers.get("HX-Request") else 200,
    )
