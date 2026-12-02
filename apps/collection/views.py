from django.conf import settings
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import TemplateView

from apps.catalog.models import Issue
from apps.core.decorators import htmx_login_required

from .models import CollectionItem
from .services import build_collection_years, build_decades, collection_stats

VARIANTS = {
    "A": {"label": "Matriz histórica", "cell_class": "cell-matrix"},
    "B": {"label": "Año a año", "cell_class": "cell-year"},
    "C": {"label": "Décadas", "cell_class": "cell-decade"},
}
VARIANT_KEYS = list(VARIANTS)


def normalize_variant(value: str | None) -> str:
    value = (value or "A").upper()
    return value if value in VARIANTS else "A"


class CollectionView(LoginRequiredMixin, TemplateView):
    template_name = "collection/collection.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        issues = Issue.objects.order_by("number")
        items_by_issue = {
            item.issue_id: item
            for item in CollectionItem.objects.filter(collector=self.request.user)
        }
        years = build_collection_years(issues, items_by_issue)
        variant = normalize_variant(self.request.GET.get("variant"))
        selected_year = years[0] if years else None

        if variant == "B" and years:
            year_param = self.request.GET.get("year")
            if year_param:
                try:
                    selected_year = next(
                        year for year in years if year["year"] == int(year_param)
                    )
                except (StopIteration, ValueError):
                    pass

        index = VARIANT_KEYS.index(variant)
        context.update(
            {
                "years": years,
                "decades": build_decades(years),
                "stats": collection_stats(self.request.user),
                "variant": variant,
                "variant_label": VARIANTS[variant]["label"],
                "cell_class": VARIANTS[variant]["cell_class"],
                "prev_variant": VARIANT_KEYS[(index - 1) % len(VARIANT_KEYS)],
                "next_variant": VARIANT_KEYS[(index + 1) % len(VARIANT_KEYS)],
                "selected_year": selected_year,
                "show_prototype_switcher": settings.DEBUG,
            }
        )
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
        variant = normalize_variant(request.GET.get("variant"))
        return render(
            request,
            "collection/_toggle_response.html",
            {
                "issue": issue,
                "item": item,
                "stats": collection_stats(request.user),
                "variant": variant,
                "cell_class": VARIANTS[variant]["cell_class"],
                "oob": True,
            },
        )

    return redirect("collection:index")
