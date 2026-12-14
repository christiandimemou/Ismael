from django.contrib import admin
from django.shortcuts import redirect
from django.urls import reverse

from .models import KeyFigure, SiteSetting, Value


class KeyFigureInline(admin.TabularInline):
    model = KeyFigure
    extra = 0


@admin.register(SiteSetting)
class SiteSettingAdmin(admin.ModelAdmin):
    inlines = [KeyFigureInline]
    readonly_fields = ["cv_telechargements"]
    fieldsets = [
        ("Identité", {"fields": ["nom", "titre_pro", "accroche", "photo"]}),
        ("À propos", {"fields": ["presentation", "langues", "zone_intervention", "disponibilite", "disponible"]}),
        ("Coordonnées et réseaux", {"fields": ["email_public", "telephone", "whatsapp", "linkedin", "github",
                                               "ville", "pays"]}),
        ("CV", {"fields": ["cv", "cv_telechargements"]}),
        ("Référencement et modules", {"fields": ["meta_description", "image_partage", "blog_actif",
                                                 "plausible_domain"]}),
        ("Pages légales", {"classes": ["collapse"], "fields": ["mentions_legales", "politique_confidentialite"]}),
    ]

    def changelist_view(self, request, extra_context=None):
        """Instance unique : on ouvre directement le formulaire au lieu d'une liste."""
        obj = SiteSetting.load()
        return redirect(reverse("admin:core_sitesetting_change", args=[obj.pk]))

    def has_add_permission(self, request):
        return not SiteSetting.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Value)
class ValueAdmin(admin.ModelAdmin):
    list_display = ["titre", "icone", "ordre"]
    list_editable = ["ordre"]
