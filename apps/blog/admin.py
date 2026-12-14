from django.contrib import admin
from django.utils import timezone
from django.utils.html import format_html

from .models import Article, Category, Tag


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ["titre", "etat", "categorie", "date_publication"]
    list_filter = ["statut", "categorie", "tags"]
    search_fields = ["titre", "contenu"]
    prepopulated_fields = {"slug": ["titre"]}
    filter_horizontal = ["tags"]
    date_hierarchy = "date_publication"

    @admin.display(description="État", ordering="statut")
    def etat(self, obj):
        if obj.statut == Article.Status.BROUILLON:
            return format_html('<span class="pf-badge">{}</span>', "Brouillon")
        if obj.date_publication > timezone.now():
            return format_html('<span class="pf-badge pf-badge-blue">{}</span>', "Programmé")
        return format_html('<span class="pf-badge pf-badge-ok">{}</span>', "Publié")


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ["nom"]}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ["nom"]}
