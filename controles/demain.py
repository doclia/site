"""Vérifier le montage réservé à la relecture. Démarrer d’abord apercu_demain.py."""
import os
import re
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

BASE = os.getenv("DOCLIA_BASE", "http://127.0.0.1:8789").rstrip("/")
ELEVE = "https://doclia.app/register/eleve"


def verifier(navigateur, largeur, hauteur, reduire=False, script=True):
    portrait = largeur < hauteur
    fmt, autre = ("9x16", "16x9") if portrait else ("16x9", "9x16")
    dimensions = [1080, 1920] if portrait else [1920, 1080]
    page = navigateur.new_page(viewport={"width": largeur, "height": hauteur}, locale="fr-FR",
                              has_touch=portrait, is_mobile=portrait, java_script_enabled=script,
                              reduced_motion="reduce" if reduire else "no-preference")
    requetes, erreurs = [], []
    page.on("request", lambda r: requetes.append((r.method, r.url)))
    page.on("pageerror", lambda e: erreurs.append(str(e)))
    page.on("response", lambda r: erreurs.append((r.status, r.url)) if r.status >= 400 else None)

    def activer(element):
        element.tap() if portrait else element.press("Enter")

    def demandes(texte):
        return {url for _, url in requetes if texte in url}

    reponse = page.goto(BASE + "/preview_solo/demain")
    assert reponse.status == 200 and "noindex" in reponse.headers.get("x-robots-tag", "")
    page.evaluate("document.fonts.ready")
    essai = page.locator(".demain .btn").first
    expect(essai).to_have_attribute("href", ELEVE)
    rect = essai.bounding_box()
    assert rect["y"] + rect["height"] <= hauteur
    bouton = page.locator("[data-demain]:visible")
    expect(bouton).to_have_attribute("href", re.compile(f"demain-{fmt}\\.mp4"))
    transcription = page.locator('.classeur a[href*=".fr.txt"]:visible')
    expect(transcription).to_have_attribute("href", re.compile(f"demain-{fmt}\\.fr\\.txt"))
    assert not demandes(".mp4") and not demandes(".vtt") and not demandes("/demain-")
    raccord = page.locator(".raccord a")
    if reduire or not script:
        expect(raccord).to_have_text("Voir le classeur")
        assert not demandes("leger.mp4")
    else:
        expect(raccord).to_have_text("Déplier la feuille")
        activer(raccord)
        expect(page.locator(".matiere")).to_be_visible(timeout=20000)
        assert page.locator(".plan-avion video").evaluate("v => v.muted && v.duration === 4 && v.ended")
        assert len(demandes("leger.mp4")) == 1
        expect(raccord).to_have_text("Voir le classeur")
        assert not demandes("/demain-")
    if script:
        activer(bouton)
        video = page.locator("dialog video")
        page.wait_for_function("() => document.querySelector('dialog video')?.currentTime > .1")
        video.evaluate("v => { v.pause(); v.textTracks[0].mode = 'hidden'; }")
        page.wait_for_function("() => document.querySelector('dialog track').readyState === 2")
        assert video.evaluate("v => [v.videoWidth, v.videoHeight]") == dimensions
        assert video.evaluate("""v => v.duration === 90 && v.controls && v.playsInline && !v.autoplay
                                 && v.textTracks[0].language === 'fr' && v.textTracks[0].cues.length > 0""")
        expect(page.locator("dialog .text-link[href]")).to_have_attribute("href", transcription.get_attribute("href"))
        expect(page.locator("dialog .btn")).to_have_attribute("href", ELEVE)
        video.evaluate("v => { v.muted = true; v.currentTime = 89.7; return v.play(); }")
        page.wait_for_function("() => document.querySelector('dialog video').ended")
        expect(page.locator("dialog .btn")).to_be_visible()
        page.set_viewport_size({"width": hauteur, "height": largeur})
        assert video.evaluate("v => [v.videoWidth, v.videoHeight]") == dimensions
        page.set_viewport_size({"width": largeur, "height": hauteur})
        page.locator("dialog button").tap() if portrait else page.keyboard.press("Escape")
        expect(bouton).to_be_focused()
        expect(page.locator("dialog")).to_have_count(0)
        assert len(demandes(f"demain-{fmt}.mp4")) == 1 and not demandes(f"demain-{autre}")
    assert all(methode == "GET" and url.startswith(BASE + "/") for methode, url in requetes)
    assert not demandes("_vercel") and not page.context.cookies() and not erreurs, erreurs
    page.context.close()
    print(largeur, fmt, "script" if script else "sans script", "image fixe" if reduire else "raccord", "OK")


if __name__ == "__main__":
    if urlsplit(BASE).hostname not in ("127.0.0.1", "localhost"):
        raise SystemExit("Vérification réservée au serveur de relecture local.")
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        verifier(browser, 390, 844)
        verifier(browser, 1440, 920)
        verifier(browser, 320, 568, reduire=True)
        verifier(browser, 390, 844, reduire=True, script=False)
        verifier(browser, 1440, 920, reduire=True, script=False)
        browser.close()
