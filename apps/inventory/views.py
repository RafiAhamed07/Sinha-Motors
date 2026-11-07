from django.core.paginator import Paginator
from django.db.models import Count, F, Q
from django.utils.decorators import method_decorator
from django.views.generic import DetailView, ListView

from apps.core.cache_utils import cache_page_anonymous
from apps.inventory.models import BodyType, Brand, Car
from apps.leads.forms import InquiryForm


@method_decorator(cache_page_anonymous(timeout=120), name="dispatch")
class InventoryView(ListView):
    """Filterable, sortable car inventory with HTMX partial swaps and crawlable fallbacks."""

    model = Car
    paginate_by = 12

    def get_template_names(self):
        # Return partial grid fragment ONLY when explicitly requested by HTMX filter/pagination swaps
        if (
            self.request.headers.get("HX-Request")
            and not self.request.headers.get("HX-Boosted")
            and self.request.headers.get("HX-Target")
            in ["inventory-results", "inventory-grid"]
        ):
            return ["components/inventory_results.html"]
        return ["pages/inventory.html"]

    def get_queryset(self):
        qs = (
            Car.objects.filter(is_published=True)
            .select_related("brand", "model", "body_type")
            .prefetch_related("images")
        )

        params = self.request.GET

        # Brand filter
        brand_slug = params.get("brand")
        if brand_slug:
            qs = qs.filter(brand__slug=brand_slug)

        # Body type filter
        body_slug = params.get("body")
        if body_slug:
            qs = qs.filter(body_type__slug=body_slug)

        # Condition filter
        condition = params.get("condition")
        if condition:
            qs = qs.filter(condition=condition)

        # Fuel filter
        fuel = params.get("fuel")
        if fuel:
            qs = qs.filter(fuel=fuel)

        # Transmission filter
        transmission = params.get("transmission")
        if transmission:
            qs = qs.filter(transmission=transmission)

        # Availability / Status filter
        status = params.get("status")
        if status:
            qs = qs.filter(status=status)

        # Year range
        year_min = params.get("year_min")
        if year_min and year_min.isdigit():
            qs = qs.filter(year__gte=int(year_min))
        year_max = params.get("year_max")
        if year_max and year_max.isdigit():
            qs = qs.filter(year__lte=int(year_max))

        # Price range (in BDT)
        price_min = params.get("price_min")
        if price_min:
            try:
                qs = qs.filter(price_bdt__gte=float(price_min))
            except ValueError:
                pass
        price_max = params.get("price_max")
        if price_max:
            try:
                qs = qs.filter(price_bdt__lte=float(price_max))
            except ValueError:
                pass

        # Mileage max
        mileage_max = params.get("mileage_max")
        if mileage_max and mileage_max.isdigit():
            qs = qs.filter(mileage_km__lte=int(mileage_max))

        # Free-text keyword search
        q = params.get("q")
        if q:
            q_clean = q.strip()
            qs = qs.filter(
                Q(title__icontains=q_clean)
                | Q(brand__name__icontains=q_clean)
                | Q(model__name__icontains=q_clean)
                | Q(trim__icontains=q_clean)
                | Q(short_description__icontains=q_clean)
                | Q(description__icontains=q_clean)
            )

        # Sorting
        sort = params.get("sort", "newest")
        if sort == "price_asc":
            qs = qs.order_by(F("price_bdt").asc(nulls_last=True), "-published_at")
        elif sort == "price_desc":
            qs = qs.order_by(F("price_bdt").desc(nulls_last=True), "-published_at")
        elif sort == "year_desc":
            qs = qs.order_by("-year", "-published_at")
        elif sort == "mileage_asc":
            qs = qs.order_by("mileage_km", "-published_at")
        else:
            # default: newest
            qs = qs.order_by("-is_featured", "-published_at", "-created_at")

        return qs

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Facet metadata for filter sidebars
        context["brands"] = (
            Brand.objects.annotate(
                car_count=Count("cars", filter=Q(cars__is_published=True))
            )
            .filter(car_count__gt=0)
            .order_by("name")
        )

        context["body_types"] = (
            BodyType.objects.annotate(
                car_count=Count("cars", filter=Q(cars__is_published=True))
            )
            .filter(car_count__gt=0)
            .order_by("name")
        )

        context["conditions"] = Car.CONDITION_CHOICES
        context["fuels"] = Car.FUEL_CHOICES
        context["transmissions"] = Car.TRANSMISSION_CHOICES
        context["statuses"] = Car.STATUS_CHOICES

        # Pass active filters
        context["filters"] = {
            "brand": self.request.GET.get("brand", ""),
            "body": self.request.GET.get("body", ""),
            "condition": self.request.GET.get("condition", ""),
            "fuel": self.request.GET.get("fuel", ""),
            "transmission": self.request.GET.get("transmission", ""),
            "status": self.request.GET.get("status", ""),
            "year_min": self.request.GET.get("year_min", ""),
            "year_max": self.request.GET.get("year_max", ""),
            "price_min": self.request.GET.get("price_min", ""),
            "price_max": self.request.GET.get("price_max", ""),
            "mileage_max": self.request.GET.get("mileage_max", ""),
            "q": self.request.GET.get("q", ""),
            "sort": self.request.GET.get("sort", "newest"),
        }

        # Query string without page parameter for pagination links
        query_dict = self.request.GET.copy()
        if "page" in query_dict:
            del query_dict["page"]
        context["query_string"] = query_dict.urlencode()

        return context


@method_decorator(cache_page_anonymous(timeout=120), name="dispatch")
class CarDetailView(DetailView):
    """Car detail page featuring gallery, lightbox, specifications, and WhatsApp CTA."""

    model = Car
    template_name = "pages/car_detail.html"
    context_object_name = "car"

    def get_queryset(self):
        return (
            Car.objects.filter(is_published=True)
            .select_related("brand", "model", "body_type")
            .prefetch_related("images", "features", "extra_specs")
        )

    def get_object(self, queryset=None):
        car = super().get_object(queryset=queryset)
        # Increment view count
        Car.objects.filter(pk=car.pk).update(view_count=F("view_count") + 1)
        return car

    def render_to_response(self, context, **response_kwargs):
        response = super().render_to_response(context, **response_kwargs)
        if (
            self.object
            and hasattr(self.object, "updated_at")
            and self.object.updated_at
        ):
            from django.utils.http import http_date

            last_modified_ts = int(self.object.updated_at.timestamp())
            response.headers["Last-Modified"] = http_date(last_modified_ts)
            response.headers["ETag"] = f'"{self.object.pk}-{last_modified_ts}"'
        return response

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        car = self.object

        # Similar vehicles (same brand or body type)
        similar_cars = (
            Car.objects.filter(is_published=True)
            .exclude(pk=car.pk)
            .filter(Q(brand=car.brand) | Q(body_type=car.body_type))
            .select_related("brand", "model", "body_type")
            .prefetch_related("images")
            .order_by("-published_at")[:3]
        )
        if not similar_cars:
            similar_cars = (
                Car.objects.filter(is_published=True)
                .exclude(pk=car.pk)
                .select_related("brand", "model", "body_type")
                .prefetch_related("images")
                .order_by("-published_at")[:3]
            )

        # Features grouped by group category
        features_by_group = {}
        for feature in car.features.all():
            group_label = feature.get_group_display()
            features_by_group.setdefault(group_label, []).append(feature)

        # Extra specs grouped by group category
        extra_specs_by_group = {}
        for spec in car.extra_specs.all():
            extra_specs_by_group.setdefault(spec.group, []).append(spec)

        # Extract YouTube embed ID if youtube_url is present
        youtube_id = ""
        if car.youtube_url:
            import re

            match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11})", car.youtube_url)
            if match:
                youtube_id = match.group(1)

        context.update(
            {
                "similar_cars": similar_cars,
                "features_by_group": features_by_group,
                "extra_specs_by_group": extra_specs_by_group,
                "youtube_id": youtube_id,
                "whatsapp_car_url": car.get_whatsapp_url(self.request),
                "inquiry_form": InquiryForm(initial={"car": car}),
            }
        )
        return context


class BrandDetailView(DetailView):
    """SEO Brand landing page (e.g. /brands/toyota/)."""

    model = Brand
    template_name = "pages/brand_detail.html"
    context_object_name = "brand"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        brand = self.object

        car_list = (
            brand.cars.filter(is_published=True)
            .select_related("brand", "model", "body_type")
            .prefetch_related("images")
            .order_by("-is_featured", "-published_at")
        )

        paginator = Paginator(car_list, 12)
        page_num = self.request.GET.get("page", 1)
        page_obj = paginator.get_page(page_num)

        context["page_obj"] = page_obj
        context["cars"] = page_obj.object_list
        context["total_cars"] = car_list.count()
        return context


class BodyTypeDetailView(DetailView):
    """SEO Body Type landing page (e.g. /cars/body/suv/)."""

    model = BodyType
    template_name = "pages/body_type_detail.html"
    context_object_name = "body_type"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        body_type = self.object

        car_list = (
            body_type.cars.filter(is_published=True)
            .select_related("brand", "model", "body_type")
            .prefetch_related("images")
            .order_by("-is_featured", "-published_at")
        )

        paginator = Paginator(car_list, 12)
        page_num = self.request.GET.get("page", 1)
        page_obj = paginator.get_page(page_num)

        context["page_obj"] = page_obj
        context["cars"] = page_obj.object_list
        context["total_cars"] = car_list.count()
        return context
