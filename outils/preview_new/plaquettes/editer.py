"""Recrée quatre PDF balisés et les cinq vignettes. L’original Ergothérapeutes reste intact."""
import json
import subprocess
from base64 import b64encode
from functools import cache
from html import escape
from io import BytesIO
from pathlib import Path
from string import Template

import pymupdf
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from playwright.sync_api import sync_playwright
from reportlab.graphics.barcode import qrencoder

SOURCE = Path(__file__).resolve().parent
SITE = SOURCE.parents[2]
MEDIA = SITE / "preview_new" / "media"


@cache
def polices():
    """Figer trois graisses d’Inter pour que le PDF conserve du vrai texte sélectionnable."""
    regles = []
    for poids in (400, 600, 700):
        police = TTFont(SITE / "assets/fonts/inter-latin.woff2")
        instantiateVariableFont(police, {"wght": poids, "opsz": 18}, inplace=True)
        police.flavor = None
        tampon = BytesIO()
        police.save(tampon)
        src = b64encode(tampon.getvalue()).decode("ascii")
        regles.append(f'@font-face{{font-family:Inter;font-weight:{poids};src:url("data:font/ttf;base64,{src}")}}')
    return "\n".join(regles)


def code_qr(url):
    """QR vectoriel avec une zone blanche de quatre modules de chaque côté."""
    qr = qrencoder.QRCode(None, qrencoder.QRErrorCorrectLevel.M)
    qr.addData(url)
    qr.make()
    n = qr.getModuleCount()
    cells = "".join(f"M{x} {y}h1v1h-1z" for y in range(n) for x in range(n) if qr.isDark(y, x))
    return (f'<svg aria-hidden="true" viewBox="-4 -4 {n + 8} {n + 8}" xmlns="http://www.w3.org/2000/svg">'
            f'<path fill="#142e46" d="{cells}"/></svg>')


def offre(slug, texte):
    if slug == "etablissements":
        return """<section class="offre">
          <h2>Préparer votre demande de tarif</h2>
          <p>Indiquez le nombre d’élèves à équiper, les appareils disponibles et l’organisation
          de l’accompagnement. Contactez Doclia par téléphone ou par courriel pour définir
          ensemble une offre adaptée à votre établissement.</p>
          <p class="precision">Merci de ne transmettre ni nom d’élève ni information personnelle.</p>
        </section>"""
    return f"""<section class="offre">
      <h2>Essai gratuit pour l’élève</h2>
      <p><strong>7 jours sans carte</strong>, sans prélèvement, ou <strong>30 jours avec carte</strong>,
      suivis d’un paiement annuel sauf résiliation avant la fin de l’essai.</p>
      <div class="prix">
        <p><strong>Solo</strong><b>48 € par an</b></p>
        <p><strong>Mode AESH pour l’élève</strong><b>84 € par an</b></p>
        <p><strong>Compte AESH</strong><b>Gratuit à vie</b></p>
      </div>
      <p class="precision">{escape(texte["info"])}</p>
    </section>"""


def composer(slug, public, texte):
    def ressource(mime, chemin):
        return "data:" + mime + ";base64," + b64encode((SITE / chemin).read_bytes()).decode("ascii")

    modele = Template((SOURCE / "fiche.html").read_text(encoding="utf-8"))
    styles = (SOURCE / "impression.css").read_text(encoding="utf-8")
    champs = {k: escape(v) for k, v in texte.items() if isinstance(v, str)}
    return modele.substitute(
        champs, public=escape(public), logo=ressource("image/svg+xml", "assets/img/logo.svg"),
        illustration=ressource("image/webp", f'images/{texte["image"]}.webp'),
        styles=polices() + styles,
        adresse=champs["url"].removeprefix("https://"), qr=code_qr(texte["url"]),
        exemple="".join(f"<section><h2>{escape(t)}</h2><p>{escape(p)}</p></section>"
                        for t, p in texte["exemple"]),
        etapes="".join(f"<li><h3>{escape(t)}</h3><p>{escape(p)}</p></li>"
                       for t, p in texte["etapes"]),
        formule=offre(slug, texte))


def imprimer(page, source, pdf):
    page.set_content(source)
    page.evaluate("document.fonts.ready")
    page.evaluate("Promise.all(Array.from(document.images, image => image.decode()))")
    if not page.evaluate("""() => document.fonts.check('16px Inter')
                          && document.body.scrollHeight <= document.body.clientHeight + 1"""):
        raise ValueError(f"{pdf.name} dépasse le gabarit A4 ou la police n’est pas chargée.")
    resultat = page.pdf(print_background=True, prefer_css_page_size=True, tagged=True, outline=True)
    with pymupdf.open(stream=resultat, filetype="pdf") as doc:
        doc.set_metadata({"title": page.title(), "author": "Doclia", "creator": "Doclia"})
        doc.rewrite_images(quality=92)
        doc.save(pdf, deflate=True, garbage=1)


def editer():
    catalogue = json.loads((SOURCE / "catalogue.json").read_text(encoding="utf-8"))
    textes = json.loads((SOURCE / "textes.json").read_text(encoding="utf-8"))
    if set(catalogue) != set(textes):
        raise ValueError("Vérifier la liste des textes et celle des fichiers fournis.")
    with sync_playwright() as pw:
        navigateur = pw.chromium.launch()
        page = navigateur.new_page(locale="fr-FR")
        page.emulate_media(media="print")
        for slug, fiche in catalogue.items():
            pdf = MEDIA / f"doclia-{slug}.pdf"
            if slug != "ergotherapeutes":
                imprimer(page, composer(slug, fiche["public"], textes[slug]), pdf)
            with pymupdf.open(pdf) as doc:
                if len(doc) != 1 or doc.xref_get_key(doc.pdf_catalog(), "StructTreeRoot")[0] == "null":
                    raise ValueError(f"{pdf.name} doit comporter une page balisée.")
                if any(abs(a - b) > 2 for a, b in zip(doc[0].mediabox[2:], (595, 842))):
                    raise ValueError(f"{pdf.name} doit être au format A4.")
            subprocess.run(["pdftocairo", "-jpeg", "-jpegopt", "quality=90,optimize=y",
                            "-singlefile", "-scale-to", "560", pdf, MEDIA / f"plaquette-{slug}"], check=True)
            print(f"{pdf.name} · {pdf.stat().st_size} octets")
        navigateur.close()


if __name__ == "__main__":
    editer()
