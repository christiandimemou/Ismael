import math
import re

from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify

from apps.core.utils import optimize_image, validate_image_size


class Category(models.Model):
    nom = models.CharField(max_length=80)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "catégorie"

    def __str__(self):
        return self.nom


class Tag(models.Model):
    nom = models.CharField(max_length=50)
    slug = models.SlugField(unique=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "étiquette"

    def __str__(self):
        return self.nom


class ArticleQuerySet(models.QuerySet):
    def published(self):
        """Articles publiés dont la date de publication est atteinte (publication programmée)."""
        return self.filter(statut=Article.Status.PUBLIE, date_publication__lte=timezone.now())


class Article(models.Model):
    class Status(models.TextChoices):
        BROUILLON = "brouillon", "Brouillon"
        PUBLIE = "publie", "Publié"

    titre = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    extrait = models.CharField(max_length=300, blank=True)
    contenu = models.TextField(help_text="Texte simple (une ligne vide = nouveau paragraphe) ou HTML "
                                         "(balises <h2>, <p>, <ul>, <pre>, <strong>…).")
    image = models.ImageField("image d'en-tête", upload_to="blog/", blank=True, validators=[validate_image_size])
    categorie = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True,
                                  related_name="articles")
    tags = models.ManyToManyField(Tag, blank=True, related_name="articles")
    statut = models.CharField(max_length=20, choices=Status.choices, default=Status.BROUILLON)
    date_publication = models.DateTimeField(default=timezone.now,
                                            help_text="Une date future programme la publication.")
    date_modification = models.DateTimeField(auto_now=True)

    objects = ArticleQuerySet.as_manager()

    class Meta:
        ordering = ["-date_publication"]
        verbose_name = "article"

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)[:200]
        optimize_image(self.image)
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse("blog:detail", args=[self.slug])

    @property
    def temps_lecture(self):
        words = len(re.sub(r"<[^>]+>", " ", self.contenu).split())
        return max(1, math.ceil(words / 200))
