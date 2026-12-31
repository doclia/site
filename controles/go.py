"""Clics de /go, en local sous l’origine attendue ou en production. Aucune inscription ni mesure envoyée."""
import json
import os
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from playwright.sync_api import expect, sync_playwright

SITE = "https://doclia.fr"
FORM = "https://doclia.app/register/eleve"
BASE = os.getenv("DOCLIA_BASE", "http://127.0.0.1:8787").rstrip("/")
CAS = [
    ("instagram", "profil", ""),
    ("tiktok", "profil", ""),
    ("instagram", "le_scan", "scanner"),
    ("instagram", "avec_mes_mots", "reformuler"),
    ("instagram", "le_son_du_papier", "ecouter"),
    ("instagram", "une_chose_a_la_fois", "agenda"),
]


def ouvrir(navigateur, mobile):
    """Le serveur de test fournit les octets et les en-têtes sous le nom de production."""
    taille = {"width": 390, "height": 844} if mobile else {"width": 1366, "height": 768}
    contexte = navigateur.new_context(locale="fr-FR", viewport=taille, has_touch=mobile,
                                      is_mobile=mobile and navigateur.browser_type.name != "firefox",
                                      service_workers="block")
    erreurs, clics, mesures = [], [], []

    def reseau(route):
        req = route.request
        adresse = urlsplit(req.url)
        if req.url.startswith(SITE + "/_vercel/insights/") and req.method == "POST":
            mesures.append(req.post_data_json)
            return route.fulfill(status=204)
        if req.method == "GET" and req.is_navigation_request() and req.url.split("?")[0] == FORM:
            clics.append(req.url)
            return route.fulfill(status=200, content_type="text/html", body="<title>Fin du test</title>")
        if req.method != "GET" or not req.url.startswith(SITE + "/"):
            erreurs.append((req.method, adresse.hostname, adresse.path))
            return route.abort()
        if BASE == SITE:
            return route.continue_()
        # Ne jamais envoyer une requête locale à doclia.fr ni modifier le script de provenance.
        url = BASE + req.url[len(SITE):]
        entetes = {"Range": req.headers["range"]} if "range" in req.headers else {}
        with urlopen(Request(url, headers=entetes), timeout=15) as rep:
            return route.fulfill(status=rep.status, headers=dict(rep.headers), body=rep.read())

    contexte.route("**/*", reseau)
    page = contexte.new_page()
    page.set_default_timeout(20000)
    page.on("pageerror", lambda e: erreurs.append(str(e)))
    page.on("response", lambda r: erreurs.append((r.status, r.url)) if r.status >= 400 else None)
    return page, clics, erreurs, mesures


def verifier(page, source, code, exemple, mobile, clics, erreurs, mesures, ancre):
    paire = f"?utm_source={source}&utm_campaign={code}"
    fragment = "#" + exemple if exemple else ""
    attendu = FORM + paire
    entree = SITE + "/go" + paire + (fragment if ancre else "")
    clics.clear()
    mesures.clear()
    rep = page.goto(entree)
    assert rep.status == 200 and "noindex" not in rep.headers.get("x-robots-tag", "")
    expect(page.locator("meta[name=robots][content*=noindex]")).to_have_count(0)
    expect(page.locator("link[rel=canonical]")).to_have_attribute("href", SITE + "/go")
    expect(page.locator('script[src^="/cinema/provenance.js"]')).to_have_count(1)
    expect(page.locator("a[data-try]")).to_have_count(4)
    for lien in page.locator("a[data-try]").all():
        expect(lien).to_have_attribute("href", attendu)
    if exemple:
        expect(page.locator("#exemple[open]")).to_have_attribute("data-exemple", exemple)
        assert page.url.endswith(fragment)
        if exemple == "reformuler":
            expect(page.locator("#experience input, #experience textarea")).to_have_count(0)
            page.locator("[data-act=comparer]").click()
            expect(page.locator(".compare")).to_be_visible()
        if exemple == "ecouter":
            assert page.locator("audio").evaluate("a => a.paused && !a.autoplay")
        bouton = page.locator("#exemple a[data-try]")
    else:
        expect(page.locator("dialog[open]")).to_have_count(0)
        bouton = page.locator(".pitch a[data-try]")
    expect(bouton).to_be_in_viewport()
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not page.context.cookies()
    if mobile:
        bouton.tap()
    else:
        bouton.press("Enter")
    page.wait_for_url(attendu)
    assert clics == [attendu], clics
    assert not erreurs, erreurs
    assert not any("#" in m.get("o", "") for m in mesures)
    print("Tactile" if mobile else "Clavier", entree, "→", clics[0])


def controle_formulaire(source, campagne):
    """Sur demande, lire uniquement la réponse HTML du formulaire public, sans script ni envoi."""
    url = FORM + f"?utm_source={source}&utm_campaign={campagne}"
    with urlopen(url, timeout=30) as rep:
        assert rep.status == 200 and rep.url == url
        html = rep.read().decode().replace(r'\"', '"')
    cle = '"provenance":'
    assert cle in html, url
    parametres, _ = json.JSONDecoder().raw_decode(html.split(cle, 1)[1])
    assert parametres == {"utm_source": source, "utm_campaign": campagne}, url
    print("Formulaire élève 200 · paramètres reçus", url)


if __name__ == "__main__":
    if BASE != SITE and urlsplit(BASE).hostname not in ("127.0.0.1", "localhost"):
        raise SystemExit("Utiliser le serveur local de contrôle ou https://doclia.fr.")
    with sync_playwright() as pw:
        moteur = os.getenv("DOCLIA_NAVIGATEUR", "chromium")
        navigateur = getattr(pw, moteur).launch(executable_path=os.getenv(moteur.upper()))
        for mobile in (True, False):
            onglet, sorties, problemes, envois = ouvrir(navigateur, mobile)
            for reseau, campagne, demo in CAS:
                verifier(onglet, reseau, campagne, demo, mobile, sorties, problemes, envois, True)
                if demo and mobile:
                    verifier(onglet, reseau, campagne, demo, mobile, sorties, problemes, envois, False)
            onglet.context.close()
        navigateur.close()
    if os.getenv("DOCLIA_LIRE_FORMULAIRE") == "1":
        for reseau, campagne, _ in CAS:
            controle_formulaire(reseau, campagne)
