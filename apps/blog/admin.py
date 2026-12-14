from django.contrib import admin

from .models import Article, Category, Tag


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ["titre", "categorie", "statut", "date_publication"]
    list_filter = ["statut", "categorie", "tags"]
    search_fields = ["titre", "contenu"]
    prepopulated_fields = {"slug": ["titre"]}
    filter_horizontal = ["tags"]
    date_hierarchy = "date_publication"


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ["nom"]}


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    prepopulated_fields = {"slug": ["nom"]}
