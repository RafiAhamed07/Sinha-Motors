import io
from pathlib import Path

from django.core.files.base import ContentFile
from PIL import Image, ImageOps


def optimize_brand_logo(logo_file, max_size=(280, 140)):
    """Downscale large uploaded brand logos so they are lightweight on disk

    and appropriately sized for the showroom UI.
    Leaves vector SVGs untouched.
    """
    if not logo_file:
        return logo_file

    filename = getattr(logo_file, "name", "") or "logo.png"
    ext = Path(filename).suffix.lower()

    # SVGs are vector XML; never process with Pillow
    if ext == ".svg":
        return logo_file

    try:
        logo_file.seek(0)
        raw = logo_file.read()
        if not raw:
            return logo_file

        with Image.open(io.BytesIO(raw)) as img:
            img = ImageOps.exif_transpose(img)

            # Check if resizing is needed
            orig_w, orig_h = img.size
            if orig_w <= max_size[0] and orig_h <= max_size[1]:
                # File is already small enough; keep as is
                logo_file.seek(0)
                return logo_file

            # Preserve RGBA transparency
            img.thumbnail(max_size, Image.Resampling.LANCZOS)

            out = io.BytesIO()
            if ext in [".jpg", ".jpeg"]:
                if img.mode != "RGB":
                    img = img.convert("RGB")
                img.save(out, format="JPEG", quality=90, optimize=True)
            elif ext == ".webp":
                img.save(out, format="WEBP", quality=90)
            else:
                # Default to PNG preserving alpha channel
                img.save(out, format="PNG", optimize=True)

            out.seek(0)
            return ContentFile(out.read(), name=Path(filename).name)
    except Exception:
        # Fall back to original file if parsing fails
        if hasattr(logo_file, "seek"):
            logo_file.seek(0)
        return logo_file
