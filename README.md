# Portfolio – Ismael NGNETZING

Site portfolio professionnel (électricité du bâtiment, bureau d'études, photovoltaïque) développé avec **Python / Django 5.2 LTS**, conformément au cahier des charges v1.0 (décembre 2026).

- Templates Django + HTML5 + CSS sur mesure (aucun framework CSS à compiler)
- JavaScript natif, sans dépendance : menu mobile, mode sombre, animations au défilement, compteurs, lightbox, filtres, validation du formulaire
- Back-office complet via l'administration Django personnalisée

---

## 1. Installation locale

```bash
# 1. Activer l'environnement virtuel
venv\Scripts\activate            # Windows
source venv/bin/activate         # Linux / macOS

# 2. Installer les dépendances
pip install -r requirements.txt

# 3. Créer le fichier de configuration
copy .env.example .env           # Windows  (cp sous Linux/macOS)

# 4. Créer la base et charger les données de démonstration
python manage.py migrate
python manage.py seed_demo

# 5. Créer le compte administrateur
python manage.py createsuperuser

# 6. Lancer le serveur
python manage.py runserver
```

- Site : http://127.0.0.1:8087/
- Administration : http://127.0.0.1:8087/admin/ (adresse modifiable avec `ADMIN_URL` dans `.env` ; en production, préférez une adresse non standard)

> Le port par défaut est 8087 (`DEV_PORT` dans `.env`). Pour un autre port : `python manage.py runserver 9000`.

## 2. Structure du projet

```
config/
  settings/  base.py · dev.py · prod.py     réglages séparés
  urls.py  wsgi.py  asgi.py
apps/
  core/      accueil, page Photovoltaïque, paramètres du site (SiteSetting),
             CV, pages légales, sitemap, robots.txt, context processor,
             en-têtes de sécurité, optimisation d'images, commande seed_demo
  about/     Experience, Formation, SkillCategory, Skill
  projects/  Project, ProjectImage, ProjectDocument, Tool, PVSimulation
  services/  Service
  blog/      Article, Category, Tag (module activable)
  contact/   ContactMessage, formulaire, anti-spam, e-mails
templates/   base.html, partials/ (en-tête, pied, cartes…), pages par application
static/      css/main.css · js/main.js · js/theme-init.js · img/favicon.svg
tests/       tests des vues, du formulaire de contact et du CV
```

## 3. Utiliser le back-office

| Je veux… | Où dans l'admin |
|---|---|
| Modifier nom, titre, photo, accroche, coordonnées, chiffres clés | **Paramètres du site → Paramètres du site** |
| Remplacer le CV (PDF) / voir le nombre de téléchargements | Paramètres du site → section **CV** |
| Ajouter un projet | **Projets → Projets → Ajouter** (images et PDF en bas de la fiche) |
| Mettre un projet en avant sur l'accueil | Cocher **Mis en avant** dans la liste des projets |
| Dépublier un projet | Décocher **Publié**, ou utiliser l'action « Dépublier » |
| Ajouter une simulation PVsyst à la page Photovoltaïque | **Projets → Simulations PV** |
| Gérer compétences et niveaux | **Profil → Familles de compétences** (niveau de 1 à 5) |
| Ajouter une expérience, un diplôme ou un certificat | **Profil → Expériences / Formations et certifications** |
| Publier ou programmer un article | **Blog → Articles** : statut « Publié » et date future pour programmer |
| Activer / désactiver le blog | Paramètres du site → **Activer le module Blog** |
| Lire les messages, les marquer traités, les exporter en CSV | **Messages reçus** (actions groupées en haut de la liste) |

**Conseils de contenu**

- Les images téléversées sont automatiquement redimensionnées et converties en **WebP**.
- Dans les champs longs d'un projet ou d'un article, un texte simple suffit : une ligne vide crée un nouveau paragraphe. Le HTML (`<h2>`, `<ul>`, `<pre>`…) est aussi accepté.
- Champ **Chiffres clés du projet** : `Puissance: 36 kWc | PR: 81 %`.
- ⚠ Avant de publier, vérifiez que les plans et documents sont **anonymisés** et **autorisés à la diffusion** (cahier des charges §15).

> Les données chargées par `seed_demo` sont des **exemples** : dates, établissements, chiffres clés, projets et simulations doivent être remplacés par les informations réelles.

## 4. Tests

```bash
python manage.py test tests
```

Ces tests vérifient que toutes les pages répondent, ainsi que les filtres de projets, la désactivation du blog, l'URL d'administration, le formulaire de contact (enregistrement, deux e-mails, honeypot, pièce jointe refusée, limite de fréquence, préremplissage) et le compteur de téléchargements du CV.

## 5. Git

```bash
git init
git add .
git commit -m "Initialisation du portfolio Django"
git branch -M main
git checkout -b dev               # branche de développement (§8.1)
git remote add origin https://github.com/<compte>/<depot>.git
git push -u origin main dev
```

Le `.gitignore` exclut `venv/`, `.env`, `db.sqlite3`, `media/` et `staticfiles/` : **aucun secret ni fichier téléversé n'est versionné**.

## 6. Mise en production

1. Installer les dépendances de production : `pip install -r requirements-prod.txt`
2. Définir les variables d'environnement (voir `.env.example`) :
   `DJANGO_SETTINGS_MODULE=config.settings.prod`, `SECRET_KEY` (longue et aléatoire), `DEBUG=False`,
   `ALLOWED_HOSTS=mon-domaine.com,www.mon-domaine.com`, `CSRF_TRUSTED_ORIGINS=https://mon-domaine.com`,
   `DB_ENGINE=postgres` + `DB_*`, paramètres SMTP, `CONTACT_NOTIFY_EMAIL`, `ADMIN_URL` personnalisée.
3. Déployer :
   ```bash
   python manage.py migrate
   python manage.py collectstatic --noinput
   python manage.py check --deploy
   gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3
   ```
4. Nginx en proxy inverse vers Gunicorn, HTTPS avec Let's Encrypt, et `/media/` servi par Nginx.

Le réglage `prod.py` active déjà : redirection HTTPS, HSTS, cookies sécurisés, Content-Security-Policy, fichiers statiques compressés et mis en cache (WhiteNoise).

**Générer une SECRET_KEY :**
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

## 7. Sauvegarde et restauration

```bash
# Sauvegarde (hebdomadaire)
python manage.py dumpdata --natural-foreign --exclude contenttypes --exclude auth.permission --indent 2 > backup.json
tar czf media-backup.tar.gz media/
# PostgreSQL : pg_dump -Fc portfolio > portfolio.dump

# Restauration
python manage.py migrate
python manage.py loaddata backup.json
tar xzf media-backup.tar.gz
# PostgreSQL : pg_restore -d portfolio portfolio.dump
```

Testez régulièrement une restauration (critère de recette n°10).

## 8. Évolutions prévues (hors version 1.0)

- Version anglaise complète (i18n déjà activée dans les réglages)
- Éditeur riche (django-ckeditor-5) pour les articles et projets
- Double authentification (django-otp) et limitation des tentatives de connexion (django-axes)
- Mini-outils en ligne : section de câble, estimation de production PV
- Statistiques Plausible : renseigner le domaine dans les paramètres du site
