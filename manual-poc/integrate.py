"""Install the verified Quarto output into a freshly rendered Hugo site."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
import json
import os
import re
import shutil


class Links(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.refs = []
        self.switch = None
        self.downloads = []
        self.feed(path.read_text(encoding="utf8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            self.ids.add(a["id"])
        ref = a.get("href" if tag in ("a", "link") else "src")
        if ref:
            self.refs.append(ref)
        if tag == "a" and "hreflang" in a:
            self.switch = ref
        if "download" in a:
            self.downloads.append(ref)


def check_books(site, pages, routes, primer=False):
    documents = {}
    for lang, route in routes.items():
        folder = site / route
        other = "en" if lang == "fr" else "fr"
        search = json.loads((folder / "search.json").read_text(encoding="utf8"))
        indexed = {item["href"].split("#")[0] for item in search}
        for key, (slug, *_) in pages[lang].items():
            name = "index" if key in ("lab-manual", "concept-primers") else slug
            path = folder / (name + ".html")
            doc = documents[path.resolve()] = Links(path)
            if path.name not in indexed:
                raise ValueError(f"Not indexed: {path}")
            peer = "index" if name == "index" else pages[other][key][0]
            if (folder / doc.switch).resolve() != site / routes[other] / (peer + ".html"):
                raise ValueError(f"Incorrect language switch on {path}")
            expected = [f"primer-{lang}.pdf" if primer else f"sage-{lang}.pdf"]
            if (folder / (name + ".pdf")).exists():
                raise ValueError(f"Unexpected chapter PDF for {path}")
            if doc.downloads != expected:
                raise ValueError(f"Missing downloads on {path}")
            for pdf in expected:
                with (folder / pdf).open("rb") as stream:
                    if stream.read(5) != b"%PDF-":
                        raise ValueError(f"Invalid PDF: {pdf}")
    for path, doc in documents.items():
        for ref in doc.refs:
            url = urlsplit(ref)
            if url.scheme or url.netloc or ref == "#":
                continue
            dest = (path.parent / unquote(url.path)).resolve() if url.path else path
            if dest.is_dir():
                dest = dest / "index.html"
            if not dest.is_relative_to(site) or not dest.is_file():
                raise ValueError(f"Broken resource on {path.name}: {ref}")
            if url.fragment and dest in documents and unquote(url.fragment) not in documents[dest].ids:
                raise ValueError(f"Broken anchor on {path.name}: {ref}")


def install(site, public, pages, routes, canonical, previous_routes=None):
    primer = previous_routes is not None
    check_books(site, pages, routes, primer)
    (public / "downloads").mkdir(exist_ok=True)
    for lang, route in routes.items():
        home = public / ("fr" if lang == "fr" else "")
        if primer:
            home = home / ("recherche" if lang == "fr" else "research")
        html = (home / "index.html").read_text(encoding="utf8")
        if not re.search(r'href=["\x27]?[^ >"\x27]*/' + route + r'/["\x27 >]', html):
            raise ValueError(f"Hugo navigation is missing /{route}/")
        shutil.copytree(site / route, public / route, dirs_exist_ok=True)
        if not primer:
            shutil.copy(site / route / f"sage-{lang}.pdf",
                        public / "downloads" / f"sage-lab-manual-{lang}.pdf")
        for key, (slug, title, *_) in pages[lang].items():
            old = public / canonical[lang][slug].strip("/") / "index.html"
            original = old.read_text(encoding="utf8")
            target = public / route
            if key == "lab-manual":
                relative = Path(os.path.relpath(target, old.parent)).as_posix() + "/"
                # The two index routes are aliases. Keep chapter pages and their
                # fragment IDs available for bookmarks and direct references.
                result = (f'<!doctype html><html lang="{lang}"><meta charset="utf-8">'
                          f'<title>{title}</title><link rel="canonical" href="{relative}">'
                          f'<meta http-equiv="refresh" content="0;url={relative}">'
                          f'<a href="{relative}">{title}</a></html>')
            else:
                # Retire generated files left by an earlier incremental build.
                (target / (slug + ".pdf")).unlink(missing_ok=True)
                relative = Path(os.path.relpath(target / (slug + ".html"), old.parent)).as_posix()
                label = "Lire dans le guide du labo" if lang == "fr" else "Read in the Lab Manual"
                if primer:
                    destination = target if key == "concept-primers" else target / (slug + ".html")
                    suffix = "/" if key == "concept-primers" else ""
                    relative = Path(os.path.relpath(destination, old.parent)).as_posix() + suffix
                    label = "Lire dans Pourquoi aidons-nous?" if lang == "fr" else "Read in Why We Help"
                    # Preserve bookmarks from the former combined Quarto edition.
                    former = public / previous_routes[lang] / (slug + ".html")
                    url = Path(os.path.relpath(destination, former.parent)).as_posix() + suffix
                    former.write_text(
                        f'<!doctype html><html lang="{lang}"><meta charset="utf-8">'
                        f'<title>{title}</title><link rel="canonical" href="{url}">'
                        f'<script>location.replace("{url}"+location.search+location.hash)</script>'
                        f'<meta http-equiv="refresh" content="0;url={url}">'
                        f'<a href="{url}">{title}</a></html>', encoding="utf8")
                result, count = re.subn(r'(<main\b[^>]*>)',
                    lambda m: m[1] + f'<p data-pagefind-ignore><a class="underline" href="{relative}">{label} →</a></p>',
                    original, count=1)
                if not count:
                    raise ValueError(f"No main element in {old}")
            old.write_text(result, encoding="utf8")
        print(f"Installed /{route}/ and verified {len(pages[lang])} legacy routes")
