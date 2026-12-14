from django.http import Http404
from django.views.generic import DetailView, ListView

from apps.core.models import SiteSetting

from .models import Article, Category


class BlogEnabledMixin:
    """Le module blog est activable depuis l'administration (§4.1)."""

    def dispatch(self, request, *args, **kwargs):
        if not SiteSetting.load().blog_actif:
            raise Http404("Le blog n'est pas activé.")
        return super().dispatch(request, *args, **kwargs)


class ArticleListView(BlogEnabledMixin, ListView):
    template_name = "blog/list.html"
    context_object_name = "articles"
    paginate_by = 9

    def get_queryset(self):
        qs = Article.objects.published().select_related("categorie").prefetch_related("tags")
        if self.request.GET.get("categorie"):
            qs = qs.filter(categorie__slug=self.request.GET["categorie"])
        if self.request.GET.get("tag"):
            qs = qs.filter(tags__slug=self.request.GET["tag"])
        return qs

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = Category.objects.filter(articles__statut=Article.Status.PUBLIE).distinct()
        ctx["current"] = self.request.GET
        return ctx


class ArticleDetailView(BlogEnabledMixin, DetailView):
    template_name = "blog/detail.html"
    context_object_name = "article"

    def get_queryset(self):
        return Article.objects.published().select_related("categorie").prefetch_related("tags")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["recent"] = Article.objects.published().exclude(pk=self.object.pk)[:3]
        return ctx
