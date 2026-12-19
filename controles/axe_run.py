"""axe-core (WCAG 2.0 à 2.2 A et AA, bonnes pratiques) sur toutes les pages à 390 et 1440 px. Usage : python3 controles/axe_run.py <chemin/axe.min.js>"""
import sys
import os
from pathlib import Path
BASE=os.environ.get("DOCLIA_BASE","http://127.0.0.1:8787")
from playwright.sync_api import sync_playwright
failures = 0
AXE=open(sys.argv[1]).read()  # chemin de axe.min.js (npm install axe-core)
PAGES = sorted("/" if f.stem == "index" else "/" + f.stem
               for f in Path(__file__).resolve().parents[1].glob("*.html"))
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_context(bypass_csp=True, viewport={"width":390,"height":900}).new_page()
    for width in (390, 1440):
        pg.set_viewport_size({"width":width,"height":900})
        for path in PAGES:
            pg.goto(BASE+path)
            pg.add_script_tag(content=AXE)  # injection de test, hors CSP du site (bypass dans le contexte de test)
            r=pg.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa','best-practice']})")
            v=r["violations"]
            failures += len(v)
            print(width, path, "violations:", len(v))
            for x in v: print("   ", x["id"], x["impact"], len(x["nodes"]), x["nodes"][0]["target"])
    b.close()

if failures:
    raise SystemExit(1)
