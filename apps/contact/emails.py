import logging

from django.conf import settings
from django.core.mail import EmailMessage, send_mail
from django.template.loader import render_to_string

logger = logging.getLogger(__name__)


def send_contact_emails(msg, site, request):
    """Notification au propriétaire + accusé de réception à l'expéditeur (§5.9)."""
    owner = settings.CONTACT_NOTIFY_EMAIL or site.email_public
    admin_url = request.build_absolute_uri(f"/{settings.ADMIN_URL}contact/contactmessage/{msg.pk}/change/")
    try:
        if owner:
            notif = EmailMessage(
                subject=f"[Portfolio] {msg.get_objet_display()} – {msg.nom}",
                body=render_to_string("contact/email_notification.txt", {"msg": msg, "admin_url": admin_url}),
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[owner],
                reply_to=[msg.email],
            )
            notif.send()
        send_mail(
            subject=f"Votre message a bien été reçu – {site.nom}",
            message=render_to_string("contact/email_accuse.txt", {"msg": msg, "site": site}),
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[msg.email],
        )
    except Exception:  # noqa: BLE001 - le message est déjà en base, on ne bloque pas l'utilisateur
        logger.exception("Échec de l'envoi des e-mails de contact (message #%s)", msg.pk)
