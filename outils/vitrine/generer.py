"""Produit les pages statiques et le plan XML de doclia.fr. Python 3, bibliothèque standard."""
import argparse
import json
import re
from hashlib import sha256
from html import escape
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
SITE = SOURCE.parents[1]
OUT = SITE
ORIGIN = "https://doclia.fr"
INSCRIPTION = "https://doclia.app/register"
# La formule est encore choisie dans l’application. Les invitations gardent
# leur propre lien. Aucun paramètre de facturation ni code construit ici.
ELEVE = INSCRIPTION + "/eleve"
AESH = INSCRIPTION + "/aesh"
# Repères de lecture de la livraison vidéo. Seul l’horaire visible est arrondi.
FILMS = {
    "index": ("le-scan", "Le scan, de la feuille au classeur de français", "", []),
    "aesh": ("avec-marie", "Découvrir Doclia avec Marie", "?v=20261219", [
        (0, "Démarrer avec Marie"), (6, "Ouvrir un cours"),
        (10.88, "Écrire dans le journal de bord"), (15.52, "Terminer la session"),
    ]),
    "demo": ("decouvrir", "Découvrir Doclia, l’espace de travail de l’élève", "", [
        (59.8, "Scanner une feuille"), (89.6, "Écrire à deux"),
        (107.32, "Reformuler une consigne"), (120.24, "Suivre le travail dans le journal de bord"),
    ]),
}
NAV = {"eleves": "Élèves", "demo": "Démo", "familles": "Familles", "aesh": "AESH",
       "etablissements": "Établissements", "tarifs": "Tarifs"}
TITLES = {
    "index": "Doclia — Tes cours, à ta façon",
    "demain": "Ton cours, il est où ? Dans ta poche.",
    "go": "Tes cours dans ta poche · Six démos pour les élèves",
    "eleves": "Élèves et étudiants · Tous tes cours au même endroit",
    "demo": "Démo interactive · Compléter un cours sans le recopier",
    "familles": "Familles · Accompagner son enfant",
    "fiche-famille": "Fiche famille · Essais, tarifs et autorisation",
    "aesh": "AESH · Travailler avec un élève",
    "etablissements": "Établissements, PIAL et académies",
    "plaquettes": "Plaquettes PDF à télécharger",
    "tarifs": "Tarifs · Solo et Mode AESH",
    "essai": "Essayer Doclia",
    "histoire": "Notre histoire",
    "plan": "Plan du site",
    "support": "Assistance",
    "mentions-legales": "Mentions légales",
    "confidentialite": "Politique de confidentialité",
    "conditions": "Conditions d’utilisation",
    "conditions-de-vente": "Conditions générales de vente",
}
DESCRIPTIONS = {
    "go": ("Photographie tes cours, complète-les et retrouve-les par matière avec Doclia. "
           "Six exemples à essayer sur ton téléphone. Essai gratuit de 7 jours sans carte bancaire."),
    "demain": ("Retrouve le cours du film sur Victor Hugo. Photographie ta feuille, écris tes "
               "réponses et range le cours dans ton classeur de français avec Doclia Solo."),
    "index": "Photographie une feuille, écris directement dessus et retrouve-la dans ton classeur. Avec Doclia, tu peux travailler seul ou avec ton AESH.",
    "eleves": "Prends une feuille en photo, complète le cours et révise à ton rythme. Découvre les outils de Doclia pour les élèves et les étudiants.",
    "demo": "Essaie un exercice dans ton navigateur et regarde la visite de Doclia. Du scan d’une feuille au journal de bord, en 2 min 39 s.",
    "familles": "Découvrez comment aider votre enfant à démarrer avec Doclia, choisir son essai et donner votre accord avant 15 ans.",
    "fiche-famille": "Les informations à transmettre à la famille pour essayer Doclia, comprendre le tarif et autoriser un enfant de moins de 15 ans à s’inscrire.",
    "aesh": "Essayez Doclia gratuitement avec Marie, élève fictive. Découvrez comment ouvrir un cours, travailler avec un élève et préparer la séance suivante.",
    "etablissements": "Établissements, PIAL et académies, découvrez comment assurer la continuité des cours quand un élève change d’AESH et demander un tarif.",
    "tarifs": "Essayez Doclia 7 jours sans carte ou 30 jours avec carte. Comparez les formules Solo et Mode AESH. L’accès des AESH reste gratuit.",
    "essai": "Inscrivez-vous comme élève ou AESH. Pour les élèves, deux essais gratuits au choix, 7 jours sans carte ou 30 jours avec carte.",
    "histoire": "Comment l’accompagnement d’un élève en classe a donné naissance à Doclia. Le fondateur raconte les débuts de l’outil.",
    "plan": "Accédez aux pages de Doclia, à la démonstration, aux tarifs, aux fiches PDF, à l’assistance et aux informations légales.",
    "support": "Contactez l’équipe Doclia et trouvez de l’aide pour votre compte, une assistance à distance ou une question sur votre abonnement.",
    "mentions-legales": "Éditeur, hébergement, coordonnées et informations légales du site doclia.fr.",
    "confidentialite": "Comment Doclia protège vos données, qui peut accéder aux informations, combien de temps elles sont conservées et comment exercer vos droits.",
    "conditions": "Consultez les règles d’utilisation de Doclia, de l’ouverture du compte à la gestion des documents et du journal de bord.",
    "conditions-de-vente": "Retrouvez les conditions de souscription, de paiement, de renouvellement et de résiliation d’un abonnement Doclia.",
}
# Pages transactionnelles et erreurs, exclues de la mesure et du référencement.
STATES = {
    "404": "Page introuvable",
    "confirmer": "Confirmer mon inscription",
    "merci": "Vérifiez votre messagerie",
    "inscription-confirmee": "Inscription confirmée",
    "lien-expire": "Ce lien a expiré",
    "erreur": "L’inscription n’a pas abouti",
    "reponse-enregistree": "Merci pour votre retour",
    "demande-envoyee": "Demande envoyée",
    "demande-erreur": "La demande n’a pas abouti",
}
PATHS = {
    "download": "M12 3v12m-5-5 5 5 5-5M4 15v4q0 2 2 2h12q2 0 2-2v-4",
    "print": "M6 9V3h12v6M6 18H3V9h18v9h-3M6 14h12v7H6zM17 11.5h1",
    "arrow": "M4 12h16m-7-7 7 7-7 7", "external": "M5 19 19 5M6 5h13v13",
    "phone": "M22 17v3a2 2 0 0 1-2.2 2A20 20 0 0 1 2 4.2 2 2 0 0 1 4 2h3a2 2 0 0 1 2 1.7c.1 1 .4 2 .7 2.9a2 2 0 0 1-.5 2.1L8 10a16 16 0 0 0 6 6l1.3-1.2a2 2 0 0 1 2.1-.5c.9.3 1.9.6 2.9.7a2 2 0 0 1 1.7 2z",
    "close": "m5 5 14 14m0-14L5 19", "menu": "M3 5.5h18M3 12h18M3 18.5h18",
    "play": "M9 7.8v8.4L16 12z M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0",
    "cap": "m1.5 9 10.5-5L22.5 9 12 14zm4 2v5q6.5 6 13 0v-5m3.7-1v6",
    "check": "m5 12 4 4L19 6", "circle": "M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0m-15 0 3.5 3.5 6.5-7",
    "shield": "m12 2 8.5 3v6c0 5-4 9-8.5 11C7.5 20 3.5 16 3.5 11V5zM8 11.6l2.8 2.8 5-5.3",
    "lock": "M5 10h14q1 0 1 2v7q0 2-2 2H6q-2 0-2-2v-7q0-2 1-2m2 0V7a5 5 0 0 1 10 0v3m-5 5v2",
    "scan": "M3 8V5q0-2 2-2h3m8 0h3q2 0 2 2v3M3 16v3q0 2 2 2h3m8 0h3q2 0 2-2v-3M2 12h20",
    "edit": "m14 5 4 4m-15 12 5-1 13-13q1-1 0-2l-2-2q-1-1-2 0L4 16ZM4 16l4 4m6 1h7",
    "folder": "M3 19V5q0-1 1-1h5l2 3h9q1 0 1 1v3H6l-3 9h16l3-9h-3",
    "doc": "M5 4q0-2 2-2h7l5 5v13q0 2-2 2H7q-2 0-2-2zM13 2v6h6M9 12h6m-6 4h4",
    "group": "M14 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0M3 21v-2q0-4 7-4t7 4v2m0-17a4 4 0 0 1 0 8m2 3q3 1 3 4v1",
    "zoom": "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0m-2 5 6 6M7 10h6m-3-3v6",
    "restart": "M3 4v6h6M3.3 10a9 9 0 1 1 1 7", "plus": "M12 5v14M5 12h14",
    "mail": "M4 5h16q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V7q0-2 2-2zM2 6l10 8L22 6",
    "bookmark": "M5 21V5q0-2 2-2h10q2 0 2 2v16l-7-5z",
}

def read(name, folder=SOURCE):
    return (folder / name).read_text(encoding="utf-8").strip()

def brochure_values():
    catalogue = json.loads(read("plaquettes/catalogue.json"))
    texts = json.loads(read("plaquettes/textes.json"))
    cards, shortcuts = [], []
    for slug, item in catalogue.items():
        label = escape(item["public"])
        text = texts[slug]
        # Le serveur peut privilégier le nom réel dans Content-Disposition.
        pdf = OUT / "media" / item["fichier"]
        image = pdf.with_name(f"plaquette-{slug}.jpg")
        # Le fichier, son poids affiché et son aperçu changent ensemble.
        version = sha256(pdf.read_bytes() + image.read_bytes()).hexdigest()[:12]
        card = {
            "id": slug, "public": label, "resume": escape(item["resume"]),
            "fichier": escape(item["fichier"]), "ko": str(round(pdf.stat().st_size / 1000)),
            "pdf": f"/media/{pdf.name}?v={version}",
            "vignette": f"/media/{image.name}?v={version}",
            "titre": escape(text["titre"]), "suite": escape(text["suite"]),
            "accroche": escape(text["accroche"]), "intro": escape(text["intro"]),
            "exemple": "\n".join(f"<section><h3>{escape(t)}</h3><p>{escape(p)}</p></section>"
                                 for t, p in text["exemple"]),
        }
        shortcuts.append(f'<a href="#{slug}">{label}</a>')
        cards.append(compose(read("plaquette.part.html"), card))
    return {"raccourcis": "\n    ".join(shortcuts), "plaquettes": "\n".join(cards),
            "description": "Télécharger les fiches Doclia pour les élèves, familles, AESH, "
                           "ergothérapeutes et établissements. Une page A4 par public, en PDF."}

def film_values(page):
    name, title, version, cues = FILMS[page]
    path = f"/media/{name}"

    def chapters(layout):
        links = []
        for cue, label in cues:
            minutes, seconds = divmod(round(cue), 60)
            url = f"{path}-{layout}.mp4{version}#t={cue}"
            links.append(f'<a href="{url}" data-cue="{cue}"><span>{minutes}:{seconds:02}</span> '
                         + label + ' {{i:play}}</a>')
        return "\n      ".join(links)

    return {"filmUrl": path, "nomFilm": title, "versionFilm": version,
            "chapitres": chapters("paysage"), "chapitresPortrait": chapters("portrait"),
            "debutScan": str(cues[0][0]) if cues else "0"}

def compose(doc, values):
    def token(match):
        key = match.group(1)
        if key.startswith("i:"):
            icon = key[2:]
            return (f'<svg class="icon i-{icon}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                    f'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                    f'<path d="{PATHS[icon]}"/></svg>')
        return values[key]
    for _ in range(6):
        if "{{" not in doc:
            break
        doc = re.sub(r"\{\{([\w:-]+)\}\}", token, doc)
    if "{{" in doc:
        raise ValueError(f"Composant manquant dans {values['slug']}")
    return doc

def canonical(page):
    return ORIGIN + "/" + ("" if page == "index" else page)


def head(page, preview=False):
    if page in STATES:
        robots = '<meta name="robots" content="noindex, nofollow, noarchive">'
        if page == "confirmer":
            robots += '\n  <script src="/assets/js/confirmer.js" defer></script>'
        return robots
    social = """<meta property="og:type" content="website">
  <meta property="og:locale" content="fr_FR">
  <meta property="og:site_name" content="Doclia">
  <meta property="og:url" content="{{canonical}}">
  <meta property="og:title" content="{{title}}">
  <meta property="og:description" content="{{description}}">
  <meta property="og:image" content="{{socialImage}}">{{socialAlt}}
  <meta property="og:image:width" content="{{socialWidth}}">
  <meta property="og:image:height" content="{{socialHeight}}">
  <meta name="twitter:card" content="summary_large_image">"""
    if preview:
        return '<meta name="robots" content="noindex, nofollow, noarchive">\n  ' + social
    return """<link rel="canonical" href="{{canonical}}">
  """ + social + """
  <script src="/media/mesure.js{{versionSite}}" defer></script>
  <script src="/_vercel/insights/script.js" defer></script>"""


def state(page):
    if page == "confirmer":
        return read("confirmer.html")
    if page == "inscription-confirmee":
        return read("question.part.html")
    labels = {
        "404": ("Ce lien ne mène à aucune page de Doclia.", "/", "Retour à l’accueil"),
        "lien-expire": ("Vous pouvez créer un compte élève ou AESH depuis la page d’inscription.",
                        INSCRIPTION, "Ouvrir l’inscription {{i:external}}"),
        "erreur": ("Réessayez depuis la page d’inscription. Vous pouvez aussi contacter notre équipe.",
                   INSCRIPTION, "Recommencer {{i:external}}"),
        "merci": ("Ouvrez le lien du courriel reçu pour confirmer votre adresse. Pensez à vérifier le dossier des indésirables.",
                  "/", "Revenir à l’accueil"),
        "reponse-enregistree": ("Votre réponse a bien été enregistrée.", "/", "Revenir à l’accueil"),
        "demande-envoyee": ("Merci pour votre demande. L’équipe Doclia reviendra vers vous.",
                            "/", "Revenir à l’accueil"),
        "demande-erreur": ("Votre demande n’a pas pu être envoyée. Contactez-nous par téléphone ou par courriel.",
                           "/etablissements#contact", "Contacter Doclia"),
    }
    lead, href, cta = labels[page]
    return (f'<section class="wrap state"><h1>{STATES[page]}</h1>'
            f'<p class="lead">{lead}</p><div class="actions"><a class="btn" href="{href}">{cta}</a>'
            '<a class="text-link" href="/support">Assistance</a></div></section>')


def render_page(values):
    # La page des profils conserve la navigation compacte et le lecteur de la campagne.
    doc = compose(values["body"] if values["slug"] == "go" else read("base.html"), values)
    doc = re.sub(r"[ \t]+$", "", doc, flags=re.M)
    return re.sub(r"\n{3,}", "\n\n", doc) + "\n"


FORMATS_DEMAIN = {"16x9": ("paysage", "1920", "1080"), "9x16": ("portrait", "1080", "1920")}
MEDIAS_DEMAIN = tuple(f"films/demain-{fmt}.{ext}" for fmt in FORMATS_DEMAIN
                      for ext in ("mp4", "webp", "fr.vtt", "fr.txt")) + (
    "visuels/avion-16x9.webp", "visuels/avion-16x9-leger.mp4",
)


def film_demain(dossier, public=False):
    """Le lecteur public et la relecture locale partagent les mêmes deux cadrages."""
    if dossier is None:
        return {"voirDemain": "", "transcriptionDemain": "", "lecteurDemain": "",
                "scriptDemain": "", "raccord": "", "exemple": "{{ficheHugo}}"}
    digest = sha256()
    if public:
        fichiers = [dossier / Path(name).name for name in MEDIAS_DEMAIN]
        fichiers += [dossier / "demain.js", dossier / "demain.css"]
    else:
        fichiers = [dossier / name for name in MEDIAS_DEMAIN]
        fichiers += [SOURCE / "preview_solo/demain.js", SOURCE / "preview_solo/raccord.css"]
    for f in fichiers:
        if not f.is_file() or not f.stat().st_size:
            raise ValueError(f"Livraison Demain incomplète, fichier manquant ou vide {f}")
        digest.update(f.read_bytes())
    version = "?v=" + digest.hexdigest()[:12]
    boutons, textes, lecteurs = [], [], []
    for fmt, (orientation, largeur, hauteur) in FORMATS_DEMAIN.items():
        url = ("/cinema/demain-" if public else "/preview_solo/demain-") + fmt
        boutons.append(f'<a class="btn outline {orientation}" href="{url}.mp4{version}" data-demain="{fmt}">'
                       '{{i:play}} <span>Voir le film <small>1 min 30 s</small></span></a>')
        textes.append(f'<a class="text-link {orientation}" href="{url}.fr.txt{version}">'
                      '{{i:doc}} Lire la transcription</a>')
        lecteurs.append(compose(read("preview_solo/film.html"), {
            "filmUrl": url, "versionFilm": version, "format": fmt, "eleveUrl": ELEVE,
            "orientation": orientation, "largeur": largeur, "hauteur": hauteur,
        }))
    lecteur = {
        "versionFilm": version,
        "voirDemain": "\n        ".join(boutons),
        "transcriptionDemain": "\n      ".join(textes),
        "lecteurDemain": "\n".join(lecteurs),
    }
    if public:
        return lecteur
    return {
        **lecteur,
        "scriptDemain": ('\n  <link rel="stylesheet" href="/preview_solo/raccord.css{{versionFilm}}">'
                         '\n  <script src="/preview_solo/demain.js{{versionFilm}}" defer></script>'),
        "raccord": read("preview_solo/raccord.html"),
        "exemple": ('<details class="ecriture" id="scanner"><summary>Comment écrire dans le cours ? {{i:plus}}</summary>'
                    '<p>Après le scan, relis le texte, corrige-le si besoin et écris ta réponse sous la question.</p>'
                    '{{ficheHugo}}</details>'),
    }


def preview_solo(values, medias_demain=None):
    """Pages de relecture isolées, sans mesure et hors du plan public."""
    prefix = "/preview_solo"
    page = values["slug"]
    url = prefix if page == "index" else prefix + "/" + page
    data = {**values, "referencement": head(page, preview=True), "canonical": ORIGIN + url,
            "socialImage": f"{ORIGIN}{prefix}/{page}-partage.jpg"}
    if page == "index":
        data["entree"] = "{{intro-eleve}}\n{{bandeau-aesh}}"
        data["accrocheEleve"] = ("Prends ton cours en photo. Avec Doclia Solo, tu peux écrire dessus, "
                                 "faire reformuler une consigne et retrouver tes cours par matière.")
        data["description"] = ("Photographie ton cours, écris directement dessus et retrouve-le pour réviser. "
                               "Avec Doclia Solo ou en binôme avec ton AESH, du collège aux études supérieures.")
        alt = "Doclia. Tes cours, à ta façon. Une feuille de cours photographiée avec un téléphone."
    elif page == "eleves":
        data["body"] = read("preview_solo/eleves.html")
        data["title"] = "Tes cours. Dans ta poche. — Doclia Solo"
        data["description"] = ("Photographie ton cours, écris tes réponses et fais reformuler une consigne. "
                               "Retrouve tes cours par matière avec Doclia Solo. Essai gratuit de 7 jours sans carte.")
        alt = "Doclia Solo. Tes cours. Dans ta poche. Un téléphone et un classeur dans la poche d’un jean."
    elif page == "demain":
        data["body"] = read("preview_solo/demain.html")
        data["essaiUrl"] = ELEVE
        data["title"] = TITLES["demain"] + " — Doclia"
        data["description"] = DESCRIPTIONS["demain"]
        alt = "Doclia. Ton cours, il est où ? Dans ta poche. L’avion en papier et la fiche de français sur Victor Hugo."
        data["ficheHugo"] = read("preview_solo/fiche-hugo.html")
        data.update(film_demain(medias_demain))
    style = "preview_solo/solo.css"
    digest = sha256((SITE / style).read_bytes()).hexdigest()[:12]
    data["stylePage"] = f'\n  <link rel="stylesheet" href="/{style}?v={digest}">'
    data["stylePage"] += data.get("scriptDemain", "")
    data["socialAlt"] = f'\n  <meta property="og:image:alt" content="{escape(alt)}">'
    # Conserver les ancres et les liens entre les propositions, y compris le menu mobile.
    return re.sub(r'href="/(eleves|demain)?(?=[#"])',
                  lambda m: f'href="{prefix}' + ("/" + m[1] if m[1] else ""), render_page(data))


def render(medias_demain=None):
    files = ("doclia.css", "doclia.js", "mesure.js")
    version = sha256(b"".join((OUT / "media" / f).read_bytes() for f in files)).hexdigest()[:12]
    # La liste des destinations possibles est exactement celle du plan XML.
    pages = " ".join(canonical(page).removeprefix(ORIGIN) for page in TITLES)
    script = "cinema/provenance.js"
    tag = sha256((SITE / script).read_bytes()).hexdigest()[:12]
    provenance = f'\n  <script src="/{script}?v={tag}" data-pages="{pages}" defer></script>'
    shared = {
        "telUrl": "tel:+33685166233", "telephone": "06 85 16 62 33",
        "mailUrl": "mailto:contact@doclia.fr", "courriel": "contact@doclia.fr",
        "versionSite": "?v=" + version, "stylePage": "",
        "socialImage": ORIGIN + "/images/img-8.jpg", "socialAlt": "",
        "socialWidth": "1200", "socialHeight": "630",
        "essaiUrl": INSCRIPTION, "eleveUrl": ELEVE, "aeshUrl": AESH,
    }
    for part in SOURCE.glob("*.part.html"):
        shared[part.name.split(".")[0]] = read(part.name)

    for page, title in {**TITLES, **STATES}.items():
        body = state(page) if page in STATES else read(page + ".html")
        nav = []
        for slug, label in NAV.items():
            current = ' aria-current="page"' if page == slug else ""
            nav.append(f'<a href="/{slug}"{current}>{label}</a>')
        values = {**shared, "body": body, "nav": "\n      ".join(nav), "slug": page,
                  "referencement": head(page), "canonical": canonical(page),
                  "title": escape(title if page == "index" else title + " — Doclia"),
                  "description": escape(DESCRIPTIONS.get(page, title))}
        if page in FILMS:
            values.update(film_values(page))
        if page == "plaquettes":
            values.update(brochure_values())
        if page == "index":
            values["presentation"] = compose(shared["presentation"], {**values, **film_values("demo")})
            values["entree"] = "{{bandeau-aesh}}\n{{intro-eleve}}"
            values["entreePublic"] = ('<a class="audience rappel" href="/demain">{{avion}} '
                                      'Ton cours, il est où ? {{i:arrow}}</a>')
            values["accrocheEleve"] = "Prends ton cours en photo. Doclia le transforme en texte que tu peux modifier, classer par matière et retrouver pour réviser."
        if page in ("demain", "go"):
            values["socialImage"] = ORIGIN + "/cinema/affiche-partage.jpg"
            values["socialWidth"], values["socialHeight"] = "1280", "720"
            values["socialAlt"] = ('\n  <meta property="og:image:alt" content="Demain, dès l’aube… '
                                   'L’avion en papier de Doclia survole les nuages au lever du soleil.">')
        if page == "demain":
            values.update(film_demain(SITE / "cinema", public=True))
            values["essaiUrl"] = ELEVE
            values["stylePage"] = ('\n  <link rel="stylesheet" href="/cinema/demain.css{{versionFilm}}">'
                                   '\n  <script src="/cinema/demain.js{{versionFilm}}" defer></script>')
        if page == "go":
            scripts = (SITE / "cinema" / name for name in ("go.css", "go.js"))
            values["versionGo"] = "?v=" + sha256(b"".join(p.read_bytes() for p in scripts)).hexdigest()[:12]
        if page in TITLES:
            values["stylePage"] += provenance
        yield page + ".html", render_page(values)
        if page in ("index", "eleves"):
            yield "preview_solo/" + page + ".html", preview_solo(values)
        if page == "index":
            yield "preview_solo/demain.html", preview_solo({**values, "slug": "demain"}, medias_demain)

    urls = "".join(f"  <url><loc>{canonical(page)}</loc></url>\n" for page in TITLES)
    yield "sitemap.xml", ('<?xml version="1.0" encoding="UTF-8"?>\n'
                          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                          + urls + '</urlset>\n')


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Signaler les pages non régénérées")
    args = parser.parse_args()
    reserves = {Path(name).name for name in MEDIAS_DEMAIN}
    if any(f.name in reserves or f.suffix.lower() in (".mp4", ".vtt", ".txt")
           for f in (OUT / "preview_solo").rglob("*")):
        raise SystemExit("Aucun média du film ne doit être publié sous preview_solo/.")
    pages = dict(render())
    extra = {path.relative_to(OUT).as_posix() for folder in (OUT, OUT / "preview_solo")
             for path in folder.glob("*.html")} - set(pages)
    if extra:
        raise SystemExit(f"Pages hors générateur : {sorted(extra)}")
    for name, content in pages.items():
        dest = OUT / name
        if args.check:
            if not dest.is_file() or dest.read_text(encoding="utf-8") != content:
                raise SystemExit(f"À régénérer : {dest}")
        else:
            dest.write_text(content, encoding="utf-8")
    print(f"{len(TITLES)} pages publiques · {len(STATES)} retours et erreurs · 3 préversions Solo · sitemap.xml")
