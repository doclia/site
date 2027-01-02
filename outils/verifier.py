#!/usr/bin/env python3
"""Contrôle avant commit (brief DEV-Site §2.3, §2.6, §2.7).

- En-tête et pied de page communs, sauf navigation compacte de la page /go.
- Aucun <style>, aucun <script> en ligne, aucun attribut style= ni on…= (CSP sans 'unsafe-inline').
- lang="fr", <title> non vide, un seul <h1>, <main id="contenu">.
- Aucune ressource externe chargée (src=/href= de feuille, script, image, police hors du site).

Usage : python3 outils/verifier.py   (code de sortie 1 en cas d'écart)
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGES = sorted(p.relative_to(ROOT).as_posix() for folder in (ROOT, ROOT / "preview_solo")
               for p in folder.glob("*.html"))
BLOCS = {
    "en-tête": re.compile(r'<a class="skip".*?</header>', re.S),
    "pied de page": re.compile(r'<footer\b.*?</footer>', re.S),
}
LIENS_GO = {
    "en-tête": ["#exemples", "/", "/cinema/demain-9x16.mp4", "/", "/eleves", "/demo",
                "/familles", "/aesh", "/etablissements", "/tarifs", "/plaquettes", "/histoire",
                "/support", "/plan", "https://doclia.app/login"],
    "pied de page": ["/", "https://doclia.app/login", "/familles#commencer",
                     "/mentions-legales", "/confidentialite", "/cinema/go/credits.txt"],
}
erreurs = []
reference = {}
for nom in PAGES:
    p = ROOT / nom
    if not p.exists():
        erreurs.append(f"{nom} : page absente"); continue
    html = p.read_text(encoding="utf-8")
    for bloc, rx in BLOCS.items():
        m = rx.search(html)
        if not m:
            erreurs.append(f"{nom} : {bloc} introuvable"); continue
        fragment = m.group(0).replace(' aria-current="page"', '')
        if nom == "go.html":
            if re.findall(r'\bhref="([^"]*)"', fragment) != LIENS_GO[bloc]:
                erreurs.append(f"{nom} : liens de campagne incorrects dans {bloc}")
            continue
        if nom.startswith("preview_solo/"):
            fragment = fragment.replace('href="/preview_solo/eleves"', 'href="/eleves"')
            fragment = fragment.replace('href="/preview_solo"', 'href="/"').replace('href="/preview_solo#', 'href="/#')
        if nom in ("demain.html", "preview_solo/demain.html"):
            lien = 'href="https://doclia.app/register/eleve"'
            if fragment.count(lien) != 1:
                erreurs.append(f"{nom} : lien élève manquant dans le bloc {bloc}")
            fragment = fragment.replace(lien, 'href="https://doclia.app/register"')
        reference.setdefault(bloc, (nom, fragment))
        if fragment != reference[bloc][1]:
            erreurs.append(f"{nom} : {bloc} différent de {reference[bloc][0]}")
    # Typographie française (CMO 18/10 19:37) : espace fine insécable U+202F avant : ; ? ! et dans « », jamais une espace ordinaire ;
    # apostrophe typographique (CEO 18/10 16:59). Texte visible et attributs alt/content/aria-label/title seulement.
    visible = re.sub(r"<!--.*?-->|<script\b.*?</script>|<style\b.*?</style>", "", html, flags=re.S)
    textes = re.sub(r"<[^>]+>", "\n", visible)
    textes += "\n" + "\n".join(re.findall(r'\s(?:alt|content|aria-label|title)="([^"]*)"', visible))
    for motif, quoi in ((r"[ \u00a0][:;?!»]", "espace ordinaire avant : ; ? ! ou »"), (r"«[ \u00a0]", "espace ordinaire après «"), (r"[A-Za-zÀ-ÿ]'[A-Za-zÀ-ÿ]", "apostrophe droite")):
        for m in re.finditer(motif, textes):
            erreurs.append(f"{nom} : {quoi} — « {textes[max(0,m.start()-25):m.end()+5].strip()} »")
    if re.search(r"<style\b", html, re.I): erreurs.append(f"{nom} : balise <style>")
    for s in re.findall(r"<script\b[^>]*>", html, re.I):
        if "src=" not in s: erreurs.append(f"{nom} : script en ligne")
    if re.search(r"\sstyle\s*=", html, re.I): erreurs.append(f"{nom} : attribut style=")
    if re.search(r"\son[a-z]+\s*=", html, re.I): erreurs.append(f"{nom} : attribut on…=")
    if '<html lang="fr">' not in html: erreurs.append(f"{nom} : lang=\"fr\" absent")
    # Entité HTML coupée par une espace (ex. « &nbsp ; » affiché « ; » à l'écran, 26/10)
    for m in re.finditer(r"&#?[A-Za-z0-9]+[\s\u00a0\u202f]+;", html):
        erreurs.append(f"{nom} : entité HTML coupée « {m.group(0)} »")
    t = re.search(r"<title>(.*?)</title>", html, re.S)
    if not t or not t.group(1).strip(): erreurs.append(f"{nom} : <title> vide")
    if len(re.findall(r"<h1\b", html)) != 1: erreurs.append(f"{nom} : il faut exactement un <h1>")
    if '<main id="contenu"' not in html: erreurs.append(f"{nom} : <main id=\"contenu\"> absent")
    for tag in re.findall(r"<(?:script|img|link|source|iframe|video|audio)\b[^>]*>", html, re.I):
        for url in re.findall(r'(?:src|href)="([^"]+)"', tag):
            if tag.startswith('<link rel="canonical"') and url.startswith("https://doclia.fr/"):
                continue
            if re.match(r"(https?:)?//", url): erreurs.append(f"{nom} : ressource externe {url}")
for css in [*ROOT.glob("assets/css/*.css"), *ROOT.glob("media/*.css"), *ROOT.glob("cinema/*.css"), *ROOT.glob("preview_solo/*.css")]:
    for url in re.findall(r"url\(([^)]+)\)", css.read_text(encoding="utf-8")):
        if re.match(r"['\"]?(https?:)?//", url): erreurs.append(f"{css.name} : ressource externe {url}")
    if "@import" in css.read_text(encoding="utf-8"): erreurs.append(f"{css.name} : @import")
if erreurs:
    print("ÉCARTS :"); [print(" -", e) for e in erreurs]; sys.exit(1)
print(f"OK — {len(PAGES)} pages, navigation commune et navigation de /go, aucune ressource externe ni code en ligne.")
