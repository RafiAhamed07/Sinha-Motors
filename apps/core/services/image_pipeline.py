import hashlib
import io
from pathlib import Path
from typing import Any

from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.utils.text import slugify
from PIL import Image, ImageOps

# Standard responsive breakpoint widths per 07-PERFORMANCE.md
TARGET_WIDTHS = [480, 768, 1080, 1600, 2200]
FORMAT_QUALITIES = {
    "AVIF": 55,
    "WEBP": 78,
    "JPEG": 80,
}


def compute_dominant_color(img: Image.Image) -> str:
    """Calculate the dominant / average RGB color of an image as a hex string."""
    try:
        small = img.convert("RGB").resize((40, 40), Image.Resampling.BOX)
        pixels = list(small.getdata())
        avg_r = sum(p[0] for p in pixels) // len(pixels)
        avg_g = sum(p[1] for p in pixels) // len(pixels)
        avg_b = sum(p[2] for p in pixels) // len(pixels)
        return f"#{avg_r:02x}{avg_g:02x}{avg_b:02x}"
    except Exception:
        return "#15151B"  # Default ink-800 dark surface


def strip_exif_and_normalize(img: Image.Image) -> Image.Image:
    """Correct orientation using EXIF and strip all metadata."""
    try:
        img = ImageOps.exif_transpose(img)
    except Exception:
        pass
    if img.mode != "RGB":
        img = img.convert("RGB")
    return img


def process_image_file(
    image_field_file,
    target_folder: str = "inventory",
    slug_hint: str = "car-image",
) -> dict[str, Any]:
    """Process an uploaded image: strip EXIF, compute dimensions & dominant color,

    and generate multi-format, multi-width renditions.
    """
    if not image_field_file:
        return {}

    # Open image from field or file-like object
    image_field_file.seek(0)
    raw_bytes = image_field_file.read()
    content_hash = hashlib.md5(raw_bytes).hexdigest()[:8]

    with Image.open(io.BytesIO(raw_bytes)) as pil_img:
        pil_img = strip_exif_and_normalize(pil_img)
        orig_width, orig_height = pil_img.size
        placeholder = compute_dominant_color(pil_img)

        clean_slug = slugify(slug_hint)[:50] or "image"
        base_filename = f"{clean_slug}-{content_hash}"

        renditions: dict[str, dict[str, str]] = {
            "avif": {},
            "webp": {},
            "jpeg": {},
        }

        aspect_ratio = orig_height / orig_width

        # Determine widths to render (include original if smaller than max)
        widths_to_render = [w for w in TARGET_WIDTHS if w < orig_width]
        if not widths_to_render or orig_width not in widths_to_render:
            widths_to_render.append(orig_width)
        widths_to_render.sort()

        for width in widths_to_render:
            height = int(round(width * aspect_ratio))
            resized = pil_img.resize((width, height), Image.Resampling.LANCZOS)
            rgb_resized = resized.convert("RGB")

            # JPEG
            jpg_io = io.BytesIO()
            rgb_resized.save(
                jpg_io, format="JPEG", quality=FORMAT_QUALITIES["JPEG"], optimize=True
            )
            jpg_name = f"{target_folder}/{base_filename}-{width}w.jpg"
            default_storage.save(jpg_name, ContentFile(jpg_io.getvalue()))
            renditions["jpeg"][str(width)] = default_storage.url(jpg_name)

            # WebP
            webp_io = io.BytesIO()
            rgb_resized.save(
                webp_io,
                format="WEBP",
                quality=FORMAT_QUALITIES["WEBP"],
                method=6,
            )
            webp_name = f"{target_folder}/{base_filename}-{width}w.webp"
            default_storage.save(webp_name, ContentFile(webp_io.getvalue()))
            renditions["webp"][str(width)] = default_storage.url(webp_name)

            # AVIF (if supported)
            try:
                avif_io = io.BytesIO()
                rgb_resized.save(
                    avif_io,
                    format="AVIF",
                    quality=FORMAT_QUALITIES["AVIF"],
                )
                avif_name = f"{target_folder}/{base_filename}-{width}w.avif"
                default_storage.save(avif_name, ContentFile(avif_io.getvalue()))
                renditions["avif"][str(width)] = default_storage.url(avif_name)
            except Exception:
                # AVIF encoding fallback
                pass

        # Also ensure original file name is clean
        file_ext = Path(image_field_file.name).suffix.lower() or ".jpg"
        clean_main_name = f"{target_folder}/{base_filename}{file_ext}"

    return {
        "width": orig_width,
        "height": orig_height,
        "placeholder": placeholder,
        "renditions": renditions,
        "clean_main_name": clean_main_name,
        "content_hash": content_hash,
    }
