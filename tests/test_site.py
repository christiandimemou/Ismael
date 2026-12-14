"""Tests des vues principales, du formulaire de contact et du CV (cahier des charges §11.5 et §14.2)."""
import shutil
import tempfile

from django.conf import settings
from django.core import mail
from django.core.cache import cache
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, override_settings
from django.urls import reverse

from apps.blog.models import Article
from apps.contact.models import ContactMessage
from apps.core.models import SiteSetting
from apps.projects.models import Project

TEMP_MEDIA = tempfile.mkdtemp()


@override_settings(MEDIA_ROOT=TEMP_MEDIA, CONTACT_NOTIFY_EMAIL="owner@example.com",
                   EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend")
class SiteTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(TEMP_MEDIA, ignore_errors=True)

    def setUp(self):
        cache.clear()

    # --- Pages ---------------------------------------------------------
    def test_all_pages_respond(self):
        project = Project.objects.published().first()
        article = Article.objects.published().first()
        urls = [
            reverse("core:home"), reverse("about:apropos"), reverse("about:parcours"),
            reverse("about:competences"), reverse("projects:list"), project.get_absolute_url(),
            reverse("core:photovoltaique"), reverse("services:list"), reverse("blog:list"),
            article.get_absolute_url(), reverse("contact:form"), reverse("core:mentions"),
            reverse("core:confidentialite"), "/sitemap.xml", "/robots.txt",
        ]
        for url in urls:
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_single_h1_and_meta(self):
        html = self.client.get(reverse("core:home")).content.decode()
        self.assertEqual(html.count("<h1"), 1)
        self.assertIn('property="og:title"', html)
        self.assertIn("application/ld+json", html)

    def test_project_text_not_double_escaped(self):
        html = self.client.get(Project.objects.published().first().get_absolute_url()).content.decode()
        self.assertNotIn("&lt;p&gt;", html)
        self.assertNotIn("&amp;#x27;", html)

    def test_rich_filter_strips_scripts(self):
        from apps.core.templatetags.portfolio import rich
        self.assertNotIn("<script", rich("<p>ok</p><script>alert(1)</script>"))
        self.assertEqual(rich("a < b"), "<p>a &lt; b</p>")

    def test_404_page(self):
        response = self.client.get("/page-inexistante/")
        self.assertEqual(response.status_code, 404)

    def test_unpublished_project_hidden(self):
        p = Project.objects.first()
        p.publie = False
        p.save()
        self.assertEqual(self.client.get(p.get_absolute_url()).status_code, 404)
        self.assertNotContains(self.client.get(reverse("projects:list")), p.titre)

    def test_project_filters(self):
        r = self.client.get(reverse("projects:list"), {"categorie": "photovoltaique"})
        self.assertTrue(all(p.categorie == "photovoltaique" for p in r.context["projects"]))
        r = self.client.get(reverse("projects:list"), {"q": "PVsyst"})
        self.assertGreater(r.context["paginator"].count, 0)
        r = self.client.get(reverse("projects:list"), {"q": "zzzzzz"})
        self.assertContains(r, "Aucun projet")

    def test_blog_can_be_disabled(self):
        site = SiteSetting.load()
        site.blog_actif = False
        site.save()
        self.assertEqual(self.client.get(reverse("blog:list")).status_code, 404)

    def test_admin_requires_login(self):
        self.assertEqual(self.client.get(f"/{settings.ADMIN_URL}").status_code, 302)
        login = self.client.get(f"/{settings.ADMIN_URL}login/")
        self.assertContains(login, "css/admin.css")

    def test_admin_dashboard_and_pages(self):
        from django.apps import apps as django_apps
        from django.contrib.auth.models import User
        from django.urls import NoReverseMatch

        User.objects.create_superuser("admin-test", "a@example.com", "Mot-de-passe-solide-42")
        self.client.login(username="admin-test", password="Mot-de-passe-solide-42")
        home = self.client.get(reverse("admin:index"))
        self.assertContains(home, "Projets publiés")
        self.assertContains(home, "Derniers messages")
        # L'instance unique des paramètres s'ouvre directement en édition
        r = self.client.get(reverse("admin:core_sitesetting_changelist"))
        self.assertRedirects(r, reverse("admin:core_sitesetting_change", args=[1]))
        # Toutes les listes et tous les formulaires d'ajout de l'admin s'affichent
        for model in django_apps.get_models():
            meta = model._meta
            if meta.app_label not in ("core", "about", "projects", "services", "blog", "contact"):
                continue
            for view in ("changelist", "add"):
                try:
                    url = reverse(f"admin:{meta.app_label}_{meta.model_name}_{view}")
                except NoReverseMatch:
                    continue
                with self.subTest(url=url):
                    self.assertIn(self.client.get(url).status_code, (200, 302, 403))

    # --- Contact -------------------------------------------------------
    def _payload(self, **extra):
        data = {"nom": "Jean Test", "email": "jean@example.com", "objet": "devis",
                "message": "Bonjour, je souhaite une étude photovoltaïque pour ma maison.",
                "consentement": "on", "site_web": ""}
        data.update(extra)
        return data

    def test_contact_saves_and_sends_two_emails(self):
        r = self.client.post(reverse("contact:form"), self._payload())
        self.assertRedirects(r, reverse("contact:merci"))
        msg = ContactMessage.objects.get()
        self.assertEqual(len(msg.ip_hachee), 64)  # IP stockée hachée uniquement
        self.assertEqual(len(mail.outbox), 2)
        self.assertEqual(mail.outbox[0].to, ["owner@example.com"])
        self.assertEqual(mail.outbox[1].to, ["jean@example.com"])

    def test_contact_honeypot_blocks_bots(self):
        self.client.post(reverse("contact:form"), self._payload(site_web="http://spam.example"))
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_contact_rejects_bad_attachment(self):
        bad = SimpleUploadedFile("virus.exe", b"MZ...", content_type="application/octet-stream")
        r = self.client.post(reverse("contact:form"), self._payload(piece_jointe=bad))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

    @override_settings(CONTACT_RATE_LIMIT=2)
    def test_contact_rate_limit(self):
        for _ in range(3):
            self.client.post(reverse("contact:form"), self._payload())
        self.assertEqual(ContactMessage.objects.count(), 2)

    def test_contact_prefill_from_service(self):
        r = self.client.get(reverse("contact:form"), {"service": "simulation-pvsyst"})
        self.assertEqual(r.context["form"].initial["objet"], "devis")
        self.assertIn("Simulation PVsyst", r.context["form"].initial["message"])

    # --- CV -------------------------------------------------------------
    def test_cv_download_increments_counter(self):
        # Le bouton est toujours visible sur l'accueil
        self.assertContains(self.client.get(reverse("core:home")), "Télécharger mon CV")
        # Sans CV en ligne : redirection vers le formulaire de contact, pas d'erreur
        self.assertRedirects(self.client.get(reverse("core:cv")), f"{reverse('contact:form')}?objet=emploi")
        site = SiteSetting.load()
        site.cv = SimpleUploadedFile("cv.pdf", b"%PDF-1.4 test", content_type="application/pdf")
        site.save()
        r = self.client.get(reverse("core:cv"))
        self.assertEqual(r.status_code, 200)
        self.assertIn("attachment", r["Content-Disposition"])
        r.close()
        self.assertEqual(SiteSetting.load().cv_telechargements, 1)
