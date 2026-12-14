"""
Jeu de données de démonstration (cahier des charges §11.5 et §14.1).

    python manage.py seed_demo          # crée les données si la base est vide
    python manage.py seed_demo --reset  # efface puis recrée les données de démonstration

Les textes, dates et chiffres sont des EXEMPLES à remplacer par les contenus réels
depuis l'administration.
"""
from datetime import date

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.about.models import Experience, Formation, Skill, SkillCategory
from apps.blog.models import Article, Category, Tag
from apps.core.models import KeyFigure, SiteSetting, Value
from apps.projects.models import Project, PVSimulation, Tool
from apps.services.models import Service


class Command(BaseCommand):
    help = "Charge un jeu de données de démonstration pour le portfolio."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Supprime les données existantes avant le chargement.")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            for model in (PVSimulation, Project, Tool, Experience, Formation, Skill, SkillCategory,
                          Service, Article, Category, Tag, Value, KeyFigure):
                model.objects.all().delete()
        elif Project.objects.exists():
            self.stdout.write(self.style.WARNING("Des données existent déjà. Utilisez --reset pour les remplacer."))
            return

        self.site()
        skills = self.skills()
        self.parcours(skills)
        tools = self.tools()
        projects = self.projects(tools)
        self.simulations(projects)
        self.services()
        self.blog()
        self.stdout.write(self.style.SUCCESS("Données de démonstration chargées."))

    # ------------------------------------------------------------------
    def site(self):
        s = SiteSetting.load()
        s.nom = "Ismael NGNETZING"
        s.titre_pro = "Technicien supérieur en électrotechnique · Électricité bâtiment & Photovoltaïque"
        s.accroche = ("Électricien sur un bâtiment R+7 et formé en bureau d'études, je conçois des plans CFO-CFA "
                      "et je me spécialise dans la conception photovoltaïque BT/MT avec PVsyst.")
        s.presentation = (
            "Titulaire d'un BTS en électrotechnique et d'une licence professionnelle en électrotechnique, "
            "électronique et automatisme, j'ai construit mon expérience sur le terrain, comme électricien sur un "
            "projet de bâtiment R+7 à usage mixte (bureaux et logements) de type SS-RDJ-RDC-R+7.\n\n"
            "Sur ce chantier, j'ai participé à la conception des plans courants forts et courants faibles (CFO-CFA), "
            "ce qui m'a donné le goût des études. J'ai ensuite suivi une formation en bureau d'études électricité "
            "pour structurer ma méthode : bilans de puissance, notes de calcul, schémas unifilaires, nomenclatures.\n\n"
            "Aujourd'hui, je me spécialise en conception photovoltaïque, en basse et moyenne tension, avec la "
            "simulation PVsyst. Mon objectif : rejoindre un bureau d'études ou un intégrateur solaire et mettre ma "
            "double culture terrain / études au service de projets fiables, conformes et performants."
        )
        s.langues = "Français (courant), Anglais (intermédiaire)"
        s.zone_intervention = "Cameroun · missions à distance possibles"
        s.disponibilite = "Ouvert aux opportunités : emploi, missions, télétravail"
        s.pays = "Cameroun"
        s.meta_description = ("Portfolio d'Ismael NGNETZING, technicien en électrotechnique : plans CFO-CFA, "
                              "bureau d'études électricité et conception photovoltaïque PVsyst au Cameroun.")
        s.blog_actif = True
        s.save()

        s.chiffres.all().delete()
        for i, (prefixe, valeur, suffixe, libelle) in enumerate([
            ("", 3, "+", "années d'expérience terrain"),
            ("", 6, "", "projets documentés"),
            ("R+", 7, "", "bâtiment étudié (CFO-CFA)"),
            ("", 250, " kWc", "puissance PV étudiée"),
        ]):
            KeyFigure.objects.create(site=s, prefixe=prefixe, valeur=valeur, suffixe=suffixe, libelle=libelle, ordre=i)

        for i, (titre, icone, desc) in enumerate([
            ("Rigueur", "target", "Des calculs vérifiés, des hypothèses explicites et des plans cohérents d'une révision à l'autre."),
            ("Respect des normes", "book", "NF C 15-100, guides UTE C 15-712 : la conformité guide chaque choix technique."),
            ("Sécurité", "shield", "Sécurité des personnes et des biens, sur le chantier comme dans la conception."),
            ("Traçabilité", "layers", "Chaque livrable est daté, indicé et justifié par une note de calcul."),
        ]):
            Value.objects.create(titre=titre, icone=icone, description=desc, ordre=i)

    def skills(self):
        data = [
            ("Électricité du bâtiment (CFO-CFA)", "electricite-batiment", "bolt",
             "Conception et réalisation des installations courants forts et courants faibles.",
             [("Plans d'éclairage et de distribution", 4), ("Schémas unifilaires", 4), ("Bilans de puissance", 3),
              ("Dimensionnement câbles et protections", 3), ("Mise à la terre", 3), ("Norme NF C 15-100", 3)]),
            ("Bureau d'études", "bureau-etudes", "drafting",
             "Production de livrables d'études structurés et coordonnés.",
             [("Conception de plans", 3), ("Notes de calcul", 3), ("Nomenclatures", 3),
              ("Coordination tous corps d'état", 2), ("Suivi de chantier", 4)]),
            ("Photovoltaïque", "photovoltaique", "sun",
             "Conception de systèmes PV en basse et moyenne tension.",
             [("Dimensionnement BT", 3), ("Dimensionnement MT", 2), ("Choix modules et onduleurs", 3),
              ("String sizing", 3), ("Protections DC/AC", 3), ("Simulation PVsyst", 3),
              ("Estimation de production et rentabilité", 2)]),
            ("Outils logiciels", "outils", "tools", "Logiciels de conception, de calcul et de développement.",
             [("AutoCAD", 4), ("Dialux", 3), ("PVsyst", 3), ("Excel", 4), ("LOCOPLC (formation)", 2),
              ("Python / Django", 2), ("Git", 2)]),
            ("Compétences transversales", "transversales", "users", "Savoir-être et méthodes de travail.",
             [("Lecture de plans", 4), ("Rédaction technique", 3), ("Travail en équipe", 4),
              ("Respect des délais", 4), ("Sécurité sur chantier", 4)]),
        ]
        created = {}
        for i, (nom, slug, icone, desc, items) in enumerate(data):
            cat = SkillCategory.objects.create(nom=nom, slug=slug, icone=icone, description=desc, ordre=i)
            for j, (skill, lvl) in enumerate(items):
                created[skill] = Skill.objects.create(nom=skill, categorie=cat, niveau=lvl, ordre=j)
        return created

    def parcours(self, skills):
        exp = Experience.objects.create(
            poste="Électricien bâtiment", organisme="Entreprise d'électricité générale (chantier R+7)",
            lieu="Cameroun", date_debut=date(2023, 3, 1), en_cours=True,
            description=(
                "Installation des réseaux courants forts et courants faibles d'un bâtiment SS-RDJ-RDC-R+7 "
                "(bureaux et logements)\n"
                "Participation à la conception des plans CFO-CFA : éclairage, prises, distribution\n"
                "Pose et raccordement des tableaux divisionnaires, cheminements et câblage\n"
                "Lecture de plans, autocontrôle et respect des règles de sécurité sur chantier"
            ),
        )
        exp.competences.set([skills[k] for k in ("Plans d'éclairage et de distribution", "Schémas unifilaires",
                                                  "Suivi de chantier", "Lecture de plans", "AutoCAD")])
        Formation.objects.create(
            type=Formation.Kind.FORMATION, intitule="Spécialisation en conception photovoltaïque (BT / MT, PVsyst)",
            etablissement="Formation continue", date_debut=date(2025, 9, 1), en_cours=True,
            description="Dimensionnement de systèmes PV raccordés et autonomes, simulation PVsyst, protections et "
                        "raccordement MT.",
            competences_acquises="PVsyst, String sizing, Protections DC/AC, Raccordement MT",
        )
        Formation.objects.create(
            type=Formation.Kind.CERTIFICATION, intitule="Formation bureau d'études électricité",
            etablissement="Centre de formation (à préciser)", date_debut=date(2024, 6, 1), date_fin=date(2024, 12, 1),
            description="Méthodologie d'études : bilans de puissance, notes de calcul, plans et nomenclatures.",
            competences_acquises="Notes de calcul, Bilans de puissance, AutoCAD, Dialux", sur_demande=True,
        )
        Formation.objects.create(
            type=Formation.Kind.DIPLOME,
            intitule="Licence professionnelle en électrotechnique, électronique et automatisme",
            etablissement="Établissement à préciser", niveau="Bac+3", date_debut=date(2021, 10, 1),
            date_fin=date(2022, 7, 1),
            description="Électrotechnique, électronique de puissance, automatismes industriels et domotique.",
            competences_acquises="Automatisme, LOCOPLC, Électronique de puissance", sur_demande=True,
        )
        Formation.objects.create(
            type=Formation.Kind.DIPLOME, intitule="BTS Électrotechnique (technicien supérieur)",
            etablissement="Établissement à préciser", niveau="Bac+2", date_debut=date(2019, 10, 1),
            date_fin=date(2021, 7, 1),
            description="Installations électriques, machines électriques, distribution BT.",
            competences_acquises="Distribution BT, Machines électriques, Schémas", sur_demande=True,
        )

    def tools(self):
        return {nom: Tool.objects.create(nom=nom, ordre=i) for i, nom in enumerate(
            ["AutoCAD", "Dialux", "PVsyst", "Excel", "LOCOPLC", "Python"])}

    def projects(self, tools):
        T = tools
        data = [
            dict(titre="Plans CFO-CFA d'un bâtiment R+7 à usage mixte", categorie=Project.Category.BATIMENT,
                 annee=2024, mis_en_avant=True, anonymise=True, outils=["AutoCAD", "Dialux", "Excel"],
                 chiffres="Niveaux: SS + 9 | Usage: Bureaux & logements | Plans produits: 20+",
                 resume="Conception des plans d'éclairage, de prises et de distribution courants forts / courants "
                        "faibles d'un immeuble SS-RDJ-RDC-R+7.",
                 role="Participation à la conception des plans CFO-CFA sous la supervision du chargé d'études, "
                      "puis mise en œuvre sur le chantier en tant qu'électricien.",
                 contexte="Immeuble à usage mixte (bureaux et logements) de type SS-RDJ-RDC-R+7. Les plans "
                          "devaient être cohérents avec l'architecture et les autres corps d'état.",
                 perimetre="Éclairage, prises de courant, distribution des tableaux divisionnaires, réseaux "
                           "courants faibles (VDI, interphonie, sécurité incendie).",
                 donnees_entree="Plans architecturaux, programme des locaux, puissances des équipements.",
                 hypotheses="Niveaux d'éclairement selon l'usage des locaux, coefficients de foisonnement "
                            "et d'utilisation, chute de tension admissible.",
                 methode="Calcul d'éclairage sous Dialux, implantation sur AutoCAD, bilan de puissance par niveau "
                         "sous Excel, puis schémas unifilaires des tableaux.",
                 resultats="Jeu de plans CFO-CFA par niveau, bilan de puissance global et schémas des tableaux.",
                 difficultes="Coordination avec la plomberie et la climatisation dans les faux plafonds.",
                 enseignements="L'importance d'un carnet de révisions et d'une nomenclature de calques rigoureuse."),
            dict(titre="Installation PV en autoconsommation pour une villa", categorie=Project.Category.PV,
                 annee=2025, mis_en_avant=True, anonymise=True, outils=["PVsyst", "Excel", "AutoCAD"],
                 chiffres="Puissance: 6 kWc | Production: 8 900 kWh/an | Autoconsommation: 78 %",
                 resume="Dimensionnement complet d'une installation photovoltaïque BT en autoconsommation, "
                        "de l'analyse des factures à la simulation PVsyst.",
                 role="Étude personnelle complète réalisée seul : dimensionnement, simulation et schémas.",
                 contexte="Villa familiale avec une consommation diurne importante (climatisation, pompage).",
                 donnees_entree="Factures d'électricité sur 12 mois, toiture orientée sud, inclinaison 15°.",
                 hypotheses="Données d'irradiation Meteonorm, pertes de câblage DC < 1,5 %, albédo 0,2.",
                 methode="Profil de charge, choix des modules et de l'onduleur, string sizing, simulation PVsyst, "
                         "schéma unifilaire et protections DC/AC.",
                 resultats="6 kWc produisant environ 8 900 kWh/an, taux d'autoconsommation estimé à 78 %.",
                 enseignements="Le profil de charge pèse plus lourd que la puissance crête dans la rentabilité."),
            dict(titre="Étude d'une centrale PV raccordée en moyenne tension", categorie=Project.Category.PV,
                 annee=2025, mis_en_avant=True, anonymise=True, outils=["PVsyst", "AutoCAD", "Excel"],
                 chiffres="Puissance: 250 kWc | Tension: 15 kV | PR: 80,5 %",
                 resume="Pré-étude d'une centrale au sol de 250 kWc avec poste de transformation et "
                        "raccordement au réseau MT.",
                 role="Étude de cas réalisée dans le cadre de ma spécialisation photovoltaïque.",
                 contexte="Terrain dégagé destiné à une centrale en injection totale sur le réseau 15 kV.",
                 perimetre="Champ PV, onduleurs string, TGBT, transformateur BT/MT, poste de livraison.",
                 methode="Calepinage, simulation PVsyst avec ombrages proches, choix du transformateur, schéma "
                         "unifilaire BT/MT et plan de protection.",
                 resultats="Production estimée de 360 MWh/an avec un ratio de performance de 80,5 %.",
                 difficultes="Équilibre entre ratio DC/AC, pertes d'écrêtage et coût des onduleurs."),
            dict(titre="Simulation PVsyst commentée d'un bâtiment tertiaire", categorie=Project.Category.PV,
                 annee=2025, anonymise=True, outils=["PVsyst"],
                 chiffres="Puissance: 36 kWc | PR: 81 % | Productible: 1 420 kWh/kWc",
                 resume="Lecture critique d'un rapport PVsyst : diagramme des pertes, ratio de performance et "
                        "pistes d'optimisation.",
                 role="Simulation et rédaction du commentaire technique.",
                 contexte="Toiture terrasse d'un immeuble de bureaux, consommation essentiellement diurne.",
                 methode="Analyse du diagramme des pertes, variantes d'inclinaison et de ratio DC/AC.",
                 resultats="Gain de 3 % de production en ajustant l'inclinaison et l'espacement des rangées."),
            dict(titre="Automatisme d'un portail et éclairage domotique", categorie=Project.Category.AUTOMATISME,
                 annee=2022, anonymise=True, outils=["LOCOPLC"],
                 resume="Projet de licence : programmation d'un automate pour la gestion d'un portail et de "
                        "l'éclairage extérieur.",
                 role="Programmation de l'automate, câblage de la maquette et rédaction du dossier.",
                 contexte="Projet tutoré de licence professionnelle en électrotechnique, électronique et automatisme.",
                 methode="Analyse fonctionnelle (GRAFCET), programmation LOCOPLC, essais sur maquette.",
                 resultats="Maquette fonctionnelle et dossier technique présenté en soutenance."),
            dict(titre="Réalisation de tableaux divisionnaires et câblage", categorie=Project.Category.CHANTIER,
                 annee=2024, anonymise=True, outils=["AutoCAD"],
                 resume="Pose, câblage et repérage des tableaux divisionnaires d'étage sur le chantier R+7.",
                 role="Électricien en charge du câblage des tableaux et des essais avant mise sous tension.",
                 contexte="Phase travaux du bâtiment R+7 : un tableau divisionnaire par niveau et par lot.",
                 methode="Lecture des schémas unifilaires, câblage, repérage normalisé, contrôle de continuité "
                         "et d'isolement.",
                 resultats="Tableaux livrés repérés et conformes aux schémas, réserves levées."),
        ]
        projects = []
        for i, d in enumerate(data):
            outils = d.pop("outils")
            p = Project.objects.create(ordre=i, **d)
            p.outils.set([T[o] for o in outils])
            projects.append(p)
        return projects

    def simulations(self, projects):
        PVSimulation.objects.create(titre="Villa en autoconsommation", projet=projects[1], ordre=0,
                                    type_systeme="autoconsommation", niveau_tension="BT", puissance_kwc=6,
                                    production_kwh=8900, ratio_performance=79.2, productible=1483,
                                    pertes="Température (−7 %), salissures (−2 %), onduleur (−2,5 %)",
                                    commentaire="Bonne adéquation production / consommation diurne.")
        PVSimulation.objects.create(titre="Bâtiment tertiaire en toiture", projet=projects[3], ordre=1,
                                    type_systeme="autoconsommation", niveau_tension="BT", puissance_kwc=36,
                                    production_kwh=51100, ratio_performance=81, productible=1420,
                                    pertes="Température (−6,5 %), ombrages proches (−1,8 %), câblage (−1,2 %)",
                                    commentaire="Variante optimisée après étude de l'espacement des rangées.")
        PVSimulation.objects.create(titre="Centrale au sol raccordée MT", projet=projects[2], ordre=2,
                                    type_systeme="injection", niveau_tension="MT", puissance_kwc=250,
                                    production_kwh=360000, ratio_performance=80.5, productible=1440,
                                    pertes="Température (−7,2 %), transformateur (−1,4 %), écrêtage (−0,6 %)",
                                    commentaire="Ratio DC/AC de 1,2 retenu après comparaison de trois variantes.")

    def services(self):
        data = [
            ("Étude d'éclairage et de distribution", "bolt", "Des locaux bien éclairés et une distribution sûre.",
             "Calcul d'éclairement selon l'usage des locaux, implantation des luminaires, circuits de prises et "
             "distribution des tableaux.",
             "Note de calcul d'éclairage (Dialux)\nPlans d'implantation\nBilan de puissance\nSchémas unifilaires",
             "1 à 2 semaines"),
            ("Plans CFO-CFA", "drafting", "Des plans clairs, cohérents et exploitables sur chantier.",
             "Réalisation des plans courants forts et courants faibles sur AutoCAD, par niveau, avec légende et "
             "nomenclature.",
             "Plans CFO et CFA par niveau\nSchémas des tableaux\nNomenclature du matériel", "2 à 3 semaines"),
            ("Dimensionnement photovoltaïque", "sun", "Le bon système pour votre besoin et votre budget.",
             "Dimensionnement d'installations en autoconsommation, injection ou site isolé : modules, onduleurs, "
             "batteries, câbles et protections.",
             "Note de dimensionnement\nSchéma unifilaire DC/AC\nListe du matériel\nEstimation économique",
             "1 à 2 semaines"),
            ("Simulation PVsyst", "chart", "Une estimation de production fiable et commentée.",
             "Modélisation PVsyst du site et du système, prise en compte des ombrages et analyse des pertes.",
             "Rapport PVsyst complet\nSynthèse commentée des résultats\nPistes d'optimisation", "3 à 5 jours"),
            ("Assistance technique", "tools", "Un appui ponctuel pour vos études ou votre chantier.",
             "Relecture de plans, vérification de notes de calcul, appui à la préparation de chantier ou "
             "à la réception des travaux.",
             "Compte rendu de vérification\nListe de remarques et corrections", "Selon le besoin"),
        ]
        for i, (titre, icone, accroche, desc, livrables, delai) in enumerate(data):
            Service.objects.create(titre=titre, icone=icone, accroche=accroche, description=desc,
                                   livrables=livrables, delai_indicatif=delai, ordre=i)

    def blog(self):
        elec = Category.objects.create(nom="Électricité du bâtiment", slug="electricite")
        pv = Category.objects.create(nom="Photovoltaïque", slug="photovoltaique")
        t_calc = Tag.objects.create(nom="calcul", slug="calcul")
        t_pvsyst = Tag.objects.create(nom="PVsyst", slug="pvsyst")
        t_norme = Tag.objects.create(nom="NF C 15-100", slug="nfc15100")

        a1 = Article.objects.create(
            titre="Calculer la section d'un câble : la méthode pas à pas", categorie=elec,
            statut=Article.Status.PUBLIE, date_publication=timezone.now(),
            extrait="Courant admissible, mode de pose, chute de tension : les trois vérifications indispensables.",
            contenu=(
                "<p>Choisir la section d'un câble ne se résume pas à lire un tableau. Trois vérifications "
                "successives sont nécessaires.</p>"
                "<h2>1. Déterminer le courant d'emploi</h2>"
                "<p>Pour un circuit monophasé : <code>Ib = P / (V × cos φ)</code>.</p>"
                "<h2>2. Appliquer les facteurs de correction</h2>"
                "<p>Le mode de pose, la température ambiante et le groupement des circuits réduisent le courant "
                "admissible du câble.</p>"
                "<h2>3. Vérifier la chute de tension</h2>"
                "<pre><code>ΔU = b × (ρ × L / S × cos φ + λ × L × sin φ) × Ib</code></pre>"
                "<p>La NF C 15-100 limite la chute de tension à 3 % pour l'éclairage et 5 % pour les autres "
                "usages (installation alimentée par le réseau public BT).</p>"
            ),
        )
        a1.tags.set([t_calc, t_norme])
        a2 = Article.objects.create(
            titre="Lire une simulation PVsyst : les 5 indicateurs à regarder", categorie=pv,
            statut=Article.Status.PUBLIE, date_publication=timezone.now(),
            extrait="Production, productible, PR, diagramme des pertes : comment interpréter un rapport PVsyst.",
            contenu=(
                "<p>Un rapport PVsyst compte souvent une dizaine de pages. Voici les indicateurs essentiels.</p>"
                "<ul><li><strong>Production annuelle</strong> (kWh/an)</li>"
                "<li><strong>Productible spécifique</strong> (kWh/kWc/an), pour comparer les sites</li>"
                "<li><strong>Ratio de performance (PR)</strong>, en général entre 75 et 85 %</li>"
                "<li><strong>Diagramme des pertes</strong> : température, ombrages, câblage, onduleur</li>"
                "<li><strong>Bilan mensuel</strong>, utile en autoconsommation</li></ul>"
                "<blockquote>Un PR anormalement élevé doit faire vérifier les hypothèses de pertes.</blockquote>"
            ),
        )
        a2.tags.set([t_pvsyst])
        a3 = Article.objects.create(
            titre="Bien choisir un onduleur photovoltaïque", categorie=pv,
            statut=Article.Status.PUBLIE, date_publication=timezone.now(),
            extrait="Plage MPPT, tension maximale, ratio DC/AC : les critères pour associer onduleur et modules.",
            contenu=(
                "Le choix de l'onduleur conditionne la configuration des chaînes de modules.\n\n"
                "Vérifiez d'abord que la tension des chaînes reste dans la plage MPPT, à chaud comme à froid, et "
                "qu'elle ne dépasse jamais la tension DC maximale de l'onduleur.\n\n"
                "Ensuite, choisissez un ratio DC/AC adapté au climat : entre 1,1 et 1,3 en général."
            ),
        )
        a3.tags.set([t_calc])
