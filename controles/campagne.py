"""Vérifier la campagne publique au clavier et au toucher, sans émettre de mesure ni d’inscription."""
import os
import re
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

BASE = os.getenv("DOCLIA_BASE", "http://127.0.0.1:8787").rstrip("/")
PUBLIC = "https://doclia.fr"
FORM = "https://doclia.app/register/eleve"
CAPTURES = os.getenv("DOCLIA_CAPTURES")


def verifier(browser, largeur, hauteur, source, script=True, reduire=False):
    portrait = largeur < hauteur
    fmt, autre = ("9x16", "16x9") if portrait else ("16x9", "9x16")
    dimensions = [1080, 1920] if portrait else [1920, 1080]
    tags = "?utm_source=" + source + "&utm_campaign=demain"
    transmis = tags if script and BASE == PUBLIC else ""
    contexte = browser.new_context(viewport={"width": largeur, "height": hauteur}, locale="fr-FR",
                                   has_touch=portrait, is_mobile=portrait, java_script_enabled=script,
                                   reduced_motion="reduce" if reduire else "no-preference",
                                   service_workers="block")
    requetes, erreurs, clics, mesures = [], [], [], []
    evenements = []

    def reseau(route):
        req = route.request
        chemin = urlsplit(req.url).path
        if req.url.startswith(BASE + "/_vercel/insights/") and req.method == "POST":
            mesures.append(req.post_data_json)
            return route.fulfill(status=204)
        if req.url.startswith(FORM) and req.method == "GET":
            clics.append(req.url)
            return route.fulfill(status=200, content_type="text/html", body="<title>Fin du test</title>")
        if not req.url.startswith(BASE + "/") or req.method != "GET":
            erreurs.append((req.method, req.url))
            return route.abort()
        requetes.append(chemin)
        route.continue_()

    contexte.route("**/*", reseau)
    page = contexte.new_page()
    page.set_default_timeout(30000)
    page.on("pageerror", lambda e: erreurs.append(str(e)))
    page.on("response", lambda r: erreurs.append((r.status, r.url)) if r.status >= 400 else None)

    def activer(element):
        element.tap() if portrait else element.press("Enter")

    def premier_ecran(element):
        expect(element).to_be_visible()
        rect = element.bounding_box()
        assert 0 <= rect["y"] and rect["y"] + rect["height"] <= hauteur, rect
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")

    def photo(nom):
        if CAPTURES and script:
            page.screenshot(path=str(Path(CAPTURES) / f"{nom}-{largeur}.png"))

    def medias():
        return {url for url in requetes if url.startswith("/cinema/") and url.endswith((".mp4", ".vtt"))}

    res = page.goto(BASE + "/" + tags + "&fbclid=exclu")
    assert res.status == 200 and "noindex" not in res.headers.get("x-robots-tag", "")
    page.evaluate("document.fonts.ready")
    rappel = page.locator("a.rappel")
    if not script:
        # Le rappel bouge à l’arrivée. Sans JS, la relance différée du geste peut rester bloquée.
        page.evaluate("Promise.all(document.querySelector('.hero-copy').getAnimations().map(a => a.finished))")
    premier_ecran(rappel)
    assert rappel.evaluate("a => a.href") == BASE + "/demain" + transmis
    assert "Essayez avec Marie" in page.locator("body").inner_text()
    expect(page.locator(".hero-copy")).to_contain_text("Voir la présentation")
    photo("accueil")
    with page.expect_navigation(wait_until="load") as navigation:
        rappel.tap() if portrait else rappel.click()
    res = navigation.value
    assert res.status == 200 and "noindex" not in res.headers.get("x-robots-tag", "")
    assert page.url == BASE + "/demain" + transmis, page.url
    expect(page.locator('link[rel=canonical]')).to_have_attribute("href", PUBLIC + "/demain")
    expect(page.locator('meta[name=robots][content*=noindex]')).to_have_count(0)
    page.evaluate("document.fonts.ready")
    essai = page.locator(".debut-actions .btn").first
    premier_ecran(essai)
    for lien in page.locator('a[href^="https://doclia.app/register"]').all():
        expect(lien).to_have_attribute("href", FORM + transmis)
    expect(page.locator('#choix-solo')).to_contain_text("7 jours")
    bouton = page.locator("[data-demain]:visible")
    expect(bouton).to_have_attribute("href", re.compile(rf"demain-{fmt}\.mp4"))
    transcription = page.locator(".txt-film a:visible")
    expect(transcription).to_have_attribute("href", re.compile(rf"demain-{fmt}\.fr\.txt"))
    assert not medias(), medias()
    photo("demain")
    if script:
        activer(bouton)
        video = page.locator(".film-demain video")
        page.wait_for_function("() => document.querySelector('.film-demain video')?.currentTime > .1")
        video.evaluate("v => { v.pause(); v.textTracks[0].mode = 'hidden'; }")
        page.wait_for_function("() => document.querySelector('.film-demain track').readyState === 2")
        assert video.evaluate("v => [v.videoWidth, v.videoHeight]") == dimensions
        assert video.evaluate("""v => v.duration === 90 && v.controls && v.playsInline && !v.autoplay
                                 && v.textTracks[0].language === 'fr' && v.textTracks[0].cues.length > 0""")
        expect(video).to_have_attribute("poster", re.compile(rf"demain-{fmt}\.webp"))
        expect(page.locator("dialog a.text-link")).to_have_attribute("href", transcription.get_attribute("href"))
        expect(page.locator("dialog .btn")).to_have_attribute("href", FORM + transmis)
        video.evaluate("v => { v.muted = true; v.currentTime = 89.7; return v.play(); }")
        page.wait_for_function("() => document.querySelector('.film-demain video').ended")
        expect(page.locator("dialog .btn")).to_be_visible()
        page.set_viewport_size({"width": hauteur, "height": largeur})
        assert video.evaluate("v => [v.videoWidth, v.videoHeight]") == dimensions
        page.set_viewport_size({"width": largeur, "height": hauteur})
        page.locator("dialog button").tap() if portrait else page.keyboard.press("Escape")
        expect(bouton).to_be_focused()
        expect(page.locator("dialog")).to_have_count(0)
        assert not any(f"demain-{autre}" in u for u in requetes)
        assert medias() == {f"/cinema/demain-{fmt}.mp4", f"/cinema/demain-{fmt}.fr.vtt"}
        if transmis:
            # Le client Vercel ignore les navigateurs automatisés. Dans ce cas
            # le script de campagne laisse les événements en attente dans vaq.
            # Contrôler cette file sans simuler un visiteur auprès de Vercel.
            if page.evaluate("navigator.webdriver && typeof window.va !== 'function'"):
                evenements = page.evaluate("""() => window.vaq
                    .filter(([type]) => type === 'event').map(([, item]) => item.name)""")
            else:
                evenements = [m.get("en") for m in mesures]
            assert evenements.count("demain_film") == 1, evenements
        activer(page.locator(".geste"))
        expect(page.locator(".transforme")).to_be_visible(timeout=16000)
        assert ("/cinema/avion-16x9-leger.mp4" in medias()) == (not reduire)
        activer(page.locator('.chapitres a[href="#reformuler"]'))
        expect(page.locator("#reformuler")).to_be_visible()
        activer(page.locator('.chapitres a[href="#classeurs"]'))
        expect(page.locator("#classeurs")).to_be_in_viewport(timeout=5000)
        activer(page.locator(".mobile-doclia"))
        expect(page.locator("dialog img")).to_be_visible()
        page.keyboard.press("Escape")
        expect(page.locator("dialog[open]")).to_have_count(0)
    assert not contexte.cookies() and not erreurs, erreurs
    activer(essai)
    page.wait_for_url(FORM + transmis)
    assert clics == [FORM + transmis], clics
    assert not erreurs, erreurs
    assert not any("exclu" in str(m) for m in mesures)
    contexte.close()
    print(largeur, source, fmt, "script" if script else "sans script", "OK", evenements)


if __name__ == "__main__":
    if BASE != PUBLIC and urlsplit(BASE).hostname not in ("127.0.0.1", "localhost"):
        raise SystemExit("Utiliser le serveur local de contrôle ou https://doclia.fr.")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        verifier(browser, 390, 844, "instagram")
        verifier(browser, 1366, 768, "facebook")
        verifier(browser, 320, 568, "tiktok", reduire=True)
        verifier(browser, 390, 844, "youtube", script=False)
        verifier(browser, 1366, 768, "linkedin", script=False)
        browser.close()
