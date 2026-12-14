"""Filtres de gabarit du portfolio."""
import re

from django import template
from django.template.defaultfilters import linebreaks
from django.utils.safestring import mark_safe

register = template.Library()

HTML_RE = re.compile(r"<(p|h[1-6]|ul|ol|pre|div|table|blockquote)[\s>]", re.I)
SCRIPT_RE = re.compile(r"<\s*(script|iframe|object|embed)[^>]*>.*?<\s*/\s*\1\s*>|\son\w+\s*=\s*\"[^\"]*\"", re.I | re.S)


@register.filter
def rich(value):
    """
    Affiche un contenu saisi dans l'admin : HTML si le texte en contient
    (scripts retirés par précaution), sinon paragraphes automatiques.
    """
    if not value:
        return ""
    if HTML_RE.search(value):
        return mark_safe(SCRIPT_RE.sub("", value))
    # linebreaks échappe déjà le texte : on marque le résultat comme sûr
    return mark_safe(linebreaks(value, autoescape=True))


@register.filter
def lines(value):
    """Découpe un texte en liste de lignes non vides."""
    return [line.strip("-• ").strip() for line in (value or "").splitlines() if line.strip()]


@register.simple_tag(takes_context=True)
def query_replace(context, **kwargs):
    """Construit une querystring en remplaçant certains paramètres (filtres + pagination)."""
    params = context["request"].GET.copy()
    for key, value in kwargs.items():
        if value in ("", None):
            params.pop(key, None)
        else:
            params[key] = value
    if "page" not in kwargs:
        params.pop("page", None)  # un changement de filtre ramène à la page 1
    encoded = params.urlencode()
    return f"?{encoded}" if encoded else "?"
