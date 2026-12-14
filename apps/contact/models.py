import os
import uuid

from django.db import models


def attachment_path(instance, filename):
    """Nom de fichier aléatoire : la pièce jointe n'est pas devinable par son URL."""
    ext = os.path.splitext(filename)[1].lower()
    return f"contact/{uuid.uuid4().hex}{ext}"


class ContactMessage(models.Model):
    class Subject(models.TextChoices):
        EMPLOI = "emploi", "Proposition d'emploi"
        MISSION = "mission", "Mission / freelance"
        DEVIS = "devis", "Demande de devis / d'étude"
        AUTRE = "autre", "Autre"

    nom = models.CharField(max_length=120)
    email = models.EmailField("e-mail")
    telephone = models.CharField("téléphone", max_length=40, blank=True)
    objet = models.CharField(max_length=20, choices=Subject.choices, default=Subject.AUTRE)
    message = models.TextField()
    piece_jointe = models.FileField("pièce jointe", upload_to=attachment_path, blank=True)
    date = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)
    traite = models.BooleanField("traité", default=False)
    ip_hachee = models.CharField("IP hachée", max_length=64, blank=True, editable=False)

    class Meta:
        ordering = ["-date"]
        verbose_name = "message"
        verbose_name_plural = "messages reçus"

    def __str__(self):
        return f"{self.nom} – {self.get_objet_display()} ({self.date:%d/%m/%Y})"
