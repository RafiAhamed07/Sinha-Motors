from xml.sax.saxutils import escape

from django.http import HttpResponse
from django.urls import reverse
from django.views.decorators.http import require_GET

from apps.blog.models import Post
from apps.cms.models import Service
from apps.core.models import Page, SiteSettings
from apps.inventory.models import BodyType, Brand, Car


@require_GET
def robots_txt(request) -> HttpResponse:
    """Dynamic robots.txt with disallow rules and Sitemap reference."""
    site_settings = SiteSettings.get_solo()
    base_url = f"{request.scheme}://{request.get_host()}"

    if site_settings and site_settings.maintenance_mode:
        content = "User-agent: *\nDisallow: /\n"
        return HttpResponse(content, content_type="text/plain; charset=utf-8")

    lines = [
        "User-agent: *",
        "Allow: /",
        "Disallow: /manage/",
        "Disallow: /search/",
        "Disallow: /*?*q=",
        "Disallow: /*?*sort=",
        "Disallow: /*?*price_min=",
        "Disallow: /*?*price_max=",
        "Disallow: /*?*brand=",
        "Disallow: /*?*body=",
        "Disallow: /*?*fuel=",
        "Disallow: /*?*condition=",
        "Disallow: /leads/",
        "",
        f"Sitemap: {base_url}/sitemap.xml",
    ]
    return HttpResponse(
        "\n".join(lines) + "\n", content_type="text/plain; charset=utf-8"
    )


@require_GET
def sitemap_xml(request) -> HttpResponse:
    """Dynamic XML sitemap including images for cars, brands, services, and blog posts."""
    base_url = f"{request.scheme}://{request.get_host()}"
    urls = []

    def make_abs(path_or_url: str) -> str:
        if path_or_url.startswith("http"):
            return path_or_url
        return f"{base_url}{path_or_url}"

    # 1. Static Pages
    static_entries = [
        ("/", "daily", "1.0"),
        (reverse("inventory:inventory"), "daily", "0.9"),
        (reverse("cms:service_list"), "weekly", "0.8"),
        (reverse("blog:post_list"), "weekly", "0.8"),
        (reverse("core:sell_your_car"), "monthly", "0.7"),
        (reverse("core:about"), "monthly", "0.7"),
        (reverse("core:contact"), "monthly", "0.7"),
    ]
    for rel_path, changefreq, priority in static_entries:
        urls.append(
            {
                "loc": make_abs(rel_path),
                "changefreq": changefreq,
                "priority": priority,
                "images": [],
            }
        )

    # 2. Cars
    cars = (
        Car.objects.filter(is_published=True, noindex=False)
        .select_related("brand", "model", "body_type")
        .prefetch_related("images")
    )
    for car in cars:
        car_images = []
        for img in car.images.all():
            if img.image:
                car_images.append(
                    {
                        "loc": make_abs(img.image.url),
                        "title": img.alt or car.title,
                    }
                )
        urls.append(
            {
                "loc": make_abs(car.get_absolute_url()),
                "lastmod": car.updated_at.strftime("%Y-%m-%d"),
                "changefreq": "weekly" if car.status == "available" else "monthly",
                "priority": "0.9" if car.status == "available" else "0.7",
                "images": car_images,
            }
        )

    # 3. Brands
    brands = Brand.objects.filter(noindex=False)
    for brand in brands:
        brand_images = []
        if brand.logo:
            brand_images.append(
                {"loc": make_abs(brand.logo.url), "title": f"{brand.name} Logo"}
            )
        urls.append(
            {
                "loc": make_abs(brand.get_absolute_url()),
                "lastmod": brand.updated_at.strftime("%Y-%m-%d"),
                "changefreq": "weekly",
                "priority": "0.8",
                "images": brand_images,
            }
        )

    # 4. Body Types
    body_types = BodyType.objects.filter(noindex=False)
    for body in body_types:
        urls.append(
            {
                "loc": make_abs(body.get_absolute_url()),
                "lastmod": body.updated_at.strftime("%Y-%m-%d"),
                "changefreq": "weekly",
                "priority": "0.8",
                "images": [],
            }
        )

    # 5. Services
    services = Service.objects.filter(is_active=True, noindex=False)
    for service in services:
        svc_images = []
        if service.image:
            svc_images.append(
                {"loc": make_abs(service.image.url), "title": service.title}
            )
        urls.append(
            {
                "loc": make_abs(service.get_absolute_url()),
                "lastmod": service.updated_at.strftime("%Y-%m-%d"),
                "changefreq": "monthly",
                "priority": "0.7",
                "images": svc_images,
            }
        )

    # 6. Blog Posts
    posts = Post.objects.filter(is_published=True, noindex=False)
    for post in posts:
        post_images = []
        if post.cover_image:
            post_images.append(
                {"loc": make_abs(post.cover_image.url), "title": post.alt or post.title}
            )
        urls.append(
            {
                "loc": make_abs(post.get_absolute_url()),
                "lastmod": post.updated_at.strftime("%Y-%m-%d"),
                "changefreq": "monthly",
                "priority": "0.7",
                "images": post_images,
            }
        )

    # 7. Static/Legal Pages
    pages = Page.objects.filter(is_published=True, noindex=False)
    for page in pages:
        urls.append(
            {
                "loc": make_abs(page.get_absolute_url()),
                "lastmod": page.updated_at.strftime("%Y-%m-%d"),
                "changefreq": "monthly",
                "priority": "0.5",
                "images": [],
            }
        )

    # Build XML
    xml_parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">',
    ]

    for u in urls:
        xml_parts.append("  <url>")
        xml_parts.append(f"    <loc>{escape(u['loc'])}</loc>")
        if "lastmod" in u:
            xml_parts.append(f"    <lastmod>{u['lastmod']}</lastmod>")
        if "changefreq" in u:
            xml_parts.append(f"    <changefreq>{u['changefreq']}</changefreq>")
        if "priority" in u:
            xml_parts.append(f"    <priority>{u['priority']}</priority>")

        for img in u.get("images", []):
            xml_parts.append("    <image:image>")
            xml_parts.append(f"      <image:loc>{escape(img['loc'])}</image:loc>")
            if img.get("title"):
                xml_parts.append(
                    f"      <image:title>{escape(img['title'])}</image:title>"
                )
            xml_parts.append("    </image:image>")

        xml_parts.append("  </url>")

    xml_parts.append("</urlset>")

    xml_content = "\n".join(xml_parts)
    return HttpResponse(xml_content, content_type="application/xml; charset=utf-8")
