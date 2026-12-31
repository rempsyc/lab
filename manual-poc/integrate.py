"""Install the verified Quarto output into a freshly rendered Hugo site."""
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit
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
        self.citations = set()
        self.feed(path.read_text(encoding="utf8"))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.citations.update(a.get("data-cites", "").split())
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
        cited = set()
        for key, (slug, *_) in {**pages[lang], "references": ("references",)}.items():
            name = "index" if key in ("lab-manual", "concept-primers") else slug
            path = folder / (name + ".html")
            doc = documents[path.resolve()] = Links(path)
            cited.update(doc.citations)
            if path.name not in indexed:
                raise ValueError(f"Not indexed: {path}")
            peer = name if name in ("index", "references") else pages[other][key][0]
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
        refs = documents[(folder / "references.html").resolve()]
        entries = {anchor[4:] for anchor in refs.ids if anchor.startswith("ref-")}
        if not cited or cited != entries:
            raise ValueError(f"Bibliography mismatch in {route}: {cited ^ entries}")
        print(f"Verified {len(entries)} references in {route}")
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


def preserve_headings(old, destination):
    """Keep bookmarks where Hugo and Quarto slugify the same heading differently."""
    def normalized(value):
        return re.sub(r"^\d+-", "", re.sub("-+", "-", value.replace(".", "")).strip("-"))

    original = old.read_text(encoding="utf8")
    html = destination.read_text(encoding="utf8")
    sections = re.findall(r'<section id="([^"]+)"', html)
    result = html
    for anchor in re.findall(r'<h[2-6] id=["\x27]?([^"\x27 >]+)', original):
        if f'id="{anchor}"' in html:
            continue
        matches = [s for s in sections if normalized(s) == normalized(anchor)]
        if len(matches) == 1:
            marker = f'<section id="{matches[0]}"'
            pos = result.index(">", result.index(marker)) + 1
            result = result[:pos] + f'<span id="{escape(anchor)}"></span>' + result[pos:]
    if result != html:
        destination.write_text(result, encoding="utf8")


def install(site, public, pages, routes, canonical, redirects, previous_routes=None):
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
        refs = public / route / "references.html"
        refs.write_text(refs.read_text(encoding="utf8").replace(
            '<main ', '<main data-pagefind-body ', 1), encoding="utf8")
        if not primer:
            shutil.copy(site / route / f"sage-{lang}.pdf",
                        public / "downloads" / f"sage-lab-manual-{lang}.pdf")
        for key, (slug, title, *_) in pages[lang].items():
            old = public / canonical[lang][slug].strip("/") / "index.html"
            target = public / route
            overview = key in ("lab-manual", "concept-primers")
            destination = target if overview else target / (slug + ".html")
            document = target / "index.html" if overview else destination
            if not document.is_file():
                raise ValueError(f"Missing redirect destination: {destination}")
            # The Hugo site uses opt-in Pagefind indexing. Index the book text
            # at its new address, leaving sidebars and navigation out.
            html = document.read_text(encoding="utf8")
            if '<main ' not in html:
                raise ValueError(f"No main content in {document}")
            document.write_text(html.replace('<main ', '<main data-pagefind-body ', 1)
                                .replace('<nav class="actions"', '<nav data-pagefind-ignore class="actions"'),
                                encoding="utf8")
            (target / (slug + ".pdf")).unlink(missing_ok=True)
            if not overview:
                preserve_headings(old, destination)
            sources = [old]
            if primer:
                sources.append(public / previous_routes[lang] / (slug + ".html"))
            for source in sources:
                path = "/" + source.relative_to(public).as_posix().removesuffix("index.html")
                redirects[path] = "/" + destination.relative_to(public).as_posix() + ("/" if overview else "")
                url = Path(os.path.relpath(destination, source.parent)).as_posix() + ("/" if overview else "")
                source.write_text(
                    f'<!doctype html><html lang="{lang}"><meta charset="utf-8">'
                    f'<title>{escape(title)}</title><link rel="canonical" href="{url}">'
                    f'<script>location.replace("{url}"+location.search+location.hash)</script>'
                    f'<meta http-equiv="refresh" content="0;url={url}">'
                    f'<a href="{url}">{escape(title)}</a></html>', encoding="utf8")
        print(f"Installed /{route}/ and verified {len(pages[lang])} legacy routes")


def update_links(public, redirects):
    """Point Hugo's generated and authored links directly at the books."""
    anchor = re.compile(r'(<a\b[^>]*?\shref\s*=\s*["\x27]?)([^"\'\s>]+)', re.I)
    for file in public.rglob("*.html"):
        path = "/" + file.relative_to(public).as_posix().removesuffix("index.html")
        if path in redirects:
            continue
        html = file.read_text(encoding="utf8")

        def replace(match):
            href = match[2]
            if href.startswith(("#", "mailto:", "tel:")):
                return match[0]
            url = urlsplit(urljoin("https://labosage.com" + path, href))
            if url.hostname not in ("labosage.com", "www.labosage.com"):
                return match[0]
            old = url.path.removesuffix("index.html")
            target = redirects.get(old) or redirects.get(old + "/")
            if not target:
                return match[0]
            return match[1] + url._replace(scheme="", netloc="", path=target).geturl()

        result = anchor.sub(replace, html)
        if result != html:
            file.write_text(result, encoding="utf8")
