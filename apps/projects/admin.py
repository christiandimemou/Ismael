from django.contrib import admin
from django.utils.html import format_html

from .models import Project, ProjectDocument, ProjectImage, PVSimulation, Tool


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1
    fields = ["apercu", "image", "legende", "ordre"]
    readonly_fields = ["apercu"]

    @admin.display(description="Aperçu")
    def apercu(self, obj):
        if obj.pk and obj.image:
            return format_html('<img src="{}" style="height:60px;border-radius:4px">', obj.image.url)
        return "–"


class ProjectDocumentInline(admin.TabularInline):
    model = ProjectDocument
    extra = 0


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ["titre", "categorie", "annee", "mis_en_avant", "anonymise", "publie", "ordre"]
    list_editable = ["mis_en_avant", "publie", "ordre"]
    list_filter = ["categorie", "annee", "publie", "mis_en_avant", "anonymise", "outils"]
    search_fields = ["titre", "resume", "contexte"]
    prepopulated_fields = {"slug": ["titre"]}
    filter_horizontal = ["outils"]
    inlines = [ProjectImageInline, ProjectDocumentInline]
    actions = ["publier", "depublier"]
    fieldsets = [
        ("Identification", {"fields": ["titre", "slug", "categorie", "annee", "resume", "image_couverture",
                                       "outils", "chiffres"]}),
        ("Fiche technique", {"fields": ["role", "contexte", "perimetre", "donnees_entree", "hypotheses",
                                        "methode", "resultats", "difficultes", "enseignements"]}),
        ("Publication", {"fields": ["anonymise", "publie", "mis_en_avant", "ordre"],
                         "description": "⚠ Vérifiez que les documents sont anonymisés et autorisés "
                                        "à la diffusion avant publication (cahier des charges §15)."}),
    ]

    @admin.action(description="Publier les projets sélectionnés")
    def publier(self, request, queryset):
        queryset.update(publie=True)

    @admin.action(description="Dépublier les projets sélectionnés")
    def depublier(self, request, queryset):
        queryset.update(publie=False)


@admin.register(Tool)
class ToolAdmin(admin.ModelAdmin):
    list_display = ["nom", "ordre"]
    list_editable = ["ordre"]


@admin.register(PVSimulation)
class PVSimulationAdmin(admin.ModelAdmin):
    list_display = ["titre", "type_systeme", "niveau_tension", "puissance_kwc", "production_kwh",
                    "ratio_performance", "publie"]
    list_filter = ["type_systeme", "niveau_tension", "publie"]
