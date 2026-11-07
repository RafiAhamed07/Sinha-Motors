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
    actions = ["publish_posts", "unpublish_posts"]

    @admin.action(description="Publish selected posts")
    def publish_posts(self, request, queryset):
        from django.utils import timezone

        queryset.filter(published_at__isnull=True).update(published_at=timezone.now())
        updated = queryset.update(is_published=True)
        self.message_user(request, f"{updated} post(s) successfully published.")

    @admin.action(description="Unpublish selected posts (set to draft)")
    def unpublish_posts(self, request, queryset):
        updated = queryset.update(is_published=False)
        self.message_user(request, f"{updated} post(s) moved to draft.")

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
