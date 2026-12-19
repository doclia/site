"""En-tête de 320 à 1440 px, clavier et navigation sans script. Usage : python3 controles/menu.py <dossier>"""
import os
from pathlib import Path
import sys
from playwright.sync_api import expect, sync_playwright

BASE = os.environ.get("DOCLIA_BASE", "http://127.0.0.1:8787").rstrip("/")
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in (320, 390, 820, 1024, 1060, 1061, 1088, 1184, 1280, 1440):
        page = browser.new_page(viewport={"width": width, "height": 844}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda exc: errors.append(str(exc)))
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.goto(BASE + "/")
        page.evaluate("document.fonts.ready")
        expect(page.locator(".top .btn")).to_be_in_viewport(ratio=1)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.screenshot(path=OUT / f"menu-{width}.png")
        nav = page.locator(".mobile-nav")
        if width <= 1060:
            expect(page.locator(".wide-nav")).to_be_hidden()
            summary = nav.locator("summary")
            summary.press("Enter")
            expect(nav.locator("nav")).to_be_visible()
            page.keyboard.press("Tab")
            expect(nav.locator("a").first).to_be_focused()
            page.screenshot(path=OUT / f"ouvert-{width}.png")
            page.keyboard.press("Escape")
            expect(nav.locator("nav")).to_be_hidden()
            expect(summary).to_be_focused()
        else:
            expect(nav).to_be_hidden()
            expect(page.locator(".wide-nav a:visible")).to_have_count(6)
        assert not errors, errors
        page.context.close()
    page = browser.new_page(java_script_enabled=False, reduced_motion="reduce", viewport={"width": 390, "height": 844})
    page.goto(BASE + "/")
    page.evaluate("document.fonts.ready")
    page.locator(".mobile-nav summary").click()
    page.locator(".mobile-nav a[href='/etablissements']").click()
    expect(page).to_have_url(BASE + "/etablissements")
    browser.close()
    print("Menu, liens, clavier et navigation sans JavaScript OK")
