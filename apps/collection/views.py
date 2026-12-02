from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView

from apps.catalog.models import Issue
from apps.catalog.services import get_issue_detail_context
from apps.core.decorators import htmx_login_required

from .models import CollectionItem
from .services import build_collection_years, collection_stats


class CollectionView(LoginRequiredMixin, TemplateView):
    template_name = "collection/collection.html"

    def get_selected_issue(self):
        number = self.request.GET.get("selected")
        if number:
            try:
                return Issue.objects.get(number=int(number))
            except (Issue.DoesNotExist, ValueError):
                pass
        return (
            Issue.objects.filter(number=1).first()
            or Issue.objects.order_by("number").first()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        issues = Issue.objects.order_by("number")
        items_by_issue = {
            item.issue_id: item
            for item in CollectionItem.objects.filter(collector=self.request.user)
        }
        selected_issue = self.get_selected_issue()
        context["years"] = build_collection_years(issues, items_by_issue)
        context["stats"] = collection_stats(self.request.user)
        context["selected_issue"] = selected_issue
        context["panel"] = (
            get_issue_detail_context(self.request.user, selected_issue)
            if selected_issue
            else None
        )
        return context


@login_required
def issue_panel(request, number: int):
    issue = get_object_or_404(Issue, number=number)
    if not request.htmx:
        return redirect(f"{reverse('collection:index')}?selected={issue.number}")
    panel = get_issue_detail_context(request.user, issue)
    return render(request, "collection/_detail_panel.html", {"panel": panel})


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

    panel = get_issue_detail_context(request.user, issue)

    if request.htmx:
        return render(
            request,
            "collection/_detail_toggle_response.html",
            {
                "panel": panel,
                "issue": issue,
                "item": panel["item"],
                "stats": collection_stats(request.user),
                "oob": True,
            },
        )

    return redirect(f"{reverse('collection:index')}?selected={issue.number}")
