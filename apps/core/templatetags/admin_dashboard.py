"""Données du tableau de bord de l'administration."""
from django import template

from apps.blog.models import Article
from apps.contact.models import ContactMessage
from apps.core.models import SiteSetting
from apps.projects.models import Project, PVSimulation

register = template.Library()


@register.simple_tag
def dashboard_stats():
    site = SiteSetting.load()
    messages = ContactMessage.objects.all()
    projects = Project.objects.all()
    return {
        "site": site,
        "unread": messages.filter(lu=False).count(),
        "to_process": messages.filter(traite=False).count(),
        "messages_total": messages.count(),
        "projects_published": projects.filter(publie=True).count(),
        "projects_total": projects.count(),
        "projects_featured": projects.filter(publie=True, mis_en_avant=True).count(),
        "articles_published": Article.objects.published().count(),
        "articles_draft": Article.objects.filter(statut=Article.Status.BROUILLON).count(),
        "simulations": PVSimulation.objects.filter(publie=True).count(),
        "cv_downloads": site.cv_telechargements,
        "has_cv": bool(site.cv),
        "has_photo": bool(site.photo),
        "recent_messages": messages[:5],
    }


@register.simple_tag
def site_settings():
    return SiteSetting.load()
