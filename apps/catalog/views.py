from django.shortcuts import get_object_or_404, render
from django.views.generic import DetailView, ListView, TemplateView

from .models import Character, Comic, Issue, Schematic
from .services import get_issue_detail_context


class IssueListView(ListView):
    model = Issue
    template_name = "catalog/issue_list.html"
    context_object_name = "issues"
    paginate_by = 100


class IssueDetailView(DetailView):
    template_name = "catalog/issue_detail.html"
    context_object_name = "issue"

    def get_object(self, queryset=None):
        return get_object_or_404(Issue, number=self.kwargs["number"])

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(get_issue_detail_context(self.request.user, self.object))
        return context


class PlanitosView(TemplateView):
    template_name = "catalog/planitos.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip()
        results = []
        if query:
            results = (
                Schematic.objects.filter(description__icontains=query)
                .select_related("issue")
                .order_by("issue__number", "position", "description")[:100]
            )
        context.update({"q": query, "results": results})
        return context

    def get(self, request, *args, **kwargs):
        context = self.get_context_data(**kwargs)
        if request.htmx:
            return render(request, "catalog/_planitos_results.html", context)
        return self.render_to_response(context)


class ComicSearchView(TemplateView):
    template_name = "catalog/comics.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = self.request.GET.get("q", "").strip()
        character_id = self.request.GET.get("character", "").strip()

        results = Comic.objects.select_related("issue", "character")
        if character_id:
            try:
                character_id_int = int(character_id)
            except ValueError:
                character_id_int = None
            if character_id_int is not None:
                results = results.filter(character_id=character_id_int)
        if query:
            results = results.filter(title__icontains=query)
        if not query and not character_id:
            results = results.none()

        context.update(
            {
                "q": query,
                "character_id": character_id,
                "characters": Character.objects.all(),
                "results": results[:100],
            }
        )
        return context

    def get(self, request, *args, **kwargs):
        context = self.get_context_data(**kwargs)
        if request.htmx:
            return render(request, "catalog/_comics_results.html", context)
        return self.render_to_response(context)
