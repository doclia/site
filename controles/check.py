"""Pages du site à 390, 820 et 1440 px : console, CSP, requêtes externes, échecs, débordement, police ; une capture par page. Usage : python3 controles/check.py <dossier_captures>"""
import os
from pathlib import Path
BASE=os.environ.get("DOCLIA_BASE","http://127.0.0.1:8787")
import sys
from playwright.sync_api import sync_playwright
OUT=Path(sys.argv[1])
OUT.mkdir(exist_ok=True, parents=True)
pb=0
PAGES = sorted("/" if f.stem == "index" else "/" + f.stem
               for f in Path(__file__).resolve().parents[1].glob("*.html"))
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in (390,820,1440):
        ctx=b.new_context(viewport={"width":w,"height":900})
        for path in PAGES:
            pg=ctx.new_page(); logs=[]; ext=[]; fails=[]
            pg.on("console", lambda m: logs.append(f"{m.type}: {m.text}") if m.type in ("error", "warning") else None)
            pg.on("pageerror", lambda e: logs.append(f"pageerror: {e}"))
            pg.on("request", lambda r: ext.append(r.url) if not r.url.startswith(BASE+"/") else None)
            pg.on("requestfailed", lambda r: fails.append(r.url))
            resp = pg.goto(BASE+path)
            assert resp.status == 200 and not resp.headers.get("set-cookie"), path
            pg.evaluate("document.fonts.ready")
            pg.evaluate("Promise.all(Array.from(document.images, im => {im.loading='eager';return im.decode()}))")
            over=pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")
            font=pg.evaluate("document.fonts.check('16px Inter') && [...document.fonts].some(f=>f.status==='loaded')")
            bad = logs or ext or fails or over>0 or not font
            if bad: pb+=1
            print(f"{w:>5} {path:<24} console={logs} externes={ext} échecs={fails} débord={over}px police={font}")
            name=(path.strip('/') or 'accueil').replace('/','_')
            pg.screenshot(path=f"{OUT}/{name}_{w}.png", full_page=True)
            pg.close()
        ctx.close()
    b.close()
print("PROBLÈMES:", pb)

if pb:
    raise SystemExit(1)
