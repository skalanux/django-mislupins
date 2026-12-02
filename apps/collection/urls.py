from django.urls import path

from . import views

app_name = "collection"

urlpatterns = [
    path("", views.CollectionView.as_view(), name="index"),
    path("<int:number>/panel/", views.issue_panel, name="panel"),
    path("<int:number>/toggle/", views.toggle_issue, name="toggle"),
]
