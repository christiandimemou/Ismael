from django.core.validators import FileExtensionValidator, MaxValueValidator, MinValueValidator
from django.db import models
from django.db.models import Prefetch


class SkillCategoryQuerySet(models.QuerySet):
    def visible_with_skills(self):
        return self.filter(visible=True).prefetch_related(
            Prefetch("skills", queryset=Skill.objects.filter(visible=True))
        )


class SkillCategory(models.Model):
    nom = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.CharField(max_length=255, blank=True)
    icone = models.CharField(max_length=30, default="bolt",
                             help_text="Nom d'icône : bolt, drafting, sun, tools, users")
    ordre = models.PositiveSmallIntegerField(default=0)
    visible = models.BooleanField(default=True)

    objects = SkillCategoryQuerySet.as_manager()

    class Meta:
        ordering = ["ordre", "nom"]
        verbose_name = "famille de compétences"
        verbose_name_plural = "familles de compétences"

    def __str__(self):
        return self.nom


class Skill(models.Model):
    NIVEAUX = {1: "Notions", 2: "En cours d'apprentissage", 3: "Intermédiaire", 4: "Avancé", 5: "Expert"}

    nom = models.CharField(max_length=120)
    categorie = models.ForeignKey(SkillCategory, on_delete=models.CASCADE, related_name="skills")
    niveau = models.PositiveSmallIntegerField(
        default=3, validators=[MinValueValidator(1), MaxValueValidator(5)],
        help_text="1 = notions, 2 = en cours d'apprentissage, 3 = intermédiaire, 4 = avancé, 5 = expert",
    )
    ordre = models.PositiveSmallIntegerField(default=0)
    visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["ordre", "-niveau", "nom"]
        verbose_name = "compétence"

    def __str__(self):
        return self.nom

    @property
    def niveau_label(self):
        return self.NIVEAUX.get(self.niveau, "")

    @property
    def pourcentage(self):
        return self.niveau * 20


class Experience(models.Model):
    poste = models.CharField(max_length=150)
    organisme = models.CharField(max_length=150)
    lieu = models.CharField(max_length=120, blank=True)
    date_debut = models.DateField("date de début")
    date_fin = models.DateField("date de fin", null=True, blank=True)
    en_cours = models.BooleanField(default=False)
    description = models.TextField(help_text="Une mission par ligne.")
    competences = models.ManyToManyField(Skill, blank=True, related_name="experiences")

    class Meta:
        ordering = ["-en_cours", "-date_debut"]
        verbose_name = "expérience"

    def __str__(self):
        return f"{self.poste} – {self.organisme}"

    @property
    def missions(self):
        return [line.strip("-• ").strip() for line in self.description.splitlines() if line.strip()]


class Formation(models.Model):
    class Kind(models.TextChoices):
        DIPLOME = "diplome", "Diplôme"
        FORMATION = "formation", "Formation"
        CERTIFICATION = "certification", "Certification"

    type = models.CharField(max_length=20, choices=Kind.choices, default=Kind.DIPLOME)
    intitule = models.CharField(max_length=200)
    etablissement = models.CharField(max_length=200)
    lieu = models.CharField(max_length=120, blank=True)
    niveau = models.CharField(max_length=80, blank=True, help_text="Ex. : Bac+3, BTS")
    date_debut = models.DateField("date de début", null=True, blank=True)
    date_fin = models.DateField("date de fin", null=True, blank=True)
    en_cours = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    competences_acquises = models.CharField("compétences acquises", max_length=300, blank=True,
                                            help_text="Séparées par des virgules")
    certificat = models.FileField(upload_to="certificats/", blank=True,
                                  validators=[FileExtensionValidator(["pdf", "jpg", "jpeg", "png", "webp"])])
    sur_demande = models.BooleanField("document disponible sur demande", default=False,
                                      help_text="Affiche la mention au lieu du lien de téléchargement.")

    class Meta:
        ordering = ["-en_cours", "-date_fin", "-date_debut"]
        verbose_name = "formation / certification"
        verbose_name_plural = "formations et certifications"

    def __str__(self):
        return self.intitule

    @property
    def competences_list(self):
        return [c.strip() for c in self.competences_acquises.split(",") if c.strip()]
