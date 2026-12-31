"""Publish separate bilingual books and retain a combined preview for comparison."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin
from PIL import Image
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / ".tools/manual-poc"
PUBLISH = "--publish" in sys.argv
SPLIT = PUBLISH or "--split-preview" in sys.argv
if SPLIT:
    WORK = WORK / "split"
SITE = WORK / "site"
QUARTO = shutil.which("quarto") or str(Path(os.getenv("LOCALAPPDATA", "")) /
    "Programs/RStudio/resources/app/bin/quarto/bin/quarto.exe")

# Hugo owns the outline. Insert its primer overview before the eight primers.
tree = (ROOT / "layouts/_partials/lab_manual_tree.html").read_text(encoding="utf8")
PARTS = []
for line in tree.splitlines():
    if ' (dict "en"' not in line:
        continue
    labels = dict(re.findall(r'"(en|fr|overview)" "([^"]+)"', line))
    keys = re.findall(r'"([^"]+)"', re.search(r'"keys" \(slice ([^)]+)', line)[1])
    if "overview" in labels:
        keys.insert(0, labels["overview"])
    PARTS.append((labels["en"], labels["fr"], keys))
KEYS = [key for _, _, keys in PARTS for key in keys]
ROUTES = {"en": "manual", "fr": "fr/manuel"}
PRIMER_ROUTES = {"en": "primer", "fr": "fr/precis"}
PRIMER_KEYS = next(group for _, _, group in PARTS if "concept-primers" in group)
IMAGE = "https://www.computerhope.com/issues/pictures/fingers.jpg"


canonical = {lang: {} for lang in ROUTES}


def read_pages(lang):
    pages = {}
    for path in (ROOT / "content" / lang).glob("*.md"):
        source = path.read_text(encoding="utf-8-sig")
        key = re.search(r"^translationKey: (.+)$", source, re.M)
        if key and key[1] in KEYS + ["lab-manual"]:
            _, meta, body = source.split("---\n", 2)
            fields = dict(re.findall(r"^(\w+): (.+)$", meta, re.M))
            for field in ("title", "summary"):
                if fields[field].startswith('"'):
                    fields[field] = json.loads(fields[field])
            prefix = "/fr/" if lang == "fr" else "/"
            canonical[lang][path.stem] = fields.get("url", prefix + path.stem + "/")
            pages[key[1]] = (path.stem, fields["title"], fields["summary"], body.strip())
    if set(pages) != set(KEYS + ["lab-manual"]) or len(KEYS) != len(set(KEYS)) or not PARTS:
        raise ValueError(f"Invalid outline or missing {lang} translations: {set(KEYS)-pages.keys()}")
    return pages


pages = {lang: read_pages(lang) for lang in ROUTES}
BIB = ROOT / "data/references.json"
sources = json.loads(BIB.read_text(encoding="utf8"))
reference_ids = {source["id"] for source in sources}
if len(reference_ids) != len(sources):
    raise ValueError("Duplicate bibliography key")
WORK.mkdir(parents=True, exist_ok=True)
image = ROOT / ".tools/manual-poc/fingers.jpg"
if not PUBLISH and not image.exists():
    subprocess.run(["curl.exe" if os.name == "nt" else "curl", "-fsSL",
                    "--max-time", "30", IMAGE, "-o", str(image)], check=True)


def render(folder, fmt, file="."):
    # Parallel Quarto processes can lock the shared Sass database on Pages.
    env = os.environ.copy()
    if sys.platform.startswith("linux"):
        env["XDG_CACHE_HOME"] = str(folder.parent / f".cache-{folder.name}")
    subprocess.run([QUARTO, "render", file, "--to", fmt],
                   cwd=folder, check=True, env=env)


def prepare(lang, primer):
    routes = PRIMER_ROUTES if primer else ROUTES
    route = routes[lang]
    fr = lang == "fr"
    other = "en" if fr else "fr"
    home = "https://labosage.com/" + ("fr/" if fr else "")
    lab = "Labo SAGE" if fr else "SAGE Lab"
    chapters = pages[lang]
    entry = "concept-primers" if primer else "lab-manual"
    _, title, _, landing = chapters[entry]
    if primer:
        title = "Pourquoi aidons-nous?" if fr else "Why We Help"
        landing = (HERE / f"primer-{lang}.md").read_text(encoding="utf8").strip()
        outline = [(None, None, [key for key in PRIMER_KEYS if key != entry])]
    else:
        landing = landing.split("{{< lab_manual")[0].strip()
        outline = [part for part in PARTS if not SPLIT or "concept-primers" not in part[2]]
    keys = [key for _, _, group in outline for key in group]
    stem = ("primer-" if primer else "sage-") + lang
    book = WORK / (("primer-" if primer else "full-") + lang)
    output = SITE / route
    for folder in (book, output):
        folder.mkdir(parents=True, exist_ok=True)
        if not PUBLISH and not primer:
            shutil.copy(image, folder)
    shutil.copy(ROOT / "static/logo.svg", book)
    shutil.copy(ROOT / "static/reading-links.js", book)
    shutil.copy(HERE / "sage.css", book)
    shutil.copy(HERE / "apa.csl", book)
    shutil.copy(BIB, book)
    diagram = f"student-project-decision-tree-{lang}"
    shutil.copy(HERE / "spacing.typ", book)
    if not primer:
        shutil.copy(ROOT / f"static/downloads/{diagram}.svg", book)
        with Image.open(ROOT / "assets/media/psychological-safety.webp") as img:
            img.save(book / "safety.png")
        shutil.copy(ROOT / f"static/downloads/{diagram}.pdf", output)
    parts = ""
    for en_name, fr_name, group in outline:
        name = fr_name if fr else en_name
        if name:
            parts += f"    - part: {name}\n      chapters:\n"
        indent = "        " if name else "    "
        for key in group:
            parts += f"{indent}- {chapters[key][0]}.qmd\n"

    (book / "_brand.yml").write_text("""color:
  primary: "#303030"
logo:
  medium: logo.svg
""", encoding="utf8")
    style = """    mainfont: Libertinus Serif
    papersize: a4
    fontsize: 11.5pt
    include-before-body: spacing.typ"""
    (book / "_quarto.yml").write_text(f"""project:
  type: book
  resources: [reading-links.js]
lang: {lang}
bibliography: references.json
csl: apa.csl
link-citations: true
book:
  title: {title}
  author: {lab}
  output-file: {stem}
  search: true
  sidebar:
    logo: logo.svg
    collapse-level: 1
  chapters:
    - index.qmd
{parts}    - references.qmd
number-sections: false
format:
  html:
    include-in-header:
      text: '<script defer src="reading-links.js"></script>'
    grid:
      body-width: 880px
    theme:
      light: cosmo
      dark: darkly
    css: sage.css
    toc: true
    toc-depth: 2
  typst:
    citeproc: true
    toc: true
{style}
""", encoding="utf8")

    def actions(counterpart):
        switch = "English" if fr else "Français"
        full = "Guide complet (PDF)" if fr else "Complete manual (PDF)"
        if primer:
            full = "Précis complet (PDF)" if fr else "Complete primer (PDF)"
        prefix = posixpath.relpath(routes[other], route) + "/"
        links = [f'<a href="{home}">← {lab}</a>',
                 f'<a hreflang="{other}" href="{prefix}{counterpart}.html">{switch}</a>']
        links.append(f'<a download href="{stem}.pdf">{full}</a>')
        return '\n\n~~~{=html}\n<nav class="actions">' + "".join(links) + '</nav>\n~~~\n\n'

    selected = {chapters[k][0] for k in keys}
    targets = {canonical[lang][name]: name for name in selected}

    def citation(match):
        key, narrative = match.groups()
        if key not in reference_ids:
            raise ValueError(f"Unknown reference {key} in {slug}")
        return f"@{key}" if narrative else f"[@{key}]"

    def expand(text):
        # Keep the external keyboard illustration at its source on the public
        # site. Print the descriptive link like the original Hugo PDF.
        if PUBLISH and IMAGE in text:
            def keyboard(match):
                alt = match[1]
                link = f"[{alt}]({IMAGE})"
                return (f'::: {{.content-visible when-format="html"}}\n\n{match[0]}\n\n:::\n\n'
                        f'::: {{.content-visible when-format="typst"}}\n\n{link}\n\n:::')
            text = re.sub(r'\[!\[([^\]]+)\]\(' + re.escape(IMAGE) + r'\)\]\(' +
                          re.escape(IMAGE) + r'\)', keyboard, text)
        def shortcode(m):
            kind, attrs, inner = m.groups()
            a = dict(re.findall(r'(\w+)="([^"]*)"', attrs))
            if kind == "reading_step":
                href = a.get("url") or "../" + a["page"].removesuffix(".md").removesuffix("/_index") + "/"
                label = a["label"]
                checkbox = f'<label><input type="checkbox"> {label}</label>'
                printed = f"☐ **{label}**"
                lead = (
                    f'::: {{.content-visible when-format="html"}}\n\n{checkbox}\n\n:::\n\n'
                    f'::: {{.content-visible when-format="typst"}}\n\n{printed}\n\n:::')
                return f"{lead}\n\n[{a['title']}]({href})\n\n{inner.strip()}"
            if kind == "psychological_safety":
                return f"![{a['alt']}](safety.png)\n\n{inner.strip()}"
            dest = "https://labosage.com/downloads/" + diagram
            return (f"[{a['open']}]({dest}.svg) · [{a['pdf']}]({dest}.pdf){{target=\"_blank\"}}\n\n"
                    f"[![{a['alt']}]({diagram}.svg)]({dest}.svg)\n\n{a['caption']}")
        text = re.sub(r'{{< (reading_step|psychological_safety) (.*?) >}}(.*?){{< /\1 >}}',
                      shortcode, text, flags=re.S)
        text = re.sub(r'{{< (student_project_tree) (.*?) >}}()', shortcode, text)
        text = re.sub(r'{{< relref "([^"]+?)\.md" >}}',
                      lambda m: "../" + m[1].removesuffix("/_index") + "/", text)
        text = re.sub(r"{{< cite ([a-z0-9]+)( narrative)? >}}", citation, text)
        if "{{" in text:
            raise ValueError(f"Unhandled shortcode in {slug}")

        def link(m):
            url = urljoin(home + slug + "/", m[1])
            path, _, anchor = url.removeprefix("https://labosage.com").partition("#")
            if path in targets:
                return "](#" + (anchor or "sec-" + targets[path]) + ")"
            if path == canonical[lang][chapters[entry][0]]:
                return "](#sec-manual)"
            return "](" + url + ")"
        return re.sub(r'\]\(((?:\.\./|/|https://labosage\.com/)[^)]*)\)', link, text)

    slug = chapters[entry][0]
    index = f"# {title} {{#sec-manual .unnumbered}}\n\n{expand(landing)}"
    if SPLIT and not primer:
        philosophy = chapters["lab-philosophy"][0]
        start = (f"Pour commencer le guide, découvrez notre [philosophie du laboratoire](#sec-{philosophy})."
                 if fr else f"Ready to begin? Read [Lab Philosophy](#sec-{philosophy}) to see how we work together.")
        index += f"\n\n{start}\n\n"
        note = ("Pour découvrir les idées au cœur de nos recherches, lisez notre précis [*Pourquoi aidons-nous?*]"
                if fr else "To explore the ideas behind our research, read our primer [*Why We Help*]")
        relative = posixpath.relpath(PRIMER_ROUTES[lang], route)
        index += (f'::: {{.content-visible when-format="html"}}\n\n{note}({relative}/){{target="_blank" rel="noopener"}}.\n\n:::\n\n'
                  f'::: {{.content-visible when-format="typst"}}\n\n{note}(https://labosage.com/{PRIMER_ROUTES[lang]}/).\n\n:::\n')
    index += actions("index")
    (book / "index.qmd").write_text(index, encoding="utf8")
    heading = "Références" if fr else "References"
    (book / "references.qmd").write_text(
        f"# {heading} {{.unnumbered}}\n" + actions("references") +
        "~~~{=typst}\n#set par(justify: false, hanging-indent: 1.5em, spacing: 1.3em)\n~~~\n\n"
        "::: {#refs}\n:::\n",
        encoding="utf8")
    for key in keys:
        slug, heading, _, body = chapters[key]
        if not PUBLISH:
            body = body.replace("](" + IMAGE + ")]", "](fingers.jpg)]")

        (book / f"{slug}.qmd").write_text("# " + heading + " {#sec-" + slug + "}" + actions(pages[other][key][0])
                                          + expand(body), encoding="utf8")
        # Clear old chapter exports in an existing local preview.
        (output / (slug + ".pdf")).unlink(missing_ok=True)

    return book, output, stem


def build(lang, primer=False):
    book, output, stem = prepare(lang, primer)
    print("Rendering", lang, flush=True)
    render(book, "typst")
    shutil.copy(book / f"_book/{stem}.pdf", output)
    if not primer:
        # Printed diagram links must work away from the preview server.
        project = book / (pages[lang]["choosing-student-project"][0] + ".qmd")
        project.write_text(project.read_text(encoding="utf8").replace(
            "https://labosage.com/downloads/student-project-", "student-project-"), encoding="utf8")
    render(book, "html")
    shutil.copytree(book / "_book", output, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.pdf"))
    print("Done", lang, flush=True)


def render_books():
    with ThreadPoolExecutor(max_workers=2) as pool:
        if SPLIT:
            list(pool.map(lambda lang: build(lang, primer=True), ROUTES))
        list(pool.map(build, ROUTES))
    (SITE / "full-build.txt").write_text("\n".join(KEYS), encoding="utf8")


if __name__ == "__main__":
    if PUBLISH:
        from integrate import install, update_links
        # A clean build prevents stale previews or removed chapters from shipping.
        with tempfile.TemporaryDirectory(dir=WORK) as temp:
            WORK = Path(temp)
            SITE = WORK / "site"
            render_books()
            redirects = {}
            for primer, routes in [(False, ROUTES), (True, PRIMER_ROUTES)]:
                section = {
                    lang: {k: v for k, v in chapters.items() if (k in PRIMER_KEYS) == primer}
                    for lang, chapters in pages.items()
                }
                install(SITE, ROOT / "public", section, routes, canonical, redirects,
                        previous_routes=ROUTES if primer else None)
            update_links(ROOT / "public", redirects)
    else:
        render_books()
