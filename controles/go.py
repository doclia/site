"""Clics de /go, en local sous l’origine attendue ou en production. Aucune inscription ni mesure envoyée."""
import json
import os
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from playwright.sync_api import expect, sync_playwright

SITE = "https://doclia.fr"
CHOIX = "https://doclia.app/register"
FORM = CHOIX + "/eleve"
INSCRIPTIONS = {CHOIX, FORM, CHOIX + "/aesh", CHOIX + "/parent"}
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
        # WebKit dessine les commandes vidéo avec des images locales en mémoire.
        if req.method == "GET" and req.resource_type == "image" and req.url.startswith("blob:" + SITE + "/"):
            return route.continue_()
        if req.url.startswith(SITE + "/_vercel/insights/") and req.method == "POST":
            mesures.append(req.post_data_json)
            return route.fulfill(status=204)
        if req.method == "GET" and req.is_navigation_request() and req.url.split("?")[0] in INSCRIPTIONS:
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


def navigation(page, mobile, clics, erreurs):
    """Aller jusqu’au clic sortant après un ou plusieurs changements de rubrique."""
    menu = page.locator("header .mobile-nav")
    bouton = menu.locator("summary")
    nav = menu.locator("nav")

    def activer(element):
        if mobile:
            element.tap()
        else:
            element.press("Enter")

    def suivre(selecteur, url):
        lien = page.locator(selecteur)
        expect(lien).to_have_attribute("href", url)
        activer(lien)
        page.wait_for_url(url)
        if url.startswith(CHOIX):
            assert clics == [url], clics
            clics.clear()
        assert not erreurs, erreurs

    clics.clear()
    profil = "?utm_source=instagram&utm_campaign=profil"
    page.goto(SITE + "/go" + profil + "&igsh=exclu")
    expect(nav).to_be_hidden()
    expect(bouton.locator(".i-menu")).to_be_visible()
    expect(bouton.locator(".i-close")).to_be_hidden()
    activer(bouton)
    expect(nav).to_be_visible()
    expect(bouton.locator(".i-menu")).to_be_hidden()
    expect(bouton.locator(".i-close")).to_be_visible()
    expect(nav.locator(".login-m")).to_have_attribute("href", "https://doclia.app/login")
    for lien in nav.locator("a:not(.login-m)").all():
        chemin = urlsplit(lien.get_attribute("href")).path
        expect(lien).to_have_attribute("href", SITE + chemin + profil)
        assert lien.bounding_box()["height"] >= 44
    if not mobile:
        page.keyboard.press("Tab")
        expect(nav.locator("a").first).to_be_focused()
    page.keyboard.press("Escape")
    expect(nav).to_be_hidden()
    expect(bouton).to_be_focused()
    activer(bouton)
    page.locator("header").click(position={"x": 4, "y": 4})
    expect(nav).to_be_hidden()
    activer(bouton)
    suivre('header nav a[href*="/tarifs"]', SITE + "/tarifs" + profil)
    suivre(".plan.featured .btn", FORM + profil)

    story = "?utm_source=instagram&utm_campaign=avec_mes_mots"
    page.goto(SITE + "/go" + story + "#reformuler")
    activer(page.locator("#exemple [data-dismiss]"))
    expect(page).to_have_url(SITE + "/go" + story)
    activer(bouton)
    suivre('header nav a[href*="/demo"]', SITE + "/demo" + story)
    expect(page.locator(".doclia-inscription")).to_have_attribute("href", CHOIX + story)
    suivre("#video .btn", CHOIX + story)

    tiktok = "?utm_source=tiktok&utm_campaign=profil"
    page.goto(SITE + "/go" + tiktok)
    suivre("header .brand", SITE + "/" + tiktok)
    suivre('main a[href$="#scanner"][href*="/eleves"]', SITE + "/eleves" + tiktok + "#scanner")
    suivre("#scanner .text-link", SITE + "/demo" + tiktok)
    suivre(".workshop .btn", FORM + tiktok)

    page.goto(SITE + "/go" + profil)
    suivre('footer a[href$="#commencer"]', SITE + "/familles" + profil + "#commencer")
    suivre('#courriel a[href*="/register/parent"]', CHOIX + "/parent" + profil)
    page.goto(SITE + "/go" + profil)
    activer(bouton)
    suivre('header nav a[href*="/aesh"]', SITE + "/aesh" + profil)
    suivre('main a[href*="/register/aesh"]', CHOIX + "/aesh" + profil)

    page.goto(SITE + "/go?utm_source=instagram")
    expect(page.locator("header .brand")).to_have_attribute("href", "/")
    expect(page.locator("header nav a[href='/demo']")).to_have_count(1)
    expect(page.locator(".more")).to_have_attribute("href", "/tarifs")
    activer(page.locator(".more"))
    page.wait_for_url(SITE + "/tarifs")
    suivre(".plan.featured .btn", FORM)
    assert not page.context.cookies()
    print("Tactile" if mobile else "Clavier", "· logo, menu, tarifs, démo, familles, AESH et accès direct OK")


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
            navigation(onglet, mobile, sorties, problemes)
            onglet.context.close()
        navigateur.close()
    if os.getenv("DOCLIA_LIRE_FORMULAIRE") == "1":
        for reseau, campagne, _ in CAS:
            controle_formulaire(reseau, campagne)
