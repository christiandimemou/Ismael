"""Outils partagés : optimisation d'images, hachage d'IP, validation de fichiers."""
import hashlib
import os
from io import BytesIO

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from PIL import Image, ImageOps

MAX_IMAGE_SIZE = 8 * 1024 * 1024  # 8 Mo avant optimisation


def optimize_image(field, max_width=1600, quality=80):
    """
    Redimensionne et convertit en WebP une image fraîchement téléversée
    (cahier des charges §11.1). Ne fait rien si l'image est déjà enregistrée.
    """
    if not field or getattr(field, "_committed", True):
        return
    try:
        img = Image.open(field)
        img = ImageOps.exif_transpose(img)
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA" if "A" in img.getbands() else "RGB")
        if img.width > max_width:
            ratio = max_width / img.width
            img = img.resize((max_width, int(img.height * ratio)), Image.LANCZOS)
        buffer = BytesIO()
        img.save(buffer, format="WEBP", quality=quality, method=6)
        name = os.path.splitext(os.path.basename(field.name))[0] + ".webp"
        field.save(name, ContentFile(buffer.getvalue()), save=False)
    except Exception:  # noqa: BLE001 - on conserve l'original en cas d'échec
        field.seek(0)


def validate_image_size(file):
    if file.size > MAX_IMAGE_SIZE:
        raise ValidationError("L'image ne doit pas dépasser 8 Mo.")


def validate_pdf(file):
    if file.size > 15 * 1024 * 1024:
        raise ValidationError("Le document ne doit pas dépasser 15 Mo.")
    head = file.read(5)
    file.seek(0)
    if head != b"%PDF-":
        raise ValidationError("Le fichier doit être un PDF valide.")


def hash_ip(ip):
    """Hache l'adresse IP avec la SECRET_KEY : l'IP brute n'est jamais stockée (§11.4)."""
    if not ip:
        return ""
    return hashlib.sha256(f"{settings.SECRET_KEY}:{ip}".encode()).hexdigest()


def client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR", "")
