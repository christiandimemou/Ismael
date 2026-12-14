from django.db import models
from django.utils.text import slugify


class Service(models.Model):
    titre = models.CharField(max_length=150)
    slug = models.SlugField(unique=True, blank=True)
    icone = models.CharField(max_length=30, default="bolt", help_text="bolt, drafting, sun, chart, tools")
    accroche = models.CharField(max_length=200, blank=True)
    description = models.TextField()
    livrables = models.TextField(help_text="Un livrable par ligne.")
    delai_indicatif = models.CharField("délai indicatif", max_length=100, blank=True)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["ordre", "titre"]
        verbose_name = "service"

    def __str__(self):
        return self.titre

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.titre)[:50]
        super().save(*args, **kwargs)

    @property
    def livrables_list(self):
        return [line.strip("-• ").strip() for line in self.livrables.splitlines() if line.strip()]
