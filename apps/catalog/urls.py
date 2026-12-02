from django.urls import path

from . import views

app_name = "catalog"

urlpatterns = [
    path("numeros/", views.IssueListView.as_view(), name="issue_list"),
    path("numeros/<int:number>/", views.IssueDetailView.as_view(), name="issue_detail"),
    path("planitos/", views.PlanitosView.as_view(), name="planitos"),
    path("historietas/", views.ComicSearchView.as_view(), name="comics"),
]
