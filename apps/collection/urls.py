from django.urls import path

from . import views

app_name = "collection"

urlpatterns = [
    path("", views.CollectionView.as_view(), name="index"),
    path("<int:number>/toggle/", views.toggle_issue, name="toggle"),
]
