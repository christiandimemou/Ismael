#!/usr/bin/env python
"""Utilitaire en ligne de commande de Django."""
import os
import sys


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.dev")
    try:
        from django.core.management import execute_from_command_line
        from django.core.management.commands.runserver import Command as RunserverCommand
        from decouple import config
    except ImportError as exc:
        raise ImportError(
            "Impossible d'importer Django. L'environnement virtuel est-il activé ?"
        ) from exc
    # Port par défaut de « runserver » (DEV_PORT dans .env, 8087 par défaut)
    RunserverCommand.default_port = config("DEV_PORT", default="8087")
    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
