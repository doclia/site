"""Comparer /conditions et /confidentialite à Doclia_Pages_Legales_Application.md [adresse]."""
import hashlib
import pathlib
import re
import sys

from playwright.sync_api import sync_playwright

SRC = pathlib.Path(sys.argv[1]).read_text(encoding="utf-8")
BASE = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:8787"


def norm(text):
    text = text.replace("’", "'").replace(" ", " ").replace(" ", " ")
    text = re.sub(r"Dernière mise à jour ?: ?[^\n]*", "", text)
    text = re.sub(r"^> ?", "", text, flags=re.M)
    text = re.sub(r"^\s*- ", " ", text, flags=re.M)
    text = re.sub(r"[*#]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def src(title):
    start = SRC.index("\n", SRC.index(title)) + 1
    text = SRC[start:SRC.index("\n---", start)]
    # V0.15 fournit en annexe les mentions à activer avec Marie et l’essai par SMS.
    # Les réinsérer à leur place dans le texte de référence, sans écarter de phrase.
    if "## À poser à la mise en ligne de la démonstration avec Marie" in SRC:
        appendix = SRC[SRC.index("## À poser à la mise en ligne de la démonstration avec Marie"):SRC.index("## Changelog")]
        demo, retention, sms5, sms6, sms9, sms10 = re.findall(r"^> - (.+)$", appendix, re.M)
        if title.startswith("## Texte 1"):
            inserts = [("> **6. Le journal de bord", demo)]
        else:
            inserts = [("> **6. Pourquoi", sms5), ("> **7. L'intelligence", sms6),
                       ("> ### C. Pour tous", retention + "\n" + sms9),
                       ("> Lorsque des données sont traitées aux États-Unis", sms10)]
        for before, addition in inserts:
            position = text.index(before)
            text = text[:position] + addition + "\n" + text[position:]
    return text


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page()
    fails = []
    for path, title in [("/conditions", "## Texte 1 — `/conditions`"), ("/confidentialite", "## Texte 2 — `/confidentialite`")]:
        page.goto(BASE + path)
        expected = norm(src(title))
        actual = norm(page.inner_text("main"))
        print(path, hashlib.sha256(actual.encode()).hexdigest()[:16], "identique" if expected == actual else "DIFFÉRENT")
        if expected != actual:
            fails.append(path)
            i = next((i for i, pair in enumerate(zip(expected, actual)) if pair[0] != pair[1]), min(len(expected), len(actual)))
            print("  attendu", repr(expected[max(0, i-60):i+60]), "publié", repr(actual[max(0, i-60):i+60]))
    browser.close()
    if fails:
        raise SystemExit("Vérifier " + ", ".join(fails))
