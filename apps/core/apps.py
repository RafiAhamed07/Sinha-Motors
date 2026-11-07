from django.apps import AppConfig


class CoreConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "apps.core"
    verbose_name = "Core & Settings"

    def ready(self):
        from apps.core.signals import register_cache_signals

        register_cache_signals()
