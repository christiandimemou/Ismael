from itertools import chain

from django.views.generic import TemplateView

from apps.core.models import Value

from .models import Experience, Formation, SkillCategory


class AboutView(TemplateView):
    template_name = "about/apropos.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["values"] = Value.objects.all()
        ctx["current_experience"] = Experience.objects.filter(en_cours=True).first()
        return ctx


class ParcoursView(TemplateView):
    template_name = "about/parcours.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        experiences = Experience.objects.prefetch_related("competences")
        formations = Formation.objects.all()
        # Frise chronologique unique, triée de la plus récente à la plus ancienne
        def sort_key(item):
            date = item.date_debut or item.date_fin
            return (item.en_cours, date.toordinal() if date else 0)

        for e in experiences:
            e.kind = "experience"
        for f in formations:
            f.kind = f.type
        ctx["timeline"] = sorted(chain(experiences, formations), key=sort_key, reverse=True)
        ctx["certifications"] = [f for f in formations if f.certificat or f.sur_demande]
        return ctx


class SkillsView(TemplateView):
    template_name = "about/competences.html"

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["categories"] = SkillCategory.objects.visible_with_skills()
        return ctx
