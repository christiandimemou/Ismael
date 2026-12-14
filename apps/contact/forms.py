import os

from django import forms

from .models import ContactMessage

ALLOWED_EXTENSIONS = {".pdf", ".jpg", ".jpeg", ".png", ".docx"}
MAX_ATTACHMENT_SIZE = 5 * 1024 * 1024  # 5 Mo


class ContactForm(forms.ModelForm):
    # Champ piège (honeypot) : invisible pour un humain, rempli par les robots
    site_web = forms.CharField(required=False, label="Ne pas remplir",
                               widget=forms.TextInput(attrs={"tabindex": "-1", "autocomplete": "off"}))
    consentement = forms.BooleanField(
        label="J'accepte que mes données soient utilisées pour répondre à ma demande.",
        error_messages={"required": "Votre accord est nécessaire pour traiter votre message."},
    )

    class Meta:
        model = ContactMessage
        fields = ["nom", "email", "telephone", "objet", "message", "piece_jointe"]
        widgets = {
            "nom": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Votre nom"}),
            "email": forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "vous@exemple.com"}),
            "telephone": forms.TextInput(attrs={"autocomplete": "tel", "placeholder": "+237 …"}),
            "message": forms.Textarea(attrs={"rows": 6, "placeholder": "Décrivez votre besoin…",
                                             "minlength": 20, "maxlength": 5000}),
            "piece_jointe": forms.ClearableFileInput(attrs={"accept": ",".join(sorted(ALLOWED_EXTENSIONS))}),
        }

    def clean_site_web(self):
        if self.cleaned_data.get("site_web"):
            raise forms.ValidationError("Requête invalide.")
        return ""

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 20:
            raise forms.ValidationError("Votre message est un peu court (20 caractères minimum).")
        if message.lower().count("http") > 3:
            raise forms.ValidationError("Trop de liens dans le message.")
        return message

    def clean_piece_jointe(self):
        f = self.cleaned_data.get("piece_jointe")
        if not f:
            return f
        ext = os.path.splitext(f.name)[1].lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise forms.ValidationError("Formats acceptés : PDF, JPG, PNG, DOCX.")
        if f.size > MAX_ATTACHMENT_SIZE:
            raise forms.ValidationError("La pièce jointe ne doit pas dépasser 5 Mo.")
        return f
