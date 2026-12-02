from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView

from apps.catalog.models import Issue
from apps.core.decorators import htmx_login_required

from .models import CollectionItem
from .services import build_collection_years, collection_stats


class CollectionView(LoginRequiredMixin, TemplateView):
    template_name = "collection/collection.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        issues = Issue.objects.order_by("number")
        items_by_issue = {
            item.issue_id: item
            for item in CollectionItem.objects.filter(collector=self.request.user)
        }
        context["years"] = build_collection_years(issues, items_by_issue)
        context["stats"] = collection_stats(self.request.user)
        return context


@htmx_login_required
@require_POST
def toggle_issue(request, number: int):
    issue = get_object_or_404(Issue, number=number)
    item = CollectionItem.objects.filter(
        collector=request.user, issue=issue
    ).first()

    if item is None:
        item = CollectionItem.objects.create(
            collector=request.user,
            issue=issue,
            state=CollectionItem.State.OWNED,
        )
    elif item.state == CollectionItem.State.OWNED:
        item.state = CollectionItem.State.DUPLICATED
        item.save(update_fields=["state", "updated_at"])
    else:
        item.delete()
        item = None

    if request.htmx:
        return render(
            request,
            "collection/_toggle_response.html",
            {
                "issue": issue,
                "item": item,
                "stats": collection_stats(request.user),
                "oob": True,
            },
        )

    return redirect("collection:index")
