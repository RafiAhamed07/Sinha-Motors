from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.blog.models import Category, Post


@admin.register(Category)
class CategoryAdmin(ModelAdmin):
    list_display = ["name", "slug"]
    search_fields = ["name"]
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Post)
class PostAdmin(ModelAdmin):
    list_display = [
        "title",
        "category",
        "author_name",
        "is_published",
        "published_at",
        "reading_time_minutes",
        "updated_at",
    ]
    list_editable = ["is_published"]
    list_filter = ["is_published", "category", "published_at"]
    search_fields = ["title", "excerpt", "body"]
    prepopulated_fields = {"slug": ("title",)}
    fieldsets = (
        (
            None,
            {
                "fields": (
                    "title",
                    "slug",
                    ("category", "author_name"),
                    "cover_image",
                    "alt",
                    "excerpt",
                    "body",
                )
            },
        ),
        (
            "Publishing",
            {
                "fields": (
                    ("is_published", "published_at"),
                    "reading_time_minutes",
                )
            },
        ),
        (
            "SEO Settings",
            {
                "classes": ("collapse",),
                "fields": (
                    "meta_title",
                    "meta_description",
                    "og_image",
                    "canonical_override",
                    "noindex",
                ),
            },
        ),
    )
