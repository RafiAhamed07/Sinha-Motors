from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand

from apps.inventory.models import Car


class Command(BaseCommand):
    help = "Safely delete all demo cars (flagged is_demo=True) and their associated media files."

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Simulate the purge without actually deleting data from DB or storage.",
        )

    def handle(self, *args, **options):
        dry_run = options["dry_run"]
        demo_cars = Car.objects.filter(is_demo=True)
        count = demo_cars.count()

        if count == 0:
            self.stdout.write(
                self.style.SUCCESS("No demo cars found. Nothing to purge.")
            )
            return

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    f"[Dry Run] Would purge {count} demo car(s) and their image galleries."
                )
            )
            return

        deleted_images_count = 0
        for car in demo_cars:
            for car_img in car.images.all():
                # Delete main image
                if car_img.image and default_storage.exists(car_img.image.name):
                    try:
                        default_storage.delete(car_img.image.name)
                        deleted_images_count += 1
                    except Exception:
                        pass
                # Delete generated renditions
                if car_img.renditions:
                    for widths in car_img.renditions.values():
                        for url in widths.values():
                            # Extract relative storage path from URL
                            rel_path = url.replace(
                                (
                                    default_storage.base_url
                                    if hasattr(default_storage, "base_url")
                                    else "/media/"
                                ),
                                "",
                            )
                            if default_storage.exists(rel_path):
                                try:
                                    default_storage.delete(rel_path)
                                except Exception:
                                    pass

        demo_cars.delete()
        self.stdout.write(
            self.style.SUCCESS(
                f"✓ Successfully purged {count} demo car(s) and cleaned up {deleted_images_count} image files."
            )
        )
