from django.core.validators import FileExtensionValidator
from django.db import models

from .utils import optimize_image, validate_image_size, validate_pdf


class SiteSetting(models.Model):
    """Paramètres uniques du site, modifiables depuis l'administration."""

    nom = models.CharField("nom complet", max_length=120, default="Ismael NGNETZING")
    titre_pro = models.CharField(
        "titre professionnel", max_length=200,
        default="Technicien supérieur en électrotechnique · Électricité bâtiment & Photovoltaïque",
    )
    accroche = models.TextField("texte d'accroche", blank=True)
    photo = models.ImageField("photo", upload_to="profil/", blank=True, validators=[validate_image_size])

    # À propos
    presentation = models.TextField("présentation (À propos)", blank=True,
                                    help_text="Histoire, motivation, objectifs. Une ligne vide = nouveau paragraphe.")
    langues = models.CharField("langues", max_length=200, blank=True, default="Français, Anglais")
    zone_intervention = models.CharField("zone d'intervention", max_length=200, blank=True)
    disponibilite = models.CharField("disponibilité", max_length=200, blank=True,
                                     default="Ouvert aux opportunités : emploi, missions, télétravail")
    disponible = models.BooleanField("afficher le badge « Disponible »", default=True)

    # Coordonnées
    email_public = models.EmailField("e-mail public", blank=True)
    telephone = models.CharField("téléphone", max_length=40, blank=True)
    whatsapp = models.CharField("WhatsApp (format international, chiffres uniquement)", max_length=20, blank=True,
                                help_text="Ex. : 2376XXXXXXXX")
    linkedin = models.URLField("LinkedIn", blank=True)
    github = models.URLField("GitHub", blank=True)
    ville = models.CharField(max_length=100, blank=True)
    pays = models.CharField(max_length=100, blank=True, default="Cameroun")

    # CV
    cv = models.FileField("CV (PDF)", upload_to="cv/", blank=True,
                          validators=[FileExtensionValidator(["pdf"]), validate_pdf])
    cv_telechargements = models.PositiveIntegerField("téléchargements du CV", default=0, editable=False)

    # SEO et modules
    meta_description = models.CharField("description SEO par défaut", max_length=160, blank=True)
    image_partage = models.ImageField("image de partage (Open Graph)", upload_to="profil/", blank=True,
                                      help_text="1200 × 630 px conseillé")
    blog_actif = models.BooleanField("activer le module Blog", default=True)
    plausible_domain = models.CharField("domaine Plausible (statistiques)", max_length=120, blank=True,
                                        help_text="Laisser vide pour désactiver les statistiques.")

    # Pages légales
    mentions_legales = models.TextField("mentions légales", blank=True)
    politique_confidentialite = models.TextField("politique de confidentialité", blank=True)

    class Meta:
        verbose_name = "paramètres du site"
        verbose_name_plural = "paramètres du site"

    def __str__(self):
        return "Paramètres du site"

    def save(self, *args, **kwargs):
        self.pk = 1  # instance unique
        optimize_image(self.photo, max_width=800)
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        pass

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj

    @property
    def initiales(self):
        return "".join(p[0] for p in self.nom.split()[:2]).upper()


class KeyFigure(models.Model):
    """Chiffres clés affichés sur l'accueil."""

    site = models.ForeignKey(SiteSetting, on_delete=models.CASCADE, related_name="chiffres")
    valeur = models.PositiveIntegerField()
    suffixe = models.CharField(max_length=20, blank=True, help_text="Ex. : +, kWc, ans")
    prefixe = models.CharField(max_length=20, blank=True, help_text="Ex. : R+")
    libelle = models.CharField("libellé", max_length=100)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre"]
        verbose_name = "chiffre clé"
        verbose_name_plural = "chiffres clés"

    def __str__(self):
        return f"{self.prefixe}{self.valeur}{self.suffixe} {self.libelle}"


class Value(models.Model):
    """Valeurs et méthode de travail (page À propos)."""

    ICONES = [
        ("target", "Cible / rigueur"), ("shield", "Bouclier / sécurité"), ("book", "Livre / normes"),
        ("layers", "Calques / traçabilité"), ("users", "Équipe"), ("clock", "Délais"),
    ]
    titre = models.CharField(max_length=80)
    description = models.TextField()
    icone = models.CharField(max_length=20, choices=ICONES, default="target")
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre"]
        verbose_name = "valeur"
        verbose_name_plural = "valeurs et méthode"

    def __str__(self):
        return self.titre
