import csv

from django.contrib import admin
from django.http import HttpResponse
from django.utils import timezone

from .models import ContactMessage


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ["nom", "email", "objet", "date", "lu", "traite"]
    list_filter = ["objet", "lu", "traite", "date"]
    search_fields = ["nom", "email", "message"]
    readonly_fields = ["nom", "email", "telephone", "objet", "message", "piece_jointe", "date", "ip_hachee"]
    list_editable = ["traite"]
    actions = ["marquer_lu", "marquer_traite", "exporter_csv"]
    date_hierarchy = "date"

    def has_add_permission(self, request):
        return False

    def change_view(self, request, object_id, form_url="", extra_context=None):
        ContactMessage.objects.filter(pk=object_id, lu=False).update(lu=True)
        return super().change_view(request, object_id, form_url, extra_context)

    @admin.action(description="Marquer comme lu")
    def marquer_lu(self, request, queryset):
        queryset.update(lu=True)

    @admin.action(description="Marquer comme traité")
    def marquer_traite(self, request, queryset):
        queryset.update(lu=True, traite=True)

    @admin.action(description="Exporter en CSV")
    def exporter_csv(self, request, queryset):
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = f'attachment; filename="messages-{timezone.now():%Y%m%d}.csv"'
        response.write("﻿")  # BOM pour Excel
        writer = csv.writer(response, delimiter=";")
        writer.writerow(["Date", "Nom", "E-mail", "Téléphone", "Objet", "Message", "Lu", "Traité"])
        for m in queryset:
            writer.writerow([f"{timezone.localtime(m.date):%d/%m/%Y %H:%M}", m.nom, m.email, m.telephone,
                             m.get_objet_display(), m.message, "oui" if m.lu else "non",
                             "oui" if m.traite else "non"])
        return response
