"""Vérifier les anciennes adresses et l’archive en lecture seule, sans exécuter de script."""
from html.parser import HTMLParser
from http.client import HTTPConnection, HTTPSConnection
import os
from pathlib import Path
from urllib.parse import urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
BASE = urlsplit(os.getenv("DOCLIA_BASE", "http://127.0.0.1:8787"))
ARCHIVE = "/archive__01"


def get(path, status=200):
    connection = (HTTPSConnection if BASE.scheme == "https" else HTTPConnection)(BASE.netloc, timeout=25)
    try:
        connection.request("GET", path)
        response = connection.getresponse()
        assert response.status == status, (path, response.status, status)
        assert not response.getheader("Set-Cookie"), path
        return response.headers, response.read()
    finally:
        connection.close()


class ArchivePage(HTMLParser):
    def __init__(self, path, html):
        super().__init__()
        self.path = path
        self.ids = set()
        self.refs = set()
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        assert tag != "form" and "action" not in values, self.path
        if "id" in values:
            self.ids.add(values["id"])
        for attr in ("href", "src", "poster"):
            if attr not in values:
                continue
            url = urlsplit(urljoin(self.path, values[attr]))
            if url.scheme:
                assert tag == "a" and url.scheme in ("https", "mailto", "tel"), (self.path, url)
                continue
            self.refs.add((url.path, url.fragment))


def check_archive():
    pages = {}
    for file in sorted((ROOT / "archive__01").glob("*.html")):
        path = ARCHIVE + ("" if file.stem == "index" else "/" + file.stem)
        headers, body = get(path)
        assert body == file.read_bytes(), path
        assert "noindex" in headers.get("X-Robots-Tag", ""), path
        html = body.decode()
        assert '<meta name="robots" content="noindex, nofollow, noarchive">' in html, path
        assert "archive-note" in html and "/_vercel/" not in html and "mesure.js" not in html, path
        pages[path] = ArchivePage(path, html)
    assert len(pages) == 18
    files = set()
    for path, page in pages.items():
        assert ("/", "") in page.refs, path
        for dest, fragment in page.refs:
            if dest == "/":
                continue
            if dest in pages:
                assert not fragment or fragment in pages[dest].ids, (path, dest, fragment)
            else:
                assert (ROOT / dest[1:]).is_file(), (path, dest)
                files.add(dest)
    for dest in sorted(files):
        if dest.startswith(ARCHIVE + "/"):
            headers, body = get(dest)
            assert "noindex" in headers.get("X-Robots-Tag", "") and body == (ROOT / dest[1:]).read_bytes(), dest
    print(len(pages), "pages archivées, formulaires inactifs, liens et non-indexation OK")


def check_preview_solo():
    folder = ROOT / "preview_solo"
    assert {f.name for f in folder.glob("*.html")} == {"index.html", "eleves.html", "demain.html"}
    for file in sorted(folder.iterdir()):
        slug = "" if file.stem == "index" else "/" + (file.stem if file.suffix == ".html" else file.name)
        path = "/preview_solo" + slug
        headers, body = get(path)
        assert "noindex" in headers.get("X-Robots-Tag", ""), path
        assert body == file.read_bytes(), path
        if file.suffix == ".html":
            assert b'<meta name="robots" content="noindex, nofollow, noarchive">' in body
            assert b"insights/script.js" not in body and b"mesure.js" not in body
    print("Préversion Solo et ressources non indexables, sans mesure OK")


def check_redirects():
    paths = ["/" if f.stem == "index" else "/" + f.stem for f in ROOT.glob("*.html")]
    paths.extend(["/media/decouvrir.fr.vtt", "/media/Doclia_AESH_A4.pdf", "/media/avec-marie-portrait.mp4"])
    redirects = {"/preview_new" + path.rstrip("/"): path for path in paths}
    redirects.update({
        "/docs/doclia-presentation-etablissement.pdf": "/media/Doclia_Etablissements_A4.pdf",
        "/docs/doclia-presentation-aesh.pdf": "/media/Doclia_AESH_A4.pdf",
        "/preview_new/demo?utm_source=qr": "/demo?utm_source=qr",
        "/preview_new/media/avec-marie-portrait.mp4?v=20261219": "/media/avec-marie-portrait.mp4?v=20261219",
    })
    for old, new in redirects.items():
        headers, _ = get(old, 308)
        assert headers.get("Location") in (new, f"{BASE.scheme}://{BASE.netloc}{new}"), (old, headers.get("Location"))
    _, body = get("/cette-page-n-existe-pas", 404)
    assert b"noindex" in body and b"insights/script.js" not in body
    print(len(redirects), "redirections permanentes, paramètres, anciens PDF et 404 OK")


if __name__ == "__main__":
    check_archive()
    check_preview_solo()
    check_redirects()
