import json
from typing import Any

from django.utils.safestring import mark_safe


def get_base_url(request=None) -> str:
    if request:
        return f"{request.scheme}://{request.get_host()}"
    return "https://sinhamotors.com"


def build_autodealer_schema(site_settings, request=None) -> dict[str, Any]:
    base_url = get_base_url(request)
    logo_url = (
        request.build_absolute_uri(site_settings.logo.url)
        if (site_settings and site_settings.logo and request)
        else (
            site_settings.logo.url
            if site_settings and site_settings.logo
            else f"{base_url}/static/img/logo.png"
        )
    )
    og_image_url = (
        request.build_absolute_uri(site_settings.og_default_image.url)
        if (site_settings and site_settings.og_default_image and request)
        else (
            site_settings.og_default_image.url
            if site_settings and site_settings.og_default_image
            else logo_url
        )
    )

    same_as = []
    if site_settings:
        for url in [
            site_settings.facebook_url,
            site_settings.instagram_url,
            site_settings.youtube_url,
            site_settings.linkedin_url,
            site_settings.tiktok_url,
        ]:
            if url:
                same_as.append(url)

    schema: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "AutoDealer",
        "@id": f"{base_url}/#autodealer",
        "name": site_settings.site_name if site_settings else "Sinha Motors",
        "description": (
            site_settings.tagline if site_settings else "Drive Your Next Chapter"
        ),
        "url": base_url,
        "logo": logo_url,
        "image": og_image_url,
        "telephone": (
            site_settings.whatsapp_number if site_settings else "+8801711104469"
        ),
        "priceRange": "৳৳৳",
        "address": {
            "@type": "PostalAddress",
            "streetAddress": (
                site_settings.address
                if site_settings and site_settings.address
                else "Plot no, 248 Rd No. 14 Baridhara J Block, Dhaka 1229"
            ),
            "addressLocality": "Dhaka",
            "postalCode": "1229",
            "addressCountry": "BD",
        },
        "geo": {
            "@type": "GeoCoordinates",
            "latitude": (
                float(site_settings.latitude or 23.803896)
                if site_settings
                else 23.803896
            ),
            "longitude": (
                float(site_settings.longitude or 90.423477)
                if site_settings
                else 90.423477
            ),
        },
        "openingHoursSpecification": {
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": [
                "Saturday",
                "Sunday",
                "Monday",
                "Tuesday",
                "Wednesday",
                "Thursday",
            ],
            "opens": "10:00",
            "closes": "20:00",
        },
    }

    if site_settings and site_settings.google_maps_url:
        schema["hasMap"] = site_settings.google_maps_url
    if same_as:
        schema["sameAs"] = same_as

    return schema


def build_website_schema(site_settings, request=None) -> dict[str, Any]:
    base_url = get_base_url(request)
    return {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": f"{base_url}/#website",
        "name": site_settings.site_name if site_settings else "Sinha Motors",
        "url": base_url,
        "potentialAction": {
            "@type": "SearchAction",
            "target": f"{base_url}/cars/?q={{search_term_string}}",
            "query-input": "required name=search_term_string",
        },
    }


def build_vehicle_schema(car, site_settings, request=None) -> dict[str, Any]:
    base_url = get_base_url(request)
    car_url = (
        request.build_absolute_uri(car.get_absolute_url())
        if request
        else f"{base_url}{car.get_absolute_url()}"
    )

    images: list[str] = []
    for img in car.images.all():
        if img.image:
            images.append(
                request.build_absolute_uri(img.image.url) if request else img.image.url
            )
    if not images and car.cover_image and car.cover_image.image:
        images.append(
            request.build_absolute_uri(car.cover_image.image.url)
            if request
            else car.cover_image.image.url
        )

    availability_map = {
        "available": "https://schema.org/InStock",
        "reserved": "https://schema.org/PreOrder",
        "sold": "https://schema.org/SoldOut",
        "coming_soon": "https://schema.org/PreOrder",
    }
    availability = availability_map.get(car.status, "https://schema.org/InStock")

    condition_url = (
        "https://schema.org/NewCondition"
        if car.condition == "new"
        else "https://schema.org/UsedCondition"
    )

    schema: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "Vehicle",
        "@id": car_url,
        "name": car.title,
        "description": car.get_meta_description(),
        "url": car_url,
        "vehicleModelDate": str(car.year),
        "itemCondition": condition_url,
        "mileageFromOdometer": {
            "@type": "QuantitativeValue",
            "value": car.mileage_km,
            "unitCode": "KMT",
        },
        "offers": {
            "@type": "Offer",
            "priceCurrency": "BDT",
            "price": str(int(car.price_bdt)) if car.price_bdt else "0",
            "availability": availability,
            "url": car_url,
            "seller": {
                "@type": "AutoDealer",
                "name": site_settings.site_name if site_settings else "Sinha Motors",
                "telephone": (
                    site_settings.whatsapp_number if site_settings else "+8801711104469"
                ),
                "url": base_url,
            },
        },
    }

    if images:
        schema["image"] = images

    if car.brand:
        schema["brand"] = {"@type": "Brand", "name": car.brand.name}
    if car.model:
        schema["model"] = car.model.name
    if car.body_type:
        schema["bodyType"] = car.body_type.name
    if car.color_exterior:
        schema["color"] = car.color_exterior
    if car.color_interior:
        schema["vehicleInteriorColor"] = car.color_interior
    if car.transmission:
        schema["vehicleTransmission"] = (
            car.get_transmission_display()
            if hasattr(car, "get_transmission_display")
            else car.transmission
        )
    if car.fuel:
        schema["fuelType"] = (
            car.get_fuel_display() if hasattr(car, "get_fuel_display") else car.fuel
        )
    if car.doors:
        schema["numberOfDoors"] = car.doors
    if car.seats:
        schema["seatingCapacity"] = car.seats
    if car.stock_number:
        schema["vehicleIdentificationNumber"] = car.stock_number
    if car.engine_cc:
        schema["vehicleEngine"] = {
            "@type": "EngineSpecification",
            "engineDisplacement": f"{car.engine_cc} cc",
        }

    return schema


def build_itemlist_schema(name: str, items: list[Any], request=None) -> dict[str, Any]:
    base_url = get_base_url(request)
    elements = []
    for i, item in enumerate(items):
        url = (
            request.build_absolute_uri(item.get_absolute_url())
            if request
            else f"{base_url}{item.get_absolute_url()}"
        )
        elements.append(
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": getattr(item, "title", str(item)),
                "url": url,
            }
        )

    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": name,
        "numberOfItems": len(items),
        "itemListElement": elements,
    }


def build_breadcrumb_schema(
    breadcrumbs: list[tuple[str, str]], request=None
) -> dict[str, Any]:
    base_url = get_base_url(request)
    elements = []
    for i, (label, path) in enumerate(breadcrumbs):
        if path.startswith("http"):
            full_url = path
        elif request:
            full_url = request.build_absolute_uri(path)
        else:
            full_url = f"{base_url}{path}"
        elements.append(
            {
                "@type": "ListItem",
                "position": i + 1,
                "name": label,
                "item": full_url,
            }
        )

    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": elements,
    }


def build_faq_schema(faqs: list[Any]) -> dict[str, Any]:
    entities = []
    for f in faqs:
        q = getattr(f, "question", None) or (
            f.get("question") if isinstance(f, dict) else None
        )
        a = getattr(f, "answer", None) or (
            f.get("answer") if isinstance(f, dict) else None
        )
        if q and a:
            entities.append(
                {
                    "@type": "Question",
                    "name": q,
                    "acceptedAnswer": {"@type": "Answer", "text": a},
                }
            )

    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": entities,
    }


def build_article_schema(post, site_settings, request=None) -> dict[str, Any]:
    base_url = get_base_url(request)
    post_url = (
        request.build_absolute_uri(post.get_absolute_url())
        if request
        else f"{base_url}{post.get_absolute_url()}"
    )

    logo_url = (
        request.build_absolute_uri(site_settings.logo.url)
        if (site_settings and site_settings.logo and request)
        else (
            site_settings.logo.url
            if site_settings and site_settings.logo
            else f"{base_url}/static/img/logo.png"
        )
    )

    images: list[str] = []
    if post.cover_image:
        images.append(
            request.build_absolute_uri(post.cover_image.url)
            if request
            else post.cover_image.url
        )

    pub_date = (
        post.published_at.isoformat()
        if post.published_at
        else post.created_at.isoformat()
    )

    return {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": post.title,
        "description": post.get_meta_description(),
        "image": images,
        "datePublished": pub_date,
        "dateModified": post.updated_at.isoformat(),
        "author": {
            "@type": "Person",
            "name": post.author_name or "Sinha Motors Editorial",
        },
        "publisher": {
            "@type": "Organization",
            "name": site_settings.site_name if site_settings else "Sinha Motors",
            "logo": {
                "@type": "ImageObject",
                "url": logo_url,
            },
        },
        "mainEntityOfPage": {
            "@type": "WebPage",
            "@id": post_url,
        },
    }


def dump_jsonld(schema_dict: dict[str, Any]) -> str:
    """Format dictionary as safely escaped json-ld script."""
    raw = json.dumps(schema_dict, indent=2, ensure_ascii=False)
    # Escape closing script tag to prevent injection if any
    safe = raw.replace("</script>", "<\\/script>")
    return mark_safe(f'<script type="application/ld+json">\n{safe}\n</script>')
