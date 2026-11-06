from typing import Any

from django import template

register = template.Library()


@register.inclusion_tag("components/responsive_image.html")
def responsive_image(
    image_obj: Any,
    alt: str | None = None,
    sizes: str = "(max-width: 768px) 100vw, 50vw",
    loading: str = "lazy",
    fetchpriority: str = "auto",
    css_class: str = "",
    aspect_ratio: str | None = None,
) -> dict[str, Any]:
    """Render an optimized, accessible <picture> element with AVIF, WebP and JPEG fallbacks."""
    renditions = getattr(image_obj, "renditions", {}) or {}
    avif_srcset = ""
    webp_srcset = ""
    jpeg_srcset = ""

    if renditions:
        if "avif" in renditions and renditions["avif"]:
            avif_srcset = ", ".join(
                f"{url} {width}w" for width, url in renditions["avif"].items()
            )
        if "webp" in renditions and renditions["webp"]:
            webp_srcset = ", ".join(
                f"{url} {width}w" for width, url in renditions["webp"].items()
            )
        if "jpeg" in renditions and renditions["jpeg"]:
            jpeg_srcset = ", ".join(
                f"{url} {width}w" for width, url in renditions["jpeg"].items()
            )

    # Fallback to direct URL if renditions not available or single file
    src_url = ""
    if hasattr(image_obj, "image") and image_obj.image:
        src_url = image_obj.image.url
    elif hasattr(image_obj, "url"):
        src_url = image_obj.url
    elif isinstance(image_obj, str):
        src_url = image_obj

    resolved_alt = alt
    if not resolved_alt:
        resolved_alt = getattr(image_obj, "alt", "") or "Sinha Motors car image"

    width = getattr(image_obj, "width", None) or 800
    height = getattr(image_obj, "height", None) or 600
    placeholder = getattr(image_obj, "placeholder", None) or "#15151B"

    return {
        "src_url": src_url,
        "avif_srcset": avif_srcset,
        "webp_srcset": webp_srcset,
        "jpeg_srcset": jpeg_srcset,
        "alt": resolved_alt,
        "sizes": sizes,
        "loading": loading,
        "fetchpriority": fetchpriority,
        "css_class": css_class,
        "width": width,
        "height": height,
        "placeholder": placeholder,
        "aspect_ratio": aspect_ratio,
    }
