"""Produit les pages statiques de /preview_new. Python 3, bibliothèque standard."""
import argparse
import re
from pathlib import Path

SOURCE = Path(__file__).resolve().parent
SITE = SOURCE.parents[1]
OUT = SITE / "preview_new"
PREFIX = "/preview_new"
INSCRIPTION = "https://doclia.app/register"
# La formule est encore choisie dans l’application. Les invitations gardent
# leur propre lien. Aucun paramètre de facturation ni code construit ici.
ELEVE = INSCRIPTION + "/eleve"
AESH = INSCRIPTION + "/aesh"
NAV = {"eleves": "Élèves", "demo": "Démo", "familles": "Familles", "aesh": "AESH",
       "etablissements": "Établissements", "tarifs": "Tarifs"}
TITLES = {
    "index": "Doclia — Tes cours, à ta façon",
    "eleves": "Élèves et étudiants · Tous tes cours au même endroit",
    "demo": "Démo interactive · Compléter un cours sans le recopier",
    "familles": "Familles · Accompagner son enfant",
    "fiche-famille": "Fiche famille · Essais, tarifs et autorisation",
    "aesh": "AESH · Travailler avec un élève",
    "etablissements": "Établissements, PIAL et académies",
    "tarifs": "Tarifs · Solo et Mode AESH",
    "essai": "Essayer Doclia",
    "histoire": "Notre histoire",
    "plan": "Plan de la préversion",
}
ORIGINALS = ["support", "mentions-legales", "confidentialite", "conditions", "conditions-de-vente"]
# Le texte des pages contractuelles reste celui du site de référence.
STATES = ["404", "confirmer", "merci", "inscription-confirmee", "lien-expire", "erreur",
          "reponse-enregistree", "demande-envoyee", "demande-erreur"]
PATHS = {
    "print": "M6 9V3h12v6M6 18H3V9h18v9h-3M6 14h12v7H6zM17 11.5h1",
    "arrow": "M4 12h16m-7-7 7 7-7 7", "external": "M5 19 19 5M6 5h13v13",
    "down": "m6 9 6 6 6-6",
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

def extract(page, rx):
    """Réutilise une section existante, sans commentaires de rédaction."""
    match = re.search(rx, read(page + ".html", SITE), re.S)
    if not match:
        raise ValueError(f"Section absente dans {page}.html")
    return re.sub(r"<!--.*?-->", "", match.group(1), flags=re.S).strip()

def scoped(text):
    return re.sub(r'href="/(?!images/|assets/|videos/|docs/|preview_new)', 'href="/preview_new/', text)

def original(page):
    content = scoped(extract(page, r"<main\b[^>]*>(.*?)</main>"))
    # Phrase validée après l’ouverture des inscriptions, limitée à l’aperçu.
    if page == "conditions":
        ancien = "Un compte élève s’ouvre avec un code d’accès ou un lien d’invitation ; un compte AESH s’ouvre librement."
        if ancien in content:
            content = content.replace(ancien, "Un compte élève ou AESH s’ouvre librement.")
    # Accès direct aux rubriques, sans toucher à leur rédaction.
    if page == "support":
        content = content.replace("<h2>1.", '<h2 id="contact">1.').replace("<h2>3.", '<h2 id="abonnement">3.')
        content = content.replace("<h1>Assistance</h1>", """<h1>Assistance</h1>
        <nav class="quick" aria-label="Rubriques de l’assistance">
          <a href="#contact">Nous contacter</a><a href="#assistance-a-distance">Aide à distance</a>
          <a href="#abonnement">Abonnement et paiement</a>
        </nav>""")
    return content

def render():
    social = "".join(re.findall(r'<a class="reseau".*?</a>', read("index.html", SITE)))
    if not social:
        raise ValueError("Liens sociaux manquants")
    shared = {
        "social": social,
        "story": extract("index", r'<figure class="story">.*?<blockquote>(.*?)</blockquote>'),
        # Garder le téléphone et le courriel. La présentation de l’aperçu s’imprime localement.
        "contact": re.sub(r'<li><a href="/docs/.*?</li>', '', extract("etablissements", r'(<ul class="contact__voies">.*?</ul>)'), flags=re.S),
    }
    for part in SOURCE.glob("*.part.html"):
        shared[part.name.split(".")[0]] = read(part.name)

    for page in [*TITLES, *ORIGINALS, *STATES]:
        if page in ORIGINALS:
            body = original(page)
        elif page in STATES:
            body = state(page)
        else:
            body = read(page + ".html")
        title = TITLES.get(page) or extract(page, r"<h1[^>]*>(.*?)</h1>")
        nav = []
        for slug, label in NAV.items():
            current = ' aria-current="page"' if page == slug else ""
            nav.append(f'<a href="{PREFIX}/{slug}"{current}>{label}</a>')
        essai = INSCRIPTION
        if page == "aesh":
            essai = AESH
        elif page in ("index", "eleves", "demo", "familles", "fiche-famille", "tarifs"):
            essai = ELEVE
        values = {**shared, "body": body, "nav": "\n      ".join(nav), "slug": page,
                  "essaiUrl": essai, "eleveUrl": ELEVE, "aeshUrl": AESH,
                  "title": title if page == "index" else title + " — Doclia",
                  "description": "Un espace pour photographier, compléter et retrouver ses cours, seul ou avec un AESH.",
                  "zoom": '<script src="/assets/js/zoom.js" defer></script>'}
        def token(match):
            key = match.group(1)
            if key.startswith("i:"):
                icon = key[2:]
                return (f'<svg class="icon i-{icon}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
                        f'stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
                        f'<path d="{PATHS[icon]}"/></svg>')
            return values[key]
        doc = read("base.html")
        for _ in range(6):
            if "{{" not in doc:
                break
            doc = re.sub(r"\{\{([\w:-]+)\}\}", token, doc)
        if "{{" in doc:
            raise ValueError(f"Composant manquant dans {page}")
        if 'class="zoom' not in doc:
            doc = doc.replace('  ' + values["zoom"] + "\n", "")
        doc = re.sub(r"[ \t]+$", "", doc, flags=re.M)
        yield page, re.sub(r"\n{3,}", "\n\n", doc) + "\n"

def state(page):
    """Les anciens retours de formulaire restent consultables sans soumettre de données."""
    if page == "inscription-confirmee":
        return read("question.part.html")
    labels = {
        "404": ("Page introuvable", "Ce lien ne mène à aucune page de Doclia.", "", "Retour à l’accueil"),
        "demande-envoyee": ("Voici la confirmation de rappel.", "Cette demande est un exemple. Aucune coordonnée n’a été transmise et aucun rappel n’est prévu.", "/etablissements", "Retour aux établissements"),
        "demande-erreur": ("La demande n’a pas abouti.", "Vérifiez les champs ou choisissez de nous écrire directement.", "/etablissements#contact", "Revenir au formulaire"),
        "lien-expire": ("Ce lien a expiré.", "Vous pouvez créer un compte élève ou AESH depuis la page d’inscription.", INSCRIPTION, "Ouvrir l’inscription {{i:external}}"),
        "erreur": ("L’inscription n’a pas abouti.", "Réessayez depuis la page d’inscription. Vous pouvez aussi contacter notre équipe.", INSCRIPTION, "Recommencer {{i:external}}"),
        "merci": ("Vérifiez votre messagerie.", "Pour confirmer une adresse, ouvrez le lien du courriel reçu. Pensez à vérifier le dossier des indésirables.", "/confirmer", "Voir l’étape de confirmation"),
        "confirmer": ("Confirmer mon inscription", "Aucun lien de confirmation réel n’est traité dans cette démonstration.", "/inscription-confirmee", "Voir la confirmation"),
        "reponse-enregistree": ("Merci pour votre retour !", "Dans cette préversion, aucune réponse n’est envoyée ou enregistrée.", "", "Revenir à l’accueil"),
    }
    title, lead, url, cta = labels[page]
    href = url if url == INSCRIPTION else PREFIX + url
    return (f'<section class="wrap state"><span class="overline">Doclia · Aperçu</span><h1>{title}</h1>'
            f'<p class="lead">{lead}</p><div class="actions"><a class="btn" href="{href}">{cta}</a>'
            f'<a class="text-link" href="{PREFIX}/support">Assistance</a></div></section>')

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Signaler les pages non régénérées")
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    pages = dict(render())
    for name, content in pages.items():
        dest = OUT / (name + ".html")
        if args.check:
            if not dest.is_file() or dest.read_text(encoding="utf-8") != content:
                raise SystemExit(f"À régénérer : {dest}")
        else:
            dest.write_text(content, encoding="utf-8")
    print(f"{len(pages)} pages · {PREFIX}")
