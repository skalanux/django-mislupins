from django.contrib import admin

from .models import Character, Comic, Issue, Schematic


class ComicInline(admin.TabularInline):
    model = Comic
    extra = 0
    autocomplete_fields = ("character",)


class SchematicInline(admin.TabularInline):
    model = Schematic
    extra = 0


@admin.register(Issue)
class IssueAdmin(admin.ModelAdmin):
    list_display = ("number", "publication_date", "cover_filename")
    list_filter = ("publication_date",)
    search_fields = ("number",)
    ordering = ("number",)
    list_per_page = 50
    inlines = (ComicInline, SchematicInline)


@admin.register(Character)
class CharacterAdmin(admin.ModelAdmin):
    list_display = ("name", "author")
    search_fields = ("name",)
    ordering = ("name",)


@admin.register(Comic)
class ComicAdmin(admin.ModelAdmin):
    list_display = ("title", "position", "character", "issue")
    list_filter = ("character",)
    search_fields = ("title", "character__name", "issue__number")
    list_select_related = ("issue", "character")
    autocomplete_fields = ("issue", "character")


@admin.register(Schematic)
class SchematicAdmin(admin.ModelAdmin):
    list_display = ("description", "position", "issue")
    search_fields = ("description", "issue__number")
    list_select_related = ("issue",)
    autocomplete_fields = ("issue",)
