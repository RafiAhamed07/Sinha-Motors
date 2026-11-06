import factory

from apps.core.models import SiteSettings


class SiteSettingsFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = SiteSettings
        django_get_or_create = ("id",)

    id = 1

    site_name = "Sinha Motors"
    tagline = "Drive Your Next Chapter"
    whatsapp_number = "8801711104469"
    phone_display = "+880 1711-104469"
    email = "info@sinhamotors.com"
    address = "Dhaka, Bangladesh"
    whatsapp_default_message = (
        "Hello Sinha Motors, I'd like to know more about your cars."
    )
