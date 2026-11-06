import hashlib
import re
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand

from apps.cms.models import HeroSlide
from apps.core.services.image_pipeline import process_image_file


def extract_trailing_number(path: Path) -> int:
    """Extract trailing digit sequence for natural sorting (e.g. hero10 -> 10)."""
    match = re.search(r"(\d+)", path.stem)
    return int(match.group(1)) if match else 999


class Command(BaseCommand):
    help = "Import and process assets/hero* images into HeroSlide models (natural-sorted and idempotent)."

    def handle(self, *args, **options):
        assets_dir = Path(settings.BASE_DIR) / "assets"
        if not assets_dir.exists():
            self.stdout.write(
                self.style.WARNING(f"Assets directory not found at {assets_dir}")
            )
            return

        # Glob hero image extensions
        extensions = (".jpg", ".jpeg", ".png", ".webp", ".avif")
        hero_files = [
            f
            for f in assets_dir.iterdir()
            if f.is_file()
            and f.name.lower().startswith("hero")
            and f.suffix.lower() in extensions
        ]

        if not hero_files:
            self.stdout.write(
                self.style.WARNING("No hero images found in assets/ directory.")
            )
            return

        # Natural sort by trailing number
        hero_files.sort(key=extract_trailing_number)

        headlines = [
            (
                "Drive Your Next Chapter",
                "Hand-picked cars. Honest paperwork.",
            ),
            (
                "Japanese Engineering at Its Finest",
                "Authentic auction sheet verification with genuine grades.",
            ),
            (
                "Curated Luxury & Everyday Comfort",
                "Explore our premier reconditioned SUVs and hybrid sedans.",
            ),
            (
                "Unmatched Paperwork Transparency",
                "BRTA registration, fitness, and tax token assistance included.",
            ),
            (
                "Your Premier Automotive Showroom",
                "Serving discerning car buyers across Bangladesh.",
            ),
        ]

        imported_count = 0
        skipped_count = 0

        for idx, file_path in enumerate(hero_files):
            file_bytes = file_path.read_bytes()
            content_hash = hashlib.md5(file_bytes).hexdigest()[:8]

            # Check for idempotency: does a slide with this content hash already exist?
            existing = HeroSlide.objects.filter(image__contains=content_hash).first()
            if existing:
                skipped_count += 1
                continue

            order = idx + 1
            headline_idx = idx % len(headlines)
            headline, subheadline = headlines[headline_idx]

            # Create slide and save file content
            ext = file_path.suffix.lower()
            save_name = f"hero/hero-{order}-{content_hash}{ext}"

            slide = HeroSlide(
                alt=f"Sinha Motors showroom – featured vehicle {order}",
                eyebrow="Sinha Motors",
                headline=headline,
                subheadline=subheadline,
                primary_cta_label="Browse Cars",
                primary_cta_url="/cars/",
                secondary_cta_label="WhatsApp Us",
                secondary_cta_url="",
                overlay_opacity=40,
                is_active=True,
                sort_order=order,
            )
            slide.image.save(save_name, ContentFile(file_bytes), save=False)
            slide.save()

            # Run image pipeline for responsive renditions
            try:
                processed = process_image_file(
                    slide.image,
                    target_folder="hero",
                    slug_hint=f"hero-{order}",
                )
                if processed:
                    slide.width = processed["width"]
                    slide.height = processed["height"]
                    slide.placeholder = processed["placeholder"]
                    slide.renditions = processed["renditions"]
                    slide.save(
                        update_fields=[
                            "width",
                            "height",
                            "placeholder",
                            "renditions",
                        ]
                    )
            except Exception as e:
                self.stdout.write(
                    self.style.WARNING(
                        f"Image pipeline notice for {file_path.name}: {e}"
                    )
                )

            imported_count += 1
            self.stdout.write(
                self.style.SUCCESS(
                    f"✓ Imported {file_path.name} -> HeroSlide #{slide.id} ('{headline}')"
                )
            )

        self.stdout.write(
            self.style.SUCCESS(
                f"\nHero slides seeding complete: {imported_count} imported, {skipped_count} skipped (already present)."
            )
        )
