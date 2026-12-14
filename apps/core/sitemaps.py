from django.contrib.sitemaps import Sitemap
from django.urls import reverse

from apps.blog.models import Article
from apps.projects.models import Project


class StaticSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.8

    def items(self):
        return ["core:home", "about:apropos", "about:parcours", "about:competences", "projects:list",
                "core:photovoltaique", "services:list", "blog:list", "contact:form",
                "core:mentions", "core:confidentialite"]

    def location(self, item):
        return reverse(item)


class ProjectSitemap(Sitemap):
    changefreq = "monthly"
    priority = 0.9

    def items(self):
        return Project.objects.published()

    def lastmod(self, obj):
        return obj.date_modification


class ArticleSitemap(Sitemap):
    changefreq = "weekly"
    priority = 0.6

    def items(self):
        return Article.objects.published()

    def lastmod(self, obj):
        return obj.date_modification


sitemaps = {"static": StaticSitemap, "projets": ProjectSitemap, "articles": ArticleSitemap}
