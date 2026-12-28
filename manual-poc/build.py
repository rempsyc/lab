"""Build two isolated Quarto books from the existing Hugo pages."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin
from PIL import Image
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
WORK = ROOT / ".tools/manual-poc"
SITE = WORK / "site"
PUBLISH = "--publish" in sys.argv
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
WORK.mkdir(parents=True, exist_ok=True)
image = WORK / "fingers.jpg"
if not PUBLISH and not image.exists():
    subprocess.run(["curl.exe" if os.name == "nt" else "curl", "-fsSL",
                    "--max-time", "30", IMAGE, "-o", str(image)], check=True)


def render(folder, fmt, file="."):
    subprocess.run([QUARTO, "render", file, "--to", fmt],
                   cwd=folder, check=True)


def prepare(lang):
    route = ROUTES[lang]
    fr = lang == "fr"
    other = "en" if fr else "fr"
    home = "https://labosage.com/" + ("fr/" if fr else "")
    lab = "Labo SAGE" if fr else "SAGE Lab"
    chapters = pages[lang]
    _, title, intro, _ = chapters["lab-manual"]
    book = WORK / ("full-" + lang)
    single = WORK / ("full-" + lang + "-single")
    output = SITE / route
    for folder in (book, single, output):
        folder.mkdir(parents=True, exist_ok=True)
        if not PUBLISH:
            shutil.copy(image, folder)
    shutil.copy(ROOT / "static/logo.svg", book)
    shutil.copy(HERE / "sage.css", book)
    diagram = f"student-project-decision-tree-{lang}"
    for folder in (book, single):
        shutil.copy(HERE / "spacing.typ", folder)
        shutil.copy(ROOT / f"static/downloads/{diagram}.svg", folder)
        with Image.open(ROOT / "assets/media/psychological-safety.webp") as img:
            img.save(folder / "safety.png")
    shutil.copy(ROOT / f"static/downloads/{diagram}.pdf", output)
    parts = ""
    index = f"# {title} {{.unnumbered}}\n\n{intro}\n\n"
    for en_name, fr_name, keys in PARTS:
        name = fr_name if fr else en_name
        parts += f"    - part: {name}\n      chapters:\n"
        index += f"## {name}\n\n"
        for key in keys:
            slug, heading, summary, _ = chapters[key]
            parts += f"        - {slug}.qmd\n"
            index += f"**[{heading}](#sec-{slug})**\n\n"
            if summary.casefold() != heading.casefold():
                index += summary + "\n\n"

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
lang: {lang}
book:
  title: {title}
  author: {lab}
  output-file: sage-{lang}
  search: true
  sidebar:
    logo: logo.svg
    collapse-level: 1
  chapters:
    - index.qmd
{parts}
number-sections: false
format:
  html:
    grid:
      body-width: 880px
    theme:
      light: cosmo
      dark: darkly
    css: sage.css
    toc: true
    toc-depth: 2
  typst:
    toc: true
{style}
""", encoding="utf8")

    def actions(slug, counterpart):
        switch = "English" if fr else "Français"
        full = "Guide complet (PDF)" if fr else "Complete manual (PDF)"
        label = "Ce chapitre (PDF)" if fr else "This chapter (PDF)"
        prefix = "../../manual/" if fr else "../fr/manuel/"
        links = [f'<a href="{home}">← {lab}</a>',
                 f'<a hreflang="{other}" href="{prefix}{counterpart}.html">{switch}</a>']
        if slug != "index":
            links.append(f'<a download href="{slug}.pdf">{label}</a>')
        links.append(f'<a download href="sage-{lang}.pdf">{full}</a>')
        return '\n\n~~~{=html}\n<nav class="actions">' + "".join(links) + '</nav>\n~~~\n\n'

    selected = {chapters[k][0] for k in KEYS}
    targets = {canonical[lang][name]: name for name in selected}

    def expand(text, standalone):
        # Keep the external keyboard illustration at its source on the public
        # site. Print the descriptive link like the original Hugo PDF.
        if PUBLISH and IMAGE in text:
            def keyboard(match):
                alt = match[1]
                link = f"[{alt}]({IMAGE})"
                if standalone:
                    return link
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
                lead = printed if standalone else (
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
        if "{{" in text:
            raise ValueError(f"Unhandled shortcode in {slug}")

        def link(m):
            url = urljoin(home + slug + "/", m[1])
            path, _, anchor = url.removeprefix("https://labosage.com").partition("#")
            if not standalone and path in targets:
                return "](#" + (anchor or "sec-" + targets[path]) + ")"
            if not standalone and path == canonical[lang][chapters["lab-manual"][0]]:
                return "](#sec-manual)"
            return "](" + url + ")"
        return re.sub(r'\]\(((?:\.\./|/|https://labosage\.com/)[^)]*)\)', link, text)

    slug, _, _, landing = chapters["lab-manual"]
    index = index.replace(intro, expand(landing.split("{{< lab_manual")[0].strip(), False))
    index = index.replace("{.unnumbered}", "{#sec-manual .unnumbered}")
    (book / "index.qmd").write_text(index.replace("\n\n", actions("index", "index"), 1), encoding="utf8")
    for key in KEYS:
        slug, heading, _, body = chapters[key]
        if not PUBLISH:
            body = body.replace("](" + IMAGE + ")]", "](fingers.jpg)]")

        (book / f"{slug}.qmd").write_text("# " + heading + " {#sec-" + slug + "}" + actions(slug, pages[other][key][0])
                                          + expand(body, False), encoding="utf8")
        (single / f"{slug}.qmd").write_text(f"""---
title: {json.dumps(heading, ensure_ascii=False)}
lang: {lang}
format:
  typst:
{style}
---

[{lab}](https://labosage.com{canonical[lang][slug]})

{expand(body, True)}
""", encoding="utf8")

    return book, single, output, selected


def build(lang):
    book, single, output, selected = prepare(lang)
    print("Rendering", lang, flush=True)
    render(book, "typst")
    shutil.copy(book / f"_book/sage-{lang}.pdf", output)
    # Printed diagram links must work away from the preview server.
    project = book / (pages[lang]["choosing-student-project"][0] + ".qmd")
    project.write_text(project.read_text(encoding="utf8").replace(
        "https://labosage.com/downloads/student-project-", "student-project-"), encoding="utf8")
    render(book, "html")
    shutil.copytree(book / "_book", output, dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.pdf"))
    print("HTML ready", lang, flush=True)
    (single / "_quarto.yml").write_text("project:\n  type: default\n  render:\n" +
        "".join(f"    - {slug}.qmd\n" for slug in sorted(selected)), encoding="utf8")
    render(single, "typst")
    for slug in sorted(selected):
        shutil.copy(single / f"{slug}.pdf", output)
    print("Done", lang, flush=True)


def render_books():
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(build, ROUTES))
    (SITE / "full-build.txt").write_text("\n".join(KEYS), encoding="utf8")


if __name__ == "__main__":
    if PUBLISH:
        from integrate import install
        # A clean build prevents stale previews or removed chapters from shipping.
        with tempfile.TemporaryDirectory(dir=WORK) as temp:
            WORK = Path(temp)
            SITE = WORK / "site"
            render_books()
            install(SITE, ROOT / "public", pages, ROUTES, canonical)
    else:
        render_books()
