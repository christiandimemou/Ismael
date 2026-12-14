from .models import SiteSetting


def site_settings(request):
    """Injecte les paramètres du site dans tous les gabarits (§8.2)."""
    return {"site": SiteSetting.load()}
