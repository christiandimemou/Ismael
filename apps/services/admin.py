from django.contrib import admin

from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ["titre", "delai_indicatif", "ordre"]
    list_editable = ["ordre"]
    prepopulated_fields = {"slug": ["titre"]}
