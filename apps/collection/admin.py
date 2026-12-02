from django.contrib import admin

from .models import CollectionItem


@admin.register(CollectionItem)
class CollectionItemAdmin(admin.ModelAdmin):
    list_display = ("collector", "issue", "state", "updated_at")
    list_filter = ("state",)
    search_fields = ("collector__username", "issue__number")
    list_select_related = ("collector", "issue")
    autocomplete_fields = ("collector", "issue")
    ordering = ("collector__username", "issue__number")
