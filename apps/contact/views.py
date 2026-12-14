from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import FormView, TemplateView

from apps.core.models import SiteSetting
from apps.core.utils import client_ip, hash_ip
from apps.services.models import Service

from .emails import send_contact_emails
from .forms import ContactForm
from .models import ContactMessage


class ContactView(FormView):
    template_name = "contact/form.html"
    form_class = ContactForm
    success_url = reverse_lazy("contact:merci")

    def get_initial(self):
        """Préremplissage depuis les boutons « Demander un devis » (§5.7)."""
        initial = super().get_initial()
        objet = self.request.GET.get("objet")
        if objet in ContactMessage.Subject.values:
            initial["objet"] = objet
        slug = self.request.GET.get("service")
        if slug:
            service = Service.objects.filter(slug=slug).first()
            if service:
                initial["objet"] = ContactMessage.Subject.DEVIS
                initial["message"] = (f"Bonjour,\n\nJe souhaite obtenir un devis pour : {service.titre}.\n\n"
                                      "Description du projet : ")
        return initial

    def form_valid(self, form):
        ip_hash = hash_ip(client_ip(self.request))
        key = f"contact-rate:{ip_hash}"
        count = cache.get(key, 0)
        if count >= settings.CONTACT_RATE_LIMIT:
            messages.error(self.request, "Trop de messages envoyés. Merci de réessayer dans une heure.")
            return self.form_invalid(form)
        cache.set(key, count + 1, 3600)

        msg = form.save(commit=False)
        msg.ip_hachee = ip_hash
        msg.save()
        send_contact_emails(msg, SiteSetting.load(), self.request)
        self.request.session["contact_ok"] = True
        return super().form_valid(form)


class ThanksView(TemplateView):
    template_name = "contact/merci.html"

    def get(self, request, *args, **kwargs):
        if not request.session.pop("contact_ok", False):
            return redirect("contact:form")
        return super().get(request, *args, **kwargs)
