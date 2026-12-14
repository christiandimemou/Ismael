from django.contrib import admin

from .models import Experience, Formation, Skill, SkillCategory


class SkillInline(admin.TabularInline):
    model = Skill
    extra = 1


@admin.register(SkillCategory)
class SkillCategoryAdmin(admin.ModelAdmin):
    list_display = ["nom", "ordre", "visible"]
    list_editable = ["ordre", "visible"]
    prepopulated_fields = {"slug": ["nom"]}
    inlines = [SkillInline]


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ["nom", "categorie", "niveau", "ordre", "visible"]
    list_editable = ["niveau", "ordre", "visible"]
    list_filter = ["categorie", "niveau", "visible"]
    search_fields = ["nom"]


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ["poste", "organisme", "date_debut", "date_fin", "en_cours"]
    filter_horizontal = ["competences"]


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    list_display = ["intitule", "type", "etablissement", "date_fin", "en_cours"]
    list_filter = ["type"]
