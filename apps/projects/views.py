from django.db.models import Q
from django.views.generic import DetailView, ListView

from .models import Project, Tool


class ProjectListView(ListView):
    """Liste filtrable : catégorie, année, outil et recherche par mot-clé (§5.5)."""

    template_name = "projects/list.html"
    context_object_name = "projects"
    paginate_by = 6

    def get_queryset(self):
        qs = Project.objects.published().prefetch_related("outils")
        p = self.request.GET
        if p.get("categorie"):
            qs = qs.filter(categorie=p["categorie"])
        if p.get("annee", "").isdigit():
            qs = qs.filter(annee=int(p["annee"]))
        if p.get("outil"):
            qs = qs.filter(outils__nom=p["outil"])
        if p.get("q"):
            q = p["q"].strip()
            qs = qs.filter(Q(titre__icontains=q) | Q(resume__icontains=q) | Q(contexte__icontains=q)
                           | Q(outils__nom__icontains=q))
        return qs.distinct()

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        published = Project.objects.published()
        ctx["categories"] = [c for c in Project.Category.choices
                             if published.filter(categorie=c[0]).exists()]
        ctx["years"] = published.values_list("annee", flat=True).distinct().order_by("-annee")
        ctx["tools"] = Tool.objects.filter(projects__publie=True).distinct()
        ctx["current"] = self.request.GET
        params = self.request.GET.copy()
        params.pop("page", None)
        ctx["querystring"] = params.urlencode()
        ctx["total"] = published.count()
        return ctx


class ProjectDetailView(DetailView):
    template_name = "projects/detail.html"
    context_object_name = "project"

    def get_queryset(self):
        return Project.objects.published().prefetch_related("outils", "images", "documents")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        p = self.object
        ctx["related"] = (Project.objects.published().filter(categorie=p.categorie)
                          .exclude(pk=p.pk).prefetch_related("outils")[:3])
        published = list(Project.objects.published().values_list("slug", "titre"))
        idx = next((i for i, (s, _) in enumerate(published) if s == p.slug), 0)
        ctx["previous"] = published[idx - 1] if idx > 0 else None
        ctx["next"] = published[idx + 1] if idx < len(published) - 1 else None
        return ctx
