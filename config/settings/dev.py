"""Réglages de développement local."""
from .base import *  # noqa: F401,F403
from .base import INSTALLED_APPS, MIDDLEWARE, config

DEBUG = config("DEBUG", default=True, cast=bool)

# En développement, Django sert lui-même les fichiers statiques
MIDDLEWARE = [m for m in MIDDLEWARE if m != "whitenoise.middleware.WhiteNoiseMiddleware"]
INSTALLED_APPS = [a for a in INSTALLED_APPS if a != "whitenoise.runserver_nostatic"]
ALLOWED_HOSTS = ["*"]

# En développement, les e-mails s'affichent dans la console
EMAIL_BACKEND = config("EMAIL_BACKEND", default="django.core.mail.backends.console.EmailBackend")
