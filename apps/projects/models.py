from django.core.validators import FileExtensionValidator
from django.db import models
from django.urls import reverse
from django.utils.text import slugify

from apps.core.utils import optimize_image, validate_image_size, validate_pdf


class Tool(models.Model):
    nom = models.CharField(max_length=80, unique=True)
    logo = models.ImageField(upload_to="outils/", blank=True)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre", "nom"]
        verbose_name = "outil"

    def __str__(self):
        return self.nom


class ProjectQuerySet(models.QuerySet):
    def published(self):
        return self.filter(publie=True)


class Project(models.Model):
    class Category(models.TextChoices):
        BATIMENT = "batiment", "Électricité du bâtiment"
        PV = "photovoltaique", "Photovoltaïque"
        AUTOMATISME = "automatisme", "Automatisme & domotique"
        CHANTIER = "chantier", "Réalisation chantier"
        AUTRE = "autre", "Autres"

    titre = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    categorie = models.CharField("catégorie", max_length=30, choices=Category.choices, default=Category.BATIMENT)
    annee = models.PositiveSmallIntegerField("année")
    resume = models.CharField("résumé", max_length=300, help_text="Deux lignes maximum, affiché sur les cartes.")
    role = models.TextField("rôle exact", help_text="Ce que vous avez personnellement réalisé.")
    contexte = models.TextField(blank=True)
    perimetre = models.TextField("périmètre", blank=True)
    donnees_entree = models.TextField("données d'entrée", blank=True)
    hypotheses = models.TextField(blank=True)
    methode = models.TextField("méthode", blank=True)
    resultats = models.TextField("résultats", blank=True)
    difficultes = models.TextField("difficultés rencontrées", blank=True)
    enseignements = models.TextField(blank=True)
    chiffres = models.CharField(
        "chiffres clés du projet", max_length=300, blank=True,
        help_text="Format « libellé: valeur » séparés par « | ». Ex. : Puissance: 36 kWc | PR: 81 %",
    )
    outils = models.ManyToManyField(Tool, blank=True, related_name="projects")
    image_couverture = models.ImageField("image de couverture", upload_to="projets/couvertures/", blank=True,
                                         validators=[validate_image_size])
    mis_en_avant = models.BooleanField("mis en avant sur l'accueil", default=False)
    anonymise = models.BooleanField("documents anonymisés / autorisés à la diffusion", default=False)
    publie = models.BooleanField("publié", default=True)
    ordre = models.PositiveSmallIntegerField(default=0)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    objects = ProjectQuerySet.as_manager()

    class Meta:
        ordering = ["ordre", "-annee", "-date_creation"]
        verbose_name = "projet"

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.titre)[:200] or "projet"
            slug, i = base, 2
            while Project.objects.filter(slug=slug).exclude(pk=self.pk).exists():
                slug, i = f"{base}-{i}", i + 1
            self.slug = slug
        optimize_image(self.image_couverture)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("projects:detail", args=[self.slug])

    @property
    def chiffres_list(self):
        items = []
        for part in self.chiffres.split("|"):
            if ":" in part:
                label, value = part.split(":", 1)
                items.append((label.strip(), value.strip()))
        return items

    @property
    def sections(self):
        """Sections de la fiche projet, dans l'ordre de lecture d'un recruteur technique."""
        fields = [
            ("contexte", "Contexte", "info"), ("perimetre", "Périmètre", "layers"),
            ("donnees_entree", "Données d'entrée", "database"), ("hypotheses", "Hypothèses", "book"),
            ("methode", "Méthode", "drafting"), ("resultats", "Résultats", "chart"),
            ("difficultes", "Difficultés rencontrées", "alert"), ("enseignements", "Enseignements", "target"),
        ]
        return [(label, getattr(self, f), icon) for f, label, icon in fields if getattr(self, f)]


class ProjectImage(models.Model):
    projet = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="images")
    image = models.ImageField(upload_to="projets/galerie/", validators=[validate_image_size])
    legende = models.CharField("légende", max_length=200, blank=True)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre"]
        verbose_name = "image"

    def __str__(self):
        return self.legende or f"Image {self.pk}"

    def save(self, *args, **kwargs):
        optimize_image(self.image)
        super().save(*args, **kwargs)


class ProjectDocument(models.Model):
    projet = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="documents")
    titre = models.CharField(max_length=200)
    fichier = models.FileField(upload_to="projets/documents/",
                               validators=[FileExtensionValidator(["pdf"]), validate_pdf])
    description = models.CharField(max_length=300, blank=True)
    public = models.BooleanField(default=True, help_text="Décocher pour afficher « disponible sur demande ».")

    class Meta:
        verbose_name = "document"

    def __str__(self):
        return self.titre


class PVSimulation(models.Model):
    """Résultat de simulation PVsyst présenté sur la page Photovoltaïque (§5.6)."""

    class SystemType(models.TextChoices):
        AUTOCONSO = "autoconsommation", "Autoconsommation"
        INJECTION = "injection", "Injection réseau"
        ISOLE = "isole", "Site isolé avec stockage"

    titre = models.CharField(max_length=200)
    projet = models.ForeignKey(Project, on_delete=models.SET_NULL, null=True, blank=True,
                               related_name="simulations")
    type_systeme = models.CharField("type de système", max_length=20, choices=SystemType.choices)
    niveau_tension = models.CharField("niveau de tension", max_length=10, choices=[("BT", "BT"), ("MT", "MT")],
                                      default="BT")
    puissance_kwc = models.DecimalField("puissance (kWc)", max_digits=8, decimal_places=2)
    production_kwh = models.PositiveIntegerField("production annuelle (kWh/an)")
    ratio_performance = models.DecimalField("ratio de performance (%)", max_digits=5, decimal_places=1)
    productible = models.PositiveIntegerField("productible spécifique (kWh/kWc/an)", null=True, blank=True)
    pertes = models.CharField("principales pertes", max_length=250, blank=True)
    image = models.ImageField("capture PVsyst", upload_to="pv/", blank=True, validators=[validate_image_size])
    commentaire = models.TextField(blank=True)
    publie = models.BooleanField(default=True)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre"]
        verbose_name = "simulation PV"
        verbose_name_plural = "simulations PV"

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        optimize_image(self.image)
        super().save(*args, **kwargs)
