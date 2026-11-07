from typing import Any

from django import template
from django.utils.safestring import mark_safe

from apps.core.models import SiteSettings
from apps.seo.jsonld import (
    build_article_schema,
    build_autodealer_schema,
    build_breadcrumb_schema,
    build_faq_schema,
    build_itemlist_schema,
    build_vehicle_schema,
    build_website_schema,
    dump_jsonld,
)

register = template.Library()


@register.simple_tag(takes_context=True)
def canonical_url(context, obj: Any | None = None) -> str:
    """Compute canonical URL following Bangladesh SEO specifications."""
    request = context.get("request")
    if not request:
        return ""

    if obj:
        if getattr(obj, "canonical_override", None):
            return obj.canonical_override
        if hasattr(obj, "get_absolute_url"):
            return request.build_absolute_uri(obj.get_absolute_url())

    path = request.path
    # On inventory listing, preserve page number if > 1, but strip other filter query params
    page = request.GET.get("page")
    if page and page.isdigit() and int(page) > 1:
        return request.build_absolute_uri(f"{path}?page={page}")

    return request.build_absolute_uri(path)


@register.simple_tag(takes_context=True)
def autodealer_jsonld(context) -> str:
    """Render AutoDealer Schema.org JSON-LD."""
    request = context.get("request")
    site_settings = context.get("site_settings") or SiteSettings.get_solo()
    schema = build_autodealer_schema(site_settings, request=request)
    return dump_jsonld(schema)


@register.simple_tag(takes_context=True)
def website_jsonld(context) -> str:
    """Render WebSite with SearchAction Schema.org JSON-LD."""
    request = context.get("request")
    site_settings = context.get("site_settings") or SiteSettings.get_solo()
    schema = build_website_schema(site_settings, request=request)
    return dump_jsonld(schema)


@register.simple_tag(takes_context=True)
def vehicle_jsonld(context, car) -> str:
    """Render Vehicle + Offer Schema.org JSON-LD."""
    request = context.get("request")
    site_settings = context.get("site_settings") or SiteSettings.get_solo()
    schema = build_vehicle_schema(car, site_settings, request=request)
    return dump_jsonld(schema)


@register.simple_tag(takes_context=True)
def itemlist_jsonld(context, name: str, items: list[Any]) -> str:
    """Render ItemList Schema.org JSON-LD."""
    request = context.get("request")
    schema = build_itemlist_schema(name, items, request=request)
    return dump_jsonld(schema)


@register.simple_tag(takes_context=True)
def breadcrumb_jsonld(context, *crumbs) -> str:
    """Render BreadcrumbList Schema.org JSON-LD from alternating (name, url) pairs or tuples."""
    request = context.get("request")
    pairs = []
    # If passed as single list/tuple of tuples
    if len(crumbs) == 1 and isinstance(crumbs[0], (list, tuple)):
        pairs = crumbs[0]
    else:
        # Alternating name, url, name, url
        it = iter(crumbs)
        for label in it:
            try:
                url = next(it)
                pairs.append((label, url))
            except StopIteration:
                break

    schema = build_breadcrumb_schema(pairs, request=request)
    return dump_jsonld(schema)


@register.simple_tag(takes_context=True)
def faq_jsonld(context, faqs: list[Any]) -> str:
    """Render FAQPage Schema.org JSON-LD."""
    schema = build_faq_schema(faqs)
    return dump_jsonld(schema)


@register.simple_tag(takes_context=True)
def article_jsonld(context, post) -> str:
    """Render Article Schema.org JSON-LD."""
    request = context.get("request")
    site_settings = context.get("site_settings") or SiteSettings.get_solo()
    schema = build_article_schema(post, site_settings, request=request)
    return dump_jsonld(schema)


@register.simple_tag(takes_context=True)
def verification_meta(context) -> str:
    """Render Google and Bing site verification tags."""
    site_settings = context.get("site_settings") or SiteSettings.get_solo()
    if not site_settings:
        return ""
    tags = []
    if site_settings.google_site_verification:
        tags.append(
            f'<meta name="google-site-verification" content="{site_settings.google_site_verification}">'
        )
    if site_settings.bing_verification:
        tags.append(
            f'<meta name="msvalidate.01" content="{site_settings.bing_verification}">'
        )
    return mark_safe("\n    ".join(tags))


@register.simple_tag(takes_context=True)
def analytics_scripts(context) -> str:
    """Render Google Analytics 4, Google Tag Manager, and Meta Pixel scripts if enabled in SiteSettings."""
    site_settings = context.get("site_settings") or SiteSettings.get_solo()
    if not site_settings or not site_settings.enable_analytics:
        return ""

    snippets = []

    # 1. Google Tag Manager
    if site_settings.gtm_id:
        gtm_id = site_settings.gtm_id.strip()
        snippets.append(
            f"""<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':
new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],
j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src=
'https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);
}})(window,document,'script','dataLayer','{gtm_id}');</script>"""
        )

    # 2. Google Analytics 4
    if site_settings.ga4_id:
        ga4_id = site_settings.ga4_id.strip()
        snippets.append(
            f"""<script async src="https://www.googletagmanager.com/gtag/js?id={ga4_id}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{ga4_id}');
</script>"""
        )

    # 3. Meta Pixel
    if site_settings.meta_pixel_id:
        pixel_id = site_settings.meta_pixel_id.strip()
        snippets.append(f"""<script>
!function(f,b,e,v,n,t,s)
{{if(f.fbq)return;n=f.fbq=function(){{n.callMethod?
n.callMethod.apply(n,arguments):n.queue.push(arguments)}};
if(!f._fbq)f._fbq=n;n.push=n;n.loaded=!0;n.version='2.0';
n.queue=[];t=b.createElement(e);t.async=!0;
t.src=v;s=b.getElementsByTagName(e)[0];
s.parentNode.insertBefore(t,s)}}(window, document,'script',
'https://connect.facebook.net/en_US/fbevents.js');
fbq('init', '{pixel_id}');
fbq('track', 'PageView');
</script>""")

    return mark_safe("\n".join(snippets))
