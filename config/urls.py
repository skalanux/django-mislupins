from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Mis Lupins"
admin.site.site_title = "Mis Lupins"
admin.site.index_title = "Administración"

urlpatterns = [
    path("", include("apps.core.urls")),
    path("cuenta/", include("apps.accounts.urls")),
    path("coleccion/", include("apps.collection.urls")),
    path("", include("apps.catalog.urls")),
    path("admin/", admin.site.urls),
]
