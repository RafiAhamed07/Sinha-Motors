from django.core.management.base import BaseCommand

from apps.core.models import SiteSettings


class Command(BaseCommand):
    help = "Seed initial SiteSettings with default Sinha Motors values."

    def handle(self, *args, **options):
        settings = SiteSettings.get_solo()
        # Save to ensure all defaults are committed to DB
        settings.save()
        self.stdout.write(
            self.style.SUCCESS(
                f"Successfully initialized SiteSettings for '{settings.site_name}'."
            )
        )
