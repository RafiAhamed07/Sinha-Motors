import math

from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.core.models import SEOMixin, TimeStampedModel


class Category(TimeStampedModel):
    """Blog / car review category."""

    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=120, unique=True)

    class Meta:
        verbose_name = "Blog Category"
        verbose_name_plural = "Blog Categories"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)


class Post(TimeStampedModel, SEOMixin):
    """Article, automotive guide, or showroom news post."""

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True)
    excerpt = models.TextField(
        blank=True,
        help_text="Brief post summary for cards and search listings (1-2 sentences).",
    )
    body = models.TextField(help_text="Full formatted article content.")
    cover_image = models.ImageField(
        upload_to="blog/",
        blank=True,
        null=True,
        help_text="16:9 featured header image.",
    )
    alt = models.CharField(
        max_length=255,
        blank=True,
        help_text="Descriptive image alt text.",
    )
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="posts",
    )
    author_name = models.CharField(
        max_length=100,
        default="Sinha Motors Editorial",
    )
    published_at = models.DateTimeField(null=True, blank=True)
    is_published = models.BooleanField(
        default=False,
        db_index=True,
        help_text="Visible publicly when checked.",
    )
    reading_time_minutes = models.PositiveSmallIntegerField(
        default=3,
        help_text="Estimated reading time in minutes.",
    )

    class Meta:
        verbose_name = "Blog Post"
        verbose_name_plural = "Blog Posts"
        ordering = ["-published_at", "-created_at"]

    def __str__(self) -> str:
        return self.title

    def get_absolute_url(self) -> str:
        return reverse("blog:post_detail", kwargs={"slug": self.slug})

    def build_default_meta_title(self) -> str:
        return f"{self.title} | Sinha Motors Blog"[:70]

    def build_default_meta_description(self) -> str:
        from django.utils.html import strip_tags

        if self.excerpt:
            return " ".join(self.excerpt.split())[:160]
        if self.body:
            clean = " ".join(strip_tags(self.body).split())
            if clean:
                return clean[:160]
        return ""

    def get_og_image_url(self) -> str | None:
        if self.og_image:
            return self.og_image.url
        if self.cover_image:
            return self.cover_image.url
        return None

    def compute_reading_time(self) -> int:
        words = len(self.body.split())
        return max(1, math.ceil(words / 200))

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)

        if self.is_published and not self.published_at:
            self.published_at = timezone.now()

        if self.body:
            self.reading_time_minutes = self.compute_reading_time()

        if not self.meta_title:
            self.meta_title = self.build_default_meta_title()
        if not self.meta_description:
            self.meta_description = self.build_default_meta_description()

        super().save(*args, **kwargs)
