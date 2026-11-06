from django.db import models

from apps.core.models import TimeStampedModel


class Redirect(TimeStampedModel):
    """SEO 301/302 URL redirect rule."""

    old_path = models.CharField(
        max_length=255,
        unique=True,
        help_text="Original relative path to redirect from (e.g. /old-car-inventory/).",
    )
    new_path = models.CharField(
        max_length=255,
        help_text="Target URL or relative path (e.g. /cars/ or https://example.com).",
    )
    is_permanent = models.BooleanField(
        default=True,
        help_text="Use HTTP 301 Permanent Redirect when checked; HTTP 302 Temporary otherwise.",
    )

    class Meta:
        verbose_name = "URL Redirect"
        verbose_name_plural = "URL Redirects"
        ordering = ["old_path"]

    def __str__(self) -> str:
        code = "301" if self.is_permanent else "302"
        return f"{self.old_path} -> {self.new_path} ({code})"
