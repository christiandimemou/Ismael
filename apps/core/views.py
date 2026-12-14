from django.contrib import messages
from django.db.models import F
from django.http import FileResponse, HttpResponse, HttpResponseServerError
from django.shortcuts import redirect, render
from django.template import loader
from django.urls import reverse
from django.views.generic import TemplateView

from apps.about.models import SkillCategory
from apps.projects.models import Project, PVSimulation
from apps.services.models import Service

from .models import SiteSetting


class HomeView(TemplateView):
    template_name = "core/home.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        published = Project.objects.published().prefetch_related("outils")
        ctx["featured_projects"] = (published.filter(mis_en_avant=True)[:3] or published[:3])
        ctx["skill_categories"] = SkillCategory.objects.visible_with_skills()[:4]
        ctx["services"] = Service.objects.all()[:4]
        ctx["pv_projects_count"] = published.filter(categorie=Project.Category.PV).count()
        return ctx


class PhotovoltaicView(TemplateView):
    template_name = "core/photovoltaique.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["simulations"] = PVSimulation.objects.filter(publie=True).select_related("projet")
        ctx["pv_projects"] = Project.objects.published().filter(categorie=Project.Category.PV)[:3]
        ctx["pv_skills"] = SkillCategory.objects.visible_with_skills().filter(slug="photovoltaique").first()
        return ctx


class LegalView(TemplateView):
    template_name = "core/legal.html"
    page = "mentions"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["page"] = self.page
        return ctx


def download_cv(request):
    """Sert le CV et incrémente le compteur de téléchargements (§5.10)."""
    site = SiteSetting.load()
    if not site.cv:
        # Pas encore de CV en ligne : on propose de le demander plutôt qu'une page d'erreur
        messages.info(request, "Mon CV sera bientôt en ligne. Demandez-le via ce formulaire, je vous l'envoie rapidement.")
        return redirect(f"{reverse('contact:form')}?objet=emploi")
    SiteSetting.objects.filter(pk=site.pk).update(cv_telechargements=F("cv_telechargements") + 1)
    filename = f"CV-{site.nom.replace(' ', '-')}.pdf"
    return FileResponse(site.cv.open("rb"), as_attachment=True, filename=filename,
                        content_type="application/pdf")


def robots_txt(request):
    lines = [
        "User-agent: *",
        "Disallow: /contact/merci/",
        "Disallow: /cv/telecharger/",
        "",
        f"Sitemap: {request.build_absolute_uri(reverse('sitemap'))}",
    ]
    return HttpResponse("\n".join(lines), content_type="text/plain")


def error_404(request, exception=None):
    return render(request, "404.html", status=404)


def error_500(request):
    # Rendu sans contexte de requête : la base de données peut être la cause de l'erreur
    return HttpResponseServerError(loader.get_template("500.html").render())
