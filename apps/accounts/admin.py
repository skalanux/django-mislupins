from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import Collector


@admin.register(Collector)
class CollectorAdmin(UserAdmin):
    list_display = (
        "username",
        "email",
        "is_active",
        "is_staff",
        "show_collection",
        "date_joined",
    )
    list_filter = ("is_active", "is_staff", "show_collection")
    search_fields = ("username", "email")
    actions = ("approve",)
    fieldsets = UserAdmin.fieldsets + (
        (
            "Perfil Mis Lupins",
            {"fields": ("show_collection", "must_change_password")},
        ),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        (
            "Perfil Mis Lupins",
            {"fields": ("email", "show_collection")},
        ),
    )

    @admin.action(description="Aprobar coleccionistas seleccionados")
    def approve(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f"{updated} coleccionista(s) aprobado(s).")
