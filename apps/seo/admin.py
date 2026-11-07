from django.contrib import admin
from unfold.admin import ModelAdmin

from apps.seo.models import Redirect


@admin.register(Redirect)
class RedirectAdmin(ModelAdmin):
    list_display = ["old_path", "new_path", "is_permanent", "created_at"]
    list_editable = ["is_permanent"]
    list_filter = ["is_permanent"]
    search_fields = ["old_path", "new_path"]
