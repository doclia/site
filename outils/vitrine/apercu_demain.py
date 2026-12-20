"""Essai du lecteur de Demain avec un lot externe. Tout reste sur la machine locale."""
import argparse
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from generer import MEDIAS_DEMAIN, SITE, SOURCE, render


def assembler(racine, medias):
    if medias.resolve().is_relative_to(SITE) or racine.resolve().is_relative_to(SITE):
        raise ValueError("Le dossier des films doit rester hors du dépôt.")
    pages = dict(render(medias))
    for nom in ("assets", "images", "media"):
        shutil.copytree(SITE / nom, racine / nom)
    for nom in ("vercel.json", ".vercelignore"):
        shutil.copyfile(SITE / nom, racine / nom)
    dossier = racine / "preview_solo"
    shutil.copytree(SITE / "preview_solo", dossier)
    shutil.copyfile(SOURCE / "preview_solo/demain.js", dossier / "demain.js")
    shutil.copyfile(SOURCE / "preview_solo/raccord.css", dossier / "raccord.css")
    for nom in MEDIAS_DEMAIN:
        shutil.copyfile(medias / nom, dossier / Path(nom).name)
    for nom, texte in pages.items():
        (racine / nom).write_text(texte, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("medias", type=Path, help="Dossier de livraison contenant films/ et visuels/")
    parser.add_argument("--port", type=int, default=8789)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="doclia-demain-") as sortie:
        racine = Path(sortie).resolve()
        if racine.is_relative_to(SITE):
            raise SystemExit("Choisir un dossier temporaire hors du dépôt.")
        assembler(racine, args.medias.resolve())
        print(f"Contrôle local sur http://127.0.0.1:{args.port}/preview_solo/demain", flush=True)
        try:
            subprocess.run([sys.executable, "-I", str(SITE / "controles/serve.py"),
                            sortie, str(args.port)], check=True)
        except KeyboardInterrupt:
            pass
