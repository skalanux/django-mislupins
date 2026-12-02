from django.contrib.auth import get_user_model
from django.db import connection
from django.http import JsonResponse
from django.views.generic import TemplateView

from apps.catalog.models import Issue


class HomeView(TemplateView):
    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["issue_count"] = Issue.objects.count()
        context["collector_count"] = get_user_model().objects.filter(is_active=True).count()
        return context


def health(request):
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        cursor.fetchone()
    return JsonResponse({"status": "ok"})
