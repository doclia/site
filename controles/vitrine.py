"""Vérifie les routes et les parcours de la vitrine sur le serveur local de contrôles."""
import os
import xml.etree.ElementTree as ET
import re
from pathlib import Path
from urllib.parse import urljoin, urlsplit

from playwright.sync_api import expect, sync_playwright

SITE = Path(__file__).resolve().parents[1]
BASE = os.getenv("DOCLIA_BASE", "http://127.0.0.1:8787").rstrip("/")
CHOIX = "https://doclia.app/register"
ELEVE = "https://doclia.app/register/eleve"
AESH = "https://doclia.app/register/aesh"
ROUTES = {"/" if p.stem == "index" else "/" + p.stem for p in SITE.glob("*.html")}
STATES = {"/404", "/confirmer", "/merci", "/inscription-confirmee", "/lien-expire", "/erreur",
          "/reponse-enregistree", "/demande-envoyee", "/demande-erreur"}
PUBLIC = ROUTES - STATES
FORMS = {"/confirmer": "confirm", "/inscription-confirmee": "needs"}
ESSAIS = ("7 jours sans carte", "30 jours avec carte")
LIGNE_SOLO = "7 jours sans carte, ou 30 jours avec carte · Solo 48 €/an"
TUTOIEMENT = re.compile(r"\b(?:tu|toi|te|tes|ta|ton|choisis|repère|essaie|prends|relis)\b|\bt[’']\w+", re.I)


def check_copy(page, path):
    """Inclure les réponses repliées et les onglets qui ne sont pas sélectionnés."""
    expect(page.locator(".stars,.marks,.i-star,.i-spark")).to_have_count(0)
    assert not re.search("[★☆✦✧✨⭐]", page.locator("body").text_content()), path
    # Examiner aussi les questions repliées et la fiche imprimable.
    if path in ("/", "/eleves", "/demain", "/familles", "/fiche-famille", "/essai", "/tarifs"):
        text = " ".join(page.locator("main").text_content().split())
        offers = re.findall(r"\b(?:7|30) jours (?:avec|sans) carte", text)
        assert offers and offers == list(ESSAIS) * (len(offers) // 2), (path, offers)
        if path != "/tarifs":
            assert "présélection" not in text, path
    if path == "/go":
        expect(page.locator(".terms")).to_contain_text("7 jours sans carte bancaire")
        offers = re.findall(r"\b(?:7|30) jours (?:avec|sans) carte", page.locator(".facts").text_content())
        assert offers == list(ESSAIS), (path, offers)
    selector = "header,footer"
    if path == "/":
        selector += ",main > :not(.intro)"
    elif path not in ("/eleves", "/demain", "/go"):
        selector += ",main"
    for section in page.locator(selector).all():
        match = TUTOIEMENT.search(section.text_content())
        assert not match, f"Tutoiement hors de l’espace élève sur {path} ({match.group()})"


def check_pages(page):
    links = set()
    anchors = {}
    plan = set()
    for path in sorted(ROUTES):
        resp = page.goto(BASE + path)
        assert resp.status == 200 and page.url == BASE + path, path
        assert "noindex" not in resp.headers.get("x-robots-tag", "") or path in STATES, path
        canonical = page.locator('link[rel="canonical"]')
        robots = page.locator('meta[name="robots"]')
        analytics = page.locator('script[src="/_vercel/insights/script.js"]')
        measure = page.locator('script[src^="/media/mesure.js"]')
        if path in PUBLIC:
            expect(robots).to_have_count(0)
            expect(canonical).to_have_attribute("href", "https://doclia.fr" + path)
            expect(page.locator('meta[property="og:url"]')).to_have_attribute("content", "https://doclia.fr" + path)
            expect(analytics).to_have_count(1)
            expect(measure).to_have_count(1)
        else:
            assert "noindex" in robots.get_attribute("content"), path
            for locator in (canonical, analytics, measure):
                expect(locator).to_have_count(0)
        expect(page.locator("form")).to_have_count(int(path in FORMS))
        if path in FORMS:
            expect(page.locator("form")).to_have_attribute("method", "post")
        expect(page.locator("main h1")).to_have_count(1)
        check_copy(page, path)
        expect(page.locator('img:not([src]), img[src=""]')).to_have_count(0)
        if path == "/go":
            expect(page.locator('header .brand')).to_have_attribute("href", "/")
            expect(page.locator('header .mobile-nav summary')).to_be_visible()
            expect(page.locator('header .mobile-nav nav')).to_be_hidden()
            expect(page.locator('header a[data-open="film"]')).to_have_count(1)
            expect(page.locator('.choices [data-open]')).to_have_count(6)
            expect(page.locator(f'a[data-try][href="{ELEVE}"]')).to_have_count(4)
            expect(page.locator('footer a[href="/familles#commencer"]')).to_have_count(1)
            expect(page.locator('footer a[href="/confidentialite"]')).to_have_count(1)
        else:
            inscription = ELEVE if path == "/demain" else CHOIX
            expect(page.locator(".top .btn")).to_have_attribute("href", inscription)
            expect(page.locator(f'footer a[href="{inscription}"]')).to_have_count(1)
            expect(page.locator('footer a[href="/plaquettes"]')).to_have_count(1)
            expect(page.locator('footer a[href="https://www.tiktok.com/@doclia.fr"]')).to_have_count(1)
        provenance = page.locator('script[src^="/cinema/provenance.js"]')
        expect(provenance).to_have_count(int(path in PUBLIC))
        if path in PUBLIC:
            assert set(provenance.get_attribute("data-pages").split()) == PUBLIC, path
        expect(page.locator('.btn[href^="/essai"]')).to_have_count(0)
        expect(page.locator('script:not([src]),style,[style]')).to_have_count(0)
        ids = page.locator("[id]").evaluate_all("(els) => els.map(el => el.id)")
        assert len(set(ids)) == len(ids), f"Identifiant en double sur {path}"
        anchors[path] = set(ids)
        refs = page.locator("[href],[src],[poster],[action],[srcset]").evaluate_all("""
          els => els.flatMap(el => ['href','src','poster','action','srcset']
            .filter(attr => el.hasAttribute(attr)).map(attr => [attr, el.getAttribute(attr)]))
        """)
        for attr, ref in refs:
            dest = urlsplit(urljoin(path, ref))
            if attr == "action":
                assert ref == "https://rmrereijbpixjfzuozxq.supabase.co/functions/v1/waitlist?action=" + FORMS[path]
                continue
            if ref == "/_vercel/insights/script.js":
                assert path in PUBLIC and attr == "src"
                continue
            if dest.scheme:
                assert attr == "href" and dest.scheme in {"https", "tel", "mailto"}, ref
                continue
            if dest.path.startswith(("/images/", "/videos/", "/assets/", "/media/", "/cinema/")):
                assert (SITE / dest.path.lstrip("/")).is_file(), ref
            else:
                assert dest.path in ROUTES, (path, ref)
                if dest.fragment:
                    links.add((dest.path, dest.fragment))
                if path == "/plan":
                    plan.add(dest.path)
    assert plan == PUBLIC, f"Écart du plan {PUBLIC ^ plan}"
    sitemap = ET.parse(SITE / "sitemap.xml").findall(".//{*}loc")
    assert sorted(loc.text for loc in sitemap) == sorted("https://doclia.fr" + path for path in PUBLIC)
    for path, anchor in links:
        assert anchor in anchors[path], f"Ancre absente {path}#{anchor}"
    for src in list(SITE.glob("*.html")) + [SITE / "sitemap.xml", SITE / "robots.txt"]:
        html = src.read_text(encoding="utf-8")
        assert not any(sub in html for sub in ("/preview_new", "/preview_solo", "/archive__01")), src.name
    print(len(ROUTES), "pages, plan, sitemap, liens, ancres, ressources, mesure et indexation OK")


def check_brochures(page, touch):
    """Un extrait lisible sans lecteur PDF et le même fichier depuis les deux boutons."""
    root = BASE
    page.goto(root)
    if touch:
        page.locator(".mobile-nav summary").tap()
        page.locator('.mobile-nav [href$="/plaquettes"]').tap()
    else:
        page.locator('#questions [href$="/plaquettes"]').click()
    expect(page).to_have_url(root + "/plaquettes")
    audiences = ["eleves", "familles", "aesh", "ergotherapeutes", "etablissements"]
    assert page.locator(".brochure").evaluate_all("els => els.map(el => el.id)") == audiences
    for slug in audiences:
        article = page.locator("#" + slug)
        shortcut = page.locator(f'.brochure-links a[href="#{slug}"]')
        shortcut.tap() if touch else shortcut.press("Enter")
        expect(article).to_be_in_viewport()
        link = article.locator("[download]")
        path = link.get_attribute("href")
        filename = link.get_attribute("download")
        assert filename.lower() == f"doclia_{slug}_a4.pdf"
        assert urlsplit(path).path == f"/media/{filename}"
        pdf = (SITE / urlsplit(path).path.lstrip("/")).read_bytes()
        assert pdf.startswith(b"%PDF-")
        expect(article.locator(".brochure-meta")).to_contain_text(f"{round(len(pdf) / 1000)} ko")
        preview = article.locator(".paper")
        expect(preview).to_have_attribute("href", path)
        preview.tap() if touch else preview.press("Enter")
        dialog = page.get_by_role("dialog")
        expect(dialog).to_be_visible()
        expect(dialog.locator(".reader-example section")).to_have_count(2)
        expect(dialog.locator("[download]")).to_have_attribute("href", path)
        expect(dialog.locator(".text-link")).to_have_attribute("href", path)
        if touch:
            dialog.get_by_role("button", name="Fermer").tap()
        else:
            page.keyboard.press("Escape")
        expect(dialog).to_have_count(0)
        expect(preview).to_be_focused()
        with page.expect_download() as downloaded:
            link.tap() if touch else link.press("Enter")
        file = downloaded.value
        assert file.suggested_filename == filename
        assert file.path().read_bytes() == pdf
    print("Cinq aperçus et téléchargements PDF vérifiés", page.viewport_size["width"])


def check_film(page, name, cues=(), script=True):
    """Le texte arrondi ne doit pas servir de position dans le MP4."""
    orientation = "portrait" if page.viewport_size["width"] <= page.viewport_size["height"] else "paysage"
    path = "/media/" + name
    clip = BASE + path + "-" + orientation
    version = "?v=20261219" if name == "avec-marie" else ""
    video = page.locator("#lecteur")
    expect(page.locator("video")).to_have_count(1)
    expect(video).to_be_visible()
    expect(video).to_have_attribute("preload", "none")
    expect(video).to_have_js_property("autoplay", False)
    expect(video).to_have_js_property("paused", True)
    expect(video).to_have_js_property("playsInline", True)
    if script:
        expect(video).to_have_js_property("src", clip + ".mp4" + version)
        expect(video).to_have_js_property("poster", clip + ".webp" + version)
    else:
        expect(video).to_have_js_property("controls", True)
        expect(page.locator(".film-player img")).to_have_js_property("currentSrc", clip + ".webp" + version)
        source = video.locator("source[media]" if orientation == "portrait" else "source:not([media])")
        expect(source).to_have_js_property("src", clip + ".mp4" + version)
    track = video.locator('track[kind="captions"][srclang="fr"]')
    expect(track).to_have_attribute("src", path + ".fr.vtt" + version)
    transcript = page.get_by_role("link", name="Lire la transcription")
    expect(transcript).to_have_attribute("href", path + ".fr.txt" + version)
    expect(transcript).to_be_visible()
    chapters = page.locator(".chapters a:visible")
    expect(chapters).to_have_count(len(cues))
    for chapter, (cue, time) in zip(chapters.all(), cues):
        expect(chapter).to_have_attribute("data-cue", cue)
        expect(chapter).to_have_js_property("href", clip + ".mp4" + version + "#t=" + cue)
        expect(chapter.locator("span")).to_have_text(time)


MARIE = [("0", "0:00"), ("6", "0:06"), ("10.88", "0:11"), ("15.52", "0:16")]
DECOUVRIR = [("59.8", "1:00"), ("89.6", "1:30"), ("107.32", "1:47"), ("120.24", "2:00")]


def check_end_card(page, touch):
    """Les coordonnées proviennent des deux images de fin du film de 158,56 s."""
    player = page.locator(".doclia-fin video")
    link = page.locator(".doclia-inscription")
    expect(link).to_have_attribute("href", CHOIX)
    expect(link).to_be_hidden()
    if not player.evaluate("""v => !!v.canPlayType('video/mp4; codecs="avc1.640028,mp4a.40.2"')"""):
        return
    if page.locator(".workshop").count():
        page.locator(".workshop [data-cue]").click()
    page.wait_for_function("() => document.querySelector('.doclia-fin video').readyState >= 2")
    for instant in (150.76, 150.8, 154):
        player.evaluate("(v, t) => { v.pause(); v.currentTime = t; }", instant)
        page.wait_for_function("""t => {
          const v = document.querySelector('.doclia-fin video');
          return !v.seeking && v.readyState >= 2 && Math.abs(v.currentTime - t) < .02;
        }""", arg=instant)
        assert link.is_visible() == (instant >= 150.8), instant
    player.evaluate("v => v.scrollIntoView({block:'center', behavior:'instant'})")
    assert player.evaluate("""v => {
      const {x,y,width} = v.getBoundingClientRect(), k = width / v.videoWidth;
      const points = v.videoHeight > v.videoWidth ?
        [[532,1061],[540,1236]] : [[960,682],[960,832],[1514,740]];
      return points.every(([u,t]) => document.elementFromPoint(x+u*k, y+t*k)?.matches('.doclia-inscription'));
    }""")
    player.evaluate("v => { v.muted = true; v.currentTime = 158.16; return v.play(); }")
    page.wait_for_function("() => document.querySelector('.doclia-fin video').ended")
    expect(link).to_be_visible()
    link.tap(trial=True) if touch else link.click(trial=True)
    if page.locator(".chapters").count():
        page.locator('.chapters [data-cue="89.6"]').click()
    else:
        player.evaluate("v => v.play()")
    expect(link).to_be_hidden()


def check_video_targets(browser):
    """Les éléments décoratifs ne doivent pas bloquer le clic avec le texte agrandi."""
    for width, height in ((568, 320), (1061, 740)):
        page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
        cdp = page.context.new_cdp_session(page)
        cdp.send("Page.enable")
        cdp.send("Page.setFontSizes", {"fontSizes": {"standard": 32, "fixed": 32}})
        page.goto(BASE)
        page.evaluate("document.fonts.ready")
        page.locator(".hero [data-presentation]").click(trial=True, timeout=5000)
        button = page.locator(".scan-play")
        button.click(trial=True, timeout=5000)
        assert button.evaluate("""button => {
          const b = button.getBoundingClientRect(), p = button.parentElement.getBoundingClientRect();
          return b.top >= p.top && b.bottom <= p.bottom && b.left >= p.left && b.right <= p.right;
        }"""), width
        page.context.close()


def check_flow(page, touch):
    def activate(selector):
        item = page.locator(selector)
        item.tap() if touch else item.click()

    root = BASE
    page.goto(root)
    if touch:
        toggle = page.locator(".mobile-nav summary")
        toggle.press("Enter")
        expect(page.locator(".mobile-nav nav")).to_be_visible()
        page.keyboard.press("Tab")
        expect(page.locator(".mobile-nav a").first).to_be_focused()
        page.keyboard.press("Escape")
        expect(toggle).to_be_focused()
        expect(page.locator(".mobile-nav nav")).to_be_hidden()
        toggle.tap()
        activate('.mobile-nav [href$="/eleves"]')
        expect(page).to_have_url(root + "/eleves")
        activate(".top .brand")
    expect(page.locator(".hero .btn").first).to_have_text("Essayer gratuitement")
    expect(page.locator(".hero .btn").first).to_have_attribute("href", ELEVE)
    expect(page.locator(".hero .reassure")).to_have_text(LIGNE_SOLO)
    trials = re.compile("7 jours sans carte.*30 jours avec carte.*sauf résiliation")
    expect(page.locator(".plan-trials")).to_contain_text(trials)
    check_film(page, "le-scan")
    expect(page.get_by_role("button", name="Voir le scan en 15 secondes")).to_be_visible()
    presentation = page.locator(".hero [data-presentation]")
    expect(presentation).to_have_attribute("href", "/demo#video")
    expect(presentation).to_have_accessible_name("Voir la présentation Vidéo · 2 min 39 s")
    expect(presentation).to_be_in_viewport(ratio=1)
    assert not page.evaluate("performance.getEntriesByType('resource').some(r => r.name.includes('/media/decouvrir'))")
    presentation.tap() if touch else presentation.press("Enter")
    dialog = page.get_by_role("dialog", name="Découvrir Doclia")
    expect(dialog).to_be_visible()
    orientation = "portrait" if touch else "paysage"
    expect(dialog.locator("video")).to_have_js_property("src", root + "/media/decouvrir-" + orientation + ".mp4")
    expect(dialog.locator("video")).to_have_js_property("controls", True)
    expect(dialog.locator("track")).to_have_attribute("src", "/media/decouvrir.fr.vtt")
    expect(dialog.locator(".btn")).to_have_attribute("href", CHOIX)
    expect(dialog.locator('a[href$="decouvrir.fr.txt"]')).to_be_visible()
    expect(page.locator("#lecteur")).to_have_js_property("paused", True)
    check_end_card(page, touch)
    if touch:
        dialog.get_by_role("button", name="Fermer").tap()
    else:
        page.keyboard.press("Escape")
    expect(dialog).to_have_count(0)
    expect(presentation).to_be_focused()
    expect(page.locator(".aesh-banner")).to_contain_text("Essayez avec Marie")
    activate(".aesh-banner")
    expect(page).to_have_url(root + "/aesh")
    expect(page.locator("#marie")).to_contain_text("élève fictive de première")
    expect(page.locator("#marie")).to_contain_text("sans code ni invitation")
    portrait = page.locator("#marie picture img")
    expect(portrait).to_have_accessible_name("Portrait illustré de Marie.")
    expect(portrait).to_be_in_viewport(ratio=0.98)
    portrait.evaluate("img => img.decode()")
    image = "marie-480.webp" if page.viewport_size["width"] <= 740 else "marie.webp"
    expect(portrait).to_have_js_property("currentSrc", root + "/media/" + image)
    expect(page.locator("#marie .btn")).to_have_attribute("href", AESH)
    expect(page.locator(".top .btn")).to_have_attribute("href", CHOIX)
    expect(page.locator("#session")).to_contain_text(re.compile("QR code.*six chiffres"))
    check_film(page, "avec-marie", MARIE)
    expect(page.locator('#marie [href="#video"]')).to_have_attribute("data-cue", "0")
    # Retarder la miniature du classeur pour tester le clic sur connexion lente.
    pending = []
    page.route("**/images/capture-4-1.webp", lambda route: pending.append(route), times=1)
    activate(".top .brand")
    activate(".hero-art .result-slip")
    expect(page.get_by_role("dialog")).to_be_visible()
    expect(page.locator("dialog img")).to_have_attribute("src", "/images/tel-b-texte-grand.webp")
    page.keyboard.press("Escape")
    expect(page.locator("dialog img")).to_have_count(0)
    expect(page.locator(".hero-art .result-slip")).to_be_focused()
    tour = page.locator("[data-tour]")
    tour.get_by_role("tab").first.press("ArrowRight" if touch else "ArrowDown")
    expect(tour.locator("#modifier")).to_be_visible()
    tour.get_by_role("tab").nth(1).press("End")
    expect(tour.locator("#retrouver")).to_be_visible()
    thumbnail = tour.locator("#retrouver .zoom")
    size = thumbnail.evaluate("a => [a.offsetWidth, a.offsetHeight]")
    assert min(size) >= 44, f"Zone de zoom trop petite avant chargement : {size}"
    activate("#retrouver .zoom")
    expect(page.get_by_role("dialog")).to_be_visible()
    page.wait_for_function('document.querySelector("dialog img").naturalWidth > 0')
    page.keyboard.press("Escape")
    expect(thumbnail).to_be_focused()
    assert len(pending) == 1
    pending[0].continue_()
    thumbnail.locator("img").evaluate("img => img.decode()")
    assert thumbnail.evaluate("a => [a.offsetWidth, a.offsetHeight]") == size
    activate('.tour-picker a[href="/demo"]')
    expect(page).to_have_url(root + "/demo")
    expect(page.locator(".notebook")).to_be_visible()
    field = page.locator("#lecon")
    expect(field).to_be_editable()
    initial = field.input_value()
    assert "Par 5" in initial and initial.endswith("555, 280")
    activate(".notebook")
    expect(page.get_by_role("dialog")).to_be_visible()
    expect(page.locator("dialog img")).to_have_attribute("src", "/media/arithmetique.webp")
    page.keyboard.press("Tab")
    expect(page.locator(".zoom-dialog__cadre")).to_be_focused()
    page.keyboard.press("Escape")
    # La fermeture retire la capture et rend le focus au lien.
    expect(page.locator("dialog img")).to_have_count(0)
    expect(page.locator(".notebook")).to_be_focused()
    page.keyboard.press("Tab")
    expect(field).to_be_focused()
    field.press("Control+End")
    field.press_sequentially(", 125")
    expect(field).to_have_value(initial + ", 125")
    activate("[data-reset]")
    expect(field).to_have_value(initial)
    expect(field).to_be_focused()
    check_film(page, "decouvrir", DECOUVRIR)
    expect(page.locator(".workshop .btn")).to_have_attribute("href", ELEVE)
    expect(page.locator(".workshop [data-cue]")).to_have_attribute("data-cue", "59.8")
    expect(page.locator("#video h2")).to_have_text("Découvrir Doclia en 2 min 39 s")
    expect(page.locator("#lecteur")).to_have_accessible_name("Découvrir Doclia, l’espace de travail de l’élève")
    cta = page.locator("#video").get_by_role("link", name="Découvrir", exact=True)
    expect(cta).to_be_visible()
    expect(cta).to_have_attribute("href", CHOIX)
    check_end_card(page, touch)
    page.goto(root + "/eleves")
    expect(page.locator(".secondary-hero .reassure")).to_have_text(LIGNE_SOLO)
    page.goto(root + "/tarifs")
    expect(page.locator("#essais summary").first).to_have_text(ESSAIS[0])
    expect(page.locator("#essais summary").nth(1)).to_have_text(ESSAIS[1])
    expect(page.locator("#essais details").nth(1)).to_contain_text("présélectionnée à l’inscription")
    expect(page.locator(".plan-trials")).to_contain_text(trials)
    expect(page.locator(f'.plan .btn[href="{ELEVE}"]')).to_have_count(2)
    faq = page.locator("details").filter(has_text="Et si je suis AESH")
    faq.locator("summary").click()
    expect(faq.locator("p")).to_contain_text("Votre compte AESH est gratuit")
    activate('.folds a[href$="/aesh"]')
    expect(page).to_have_url(root + "/aesh")
    expect(page.locator("#marie .btn")).to_have_attribute("href", AESH)
    page.goto(root + "/essai#avec-aesh")
    for anchor in ("solo", "avec-aesh", "aesh", "parent"):
        expect(page.locator("#" + anchor)).to_be_visible()
    expect(page.locator("#solo .btn")).to_have_attribute("href", ELEVE)
    expect(page.locator("#aesh .btn")).to_have_attribute("href", AESH)
    page.goto(root + "/familles")
    expect(page.locator("main .btn").first).to_have_attribute("href", ELEVE)
    expect(page.locator("#courriel a[href$='/register/parent']")).to_have_count(1)
    family = page.locator("#commencer article").nth(1).locator("p")
    expect(family).to_contain_text(trials)
    choice = family.inner_text()
    activate('a[href$="/fiche-famille"]')
    expect(page.locator(".guide li").nth(1)).to_contain_text(choice)
    page.goto(root + "/etablissements")
    expect(page.locator("form,input,select,textarea")).to_have_count(0)
    expect(page.locator("[data-print]")).to_be_visible()
    activate('.secondary-hero a[href="#contact"]')
    expect(page).to_have_url(root + "/etablissements#contact")
    phone = page.locator('#contact a[href="tel:+33685166233"]')
    email = page.locator('#contact a[href="mailto:contact@doclia.fr"]')
    expect(phone).to_contain_text("06 85 16 62 33")
    expect(email).to_contain_text("contact@doclia.fr")
    for link in (phone, email):
        expect(link).to_be_in_viewport(ratio=1)
        assert link.bounding_box()["height"] >= 44
    page.goto(root + "/inscription-confirmee")
    page.get_by_role("checkbox").first.check()
    # Tester les anciens liens reçus par e-mail sans envoyer de données.
    expect(page.locator('form [type="submit"]')).to_be_enabled()
    expect(page.locator('form [name="website"]')).to_be_hidden()
    page.goto(root + "/confirmer?t=jeton-test-local")
    expect(page.locator("#jeton")).to_have_value("jeton-test-local")
    expect(page.locator("form button")).to_be_enabled()
    assert page.evaluate("!localStorage.length && !sessionStorage.length && !document.cookie")
    print("Menu, onglets, zoom, démo, essais, contact et questionnaire local OK", page.viewport_size["width"])


def check_demain(page, touch):
    expect(page.locator(".controle .plane")).to_be_visible()
    expect(page.locator('[href="/familles#commencer"]')).to_have_count(1)
    expect(page.locator('[href="/tarifs#essais"]')).to_have_count(1)
    expect(page.locator("#classeurs")).to_contain_text("sauf résiliation")
    expect(page.locator("video, [data-demain], .raccord, script[src*='demain.js']")).to_have_count(0)
    expect(page.locator("h1")).to_have_text("Ton cours, il est où ?Dans ta poche.")
    expect(page.locator(".secondary-hero .reassure")).to_have_text(LIGNE_SOLO)
    expect(page.locator("main")).not_to_contain_text("AESH")
    expect(page.locator(".lesson")).to_contain_text("Français · Victor Hugo")
    expect(page.locator(".lesson h2")).to_have_text("Demain, dès l’aube…")
    expect(page.locator(".reponse")).to_have_text("Il pense à sa fille.")
    expect(page.locator('.classeur a[href="/preview_solo/eleves"]')).to_have_count(1)
    expect(page.locator('.demain .btn').first).to_have_text("Essayer Doclia")
    expect(page.locator(f'a[href="{ELEVE}"]')).to_have_count(4)
    for selector, img in ((".feuille .zoom", "cours-hugo"), (".capture-classeur", "classeur-francais")):
        link = page.locator(selector)
        expect(link).to_have_attribute("href", f"/preview_solo/{img}.webp")
        link.tap() if touch else link.press("Enter")
        expect(page.locator(".zoom-dialog img")).to_have_attribute("src", f"/preview_solo/{img}.webp")
        page.wait_for_function("() => document.querySelector('.zoom-dialog img').naturalWidth > 0")
        page.locator(".zoom-dialog button").tap() if touch else page.keyboard.press("Escape")
        expect(link).to_be_focused()
    print("Demain, avion, vrai cours, classeur et accès direct à l’inscription élève OK", page.viewport_size["width"])


def check_solo(page, touch):
    """Les propositions restent reliées entre elles, sans mesure, même sur doclia.fr."""
    prefix = "/preview_solo"
    for path in ("/", "/demain", "/eleves"):
        target = prefix + path.rstrip("/")
        response = page.goto(BASE + target)
        assert response.status == 200 and "noindex" in response.headers.get("x-robots-tag", "")
        expect(page.locator('meta[name="robots"]')).to_have_attribute("content", "noindex, nofollow, noarchive")
        expect(page.locator('link[rel="canonical"],script[src*="insights"],script[src*="mesure"]')).to_have_count(0)
        expect(page.locator('meta[property="og:url"]')).to_have_attribute("content", "https://doclia.fr" + target)
        expect(page.locator('header .brand')).to_have_attribute("href", prefix)
        expect(page.locator(f'header a[href="{prefix}/eleves"]')).to_have_count(2)
        expect(page.locator(".top .btn")).to_have_attribute("href", ELEVE if path == "/demain" else CHOIX)
        expect(page.locator("main .btn").first).to_have_attribute("href", ELEVE)
        box = page.locator("main .btn").first.bounding_box()
        assert box and box["y"] + box["height"] <= page.viewport_size["height"], (path, box)
        check_copy(page, path)
        if path == "/demain":
            check_demain(page, touch)
        if path == "/":
            rappel = page.locator(".intro .rappel")
            expect(rappel).to_have_attribute("href", prefix + "/demain")
            expect(rappel).to_have_text("Ton cours, il est où ?")
            expect(rappel.locator(".plane")).to_be_visible()
            rappel.tap() if touch else rappel.press("Enter")
            expect(page).to_have_url(BASE + prefix + "/demain")
            page.go_back()
            expect(page.locator(".intro .lead")).to_contain_text("Doclia Solo")
            expect(page.locator(".intro + .aesh-banner")).to_have_attribute("href", "/aesh")
            expect(page.locator('.tools a[href^="/preview_solo/eleves#"]')).to_have_count(4)

    expect(page.locator("h1")).to_have_text("Tes cours.Dans ta poche.")
    expect(page.locator(".secondary-hero .reassure")).to_have_text(LIGNE_SOLO)
    expect(page.locator(".start .btn")).to_have_attribute("href", ELEVE)
    expect(page.locator("#choix-solo")).to_contain_text("Essai gratuit de 7 jours")
    expect(page.locator("main")).not_to_contain_text("AESH")
    for anchor in ("scanner", "reformuler", "classeurs", "agenda"):
        expect(page.locator("#" + anchor)).to_have_count(1)
    link = page.locator(".lesson-tab")
    link.tap() if touch else link.press("Enter")
    expect(page).to_have_url(BASE + prefix + "/eleves#reformuler")
    control = page.locator(".lesson summary")
    text = page.locator(".lesson details p")
    expect(text).to_be_hidden()
    control.tap() if touch else control.press("Enter")
    expect(text).to_be_visible()
    expect(text).to_have_text("Que dit sa façon de marcher sur ce qu’il ressent ?")
    example = page.locator(".sciences")
    example.tap() if touch else example.click()
    expect(page.locator(".zoom-dialog img")).to_be_visible()
    page.keyboard.press("Escape")
    expect(example).to_be_focused()
    control.tap() if touch else control.press("Space")
    expect(text).to_be_hidden()
    print("Préversion Solo, navigation, essai élève et exemple de français OK", page.viewport_size["width"])


def check_large_text(browser):
    """La taille de texte préférée peut doubler indépendamment de la largeur."""
    for width, size in [(320, 24), (390, 24), (390, 32), (820, 32), (1061, 24), (1440, 32)]:
        page = browser.new_page(viewport={"width": width, "height": 864}, reduced_motion="reduce")
        cdp = page.context.new_cdp_session(page)
        cdp.send("Page.enable")
        cdp.send("Page.setFontSizes", {"fontSizes": {"standard": size, "fixed": size}})
        for route in sorted(ROUTES):
            page.goto(BASE + route)
            page.evaluate("document.fonts.ready")
            # Les parents qui masquent le débordement peuvent cacher un titre
            # sans déclencher le défilement horizontal de la page entière.
            clipped = page.evaluate("""() => {
              const nodes = document.querySelectorAll(
                'nav,h1,h2,h3,a:not(.skip),.marked,.btn,button,input,textarea,p,img,summary'
              )
              return Array.from(nodes).filter(el => {
                const r = el.getBoundingClientRect()
                return r.width && (r.right > innerWidth + 3 || r.left < -3)
              }).map(el => el.tagName + '.' + el.className)
            }""")
            assert not clipped, (width, size, route, clipped)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), route
            assert page.locator("header").bounding_box()["height"] < 160, (width, size, route)
        page.context.close()
    print("Texte à 150 % et 200 % sur toute l’arborescence OK")


def check_no_script(browser):
    page = browser.new_page(java_script_enabled=False, reduced_motion="reduce", viewport={"width": 360, "height": 780})
    page.goto(BASE + "/go")
    expect(page.locator("header .watch")).to_have_attribute("href", "/cinema/demain-9x16.mp4")
    page.locator(".mobile-nav summary").click()
    page.locator('.mobile-nav [href="/tarifs"]').click()
    expect(page).to_have_url(BASE + "/tarifs")
    expect(page.locator(".plan.featured .btn")).to_have_attribute("href", ELEVE)
    page.goto(BASE)
    check_film(page, "le-scan", script=False)
    page.locator(".hero [data-presentation]").click()
    expect(page).to_have_url(BASE + "/demo#video")
    expect(page.locator("#video h2")).to_be_in_viewport()
    expect(page.locator("#video .btn")).to_have_attribute("href", CHOIX)
    expect(page.locator(".doclia-inscription")).to_be_hidden()
    page.goto(BASE)
    page.locator(".mobile-nav summary").click()
    expect(page.locator(".tour-panels .panel:visible")).to_have_count(3)
    page.locator('.mobile-nav [href$="/demo"]').click()
    expect(page.locator(".notebook")).to_be_visible()
    expect(page.locator("#lecon")).to_be_editable()
    expect(page.locator("[data-reset]")).to_be_hidden()
    expect(page.locator(".workshop [data-cue]")).to_have_attribute("href", "#video")
    check_film(page, "decouvrir", DECOUVRIR, script=False)
    page.goto(BASE + "/aesh")
    expect(page.locator('#marie [href="#video"]')).to_be_visible()
    check_film(page, "avec-marie", MARIE, script=False)
    page.goto(BASE + "/etablissements")
    expect(page.locator('#contact a[href^="tel:"]')).to_be_visible()
    expect(page.locator('#contact a[href^="mailto:"]')).to_be_visible()
    page.goto(BASE + "/essai")
    expect(page.locator(".signup .btn:visible")).to_have_count(2)
    page.goto(BASE + "/plaquettes")
    expect(page.locator(".brochure [download]")).to_have_count(5)
    for article in page.locator(".brochure").all():
        expect(article.locator(".paper")).to_have_attribute("href", article.locator("[download]").get_attribute("href"))
    page.set_viewport_size({"width": 1280, "height": 800})
    for path, name, cues in (("", "le-scan", ()), ("/aesh", "avec-marie", MARIE), ("/demo", "decouvrir", DECOUVRIR)):
        page.goto(BASE + path)
        check_film(page, name, cues, script=False)
    page.context.close()
    print("Lecture sans JavaScript, films et chapitres en portrait et paysage OK")


if __name__ == "__main__":
    if urlsplit(BASE).hostname not in ("127.0.0.1", "localhost"):
        raise SystemExit("Ces scénarios de formulaires sont réservés au serveur local.")
    issues = []
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        for width, touch in ((1440, False), (390, True)):
            page = browser.new_page(viewport={"width": width, "height": 844}, has_touch=touch,
                                    reduced_motion="reduce", locale="fr-FR")
            page.set_default_timeout(6000)
            page.on("pageerror", lambda exc: issues.append(str(exc)))
            page.on("request", lambda r: issues.append((r.method, r.url))
                    if not r.url.startswith(BASE + "/") or r.method != "GET" else None)
            page.on("response", lambda r: issues.append((r.status, r.url)) if r.status >= 400 else None)
            if not touch:
                check_pages(page)
            check_solo(page, touch)
            check_flow(page, touch)
            check_brochures(page, touch)
            page.context.close()
        check_no_script(browser)
        check_video_targets(browser)
        check_large_text(browser)
        browser.close()
    assert not issues, issues
