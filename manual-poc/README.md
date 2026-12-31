# SAGE Lab manual in Quarto

## Citing a source

The manual and primer share [one CSL JSON library](../data/references.json) in English and French. Add a record once, with a stable lowercase alphanumeric ID. Reuse the same ID in each translation. Keep practical links such as forms, software documentation, and university regulations inline.

- Use `{{< cite dunlosky2013 >}}` for a parenthetical citation.
- Use `{{< cite dunlosky2013 narrative >}}` when the authors are the subject of the sentence.

The [Hugo shortcode](../layouts/shortcodes/cite.html) provides a simple preview. The Quarto build translates those two forms to `[@dunlosky2013]` and `@dunlosky2013`. Citeproc generates an unnumbered References chapter in each book from the sources cited there. HTML and Typst use the same [APA 7 style](https://github.com/citation-style-language/styles/blob/master/apa.csl), vendored as `apa.csl` under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). Author credits are in the style file. Rendering requires no metadata downloads.

The build rejects duplicate and unknown keys, and checks that citations resolve to the book’s bibliography. After editing, check both language versions and the PDF. The standalone Hugo publication records under `content/*/publications/` continue to supply their own BibTeX downloads.

## Try it on Windows

From PowerShell in the repository, run the following commands.

~~~powershell
Set-Location C:\github\lab
.\manual-poc\preview.ps1
~~~

Open [Lab Manual](http://127.0.0.1:8765/manual/) or [Guide du labo](http://127.0.0.1:8765/fr/manuel/). Stop a foreground preview with Ctrl+C. Use `.\manual-poc\preview.ps1 -Rebuild` after editing Markdown or the generator. This is a static preview. The initial background server can keep serving while you rebuild with the Python command below. Use -Port 8766 to run a second instance.

~~~powershell
$deps = "$env:USERPROFILE\.cache\codex-runtimes\codex-primary-runtime\dependencies"
& "$deps\python\python.exe" manual-poc/build.py
$env:NODE_PATH = "$deps\node\node_modules"
node manual-poc/smoke.cjs
~~~

The launcher uses the existing Codex Python runtime or python on PATH. The build uses Python 3.10+, Pillow (for converting the safety diagram), curl, Quarto on PATH or the per-user RStudio bundle, and its Typst engine. Tested with Python 3.12, Quarto 1.11.9 and Typst 0.15.1. No admin rights, TeX, R packages or installs were needed. On another machine use a comparable Quarto version and Python. The smoke test alone requires Node, Playwright and installed Chrome. On a fresh machine allow network access for Typst packages and the Computer Hope keyboard diagram. The latter is cached locally for HTML and print. The combined build leaves the keyboard image at its original URL and uses a descriptive link in print.

## Preview the published book structure

Run `./manual-poc/preview.ps1 -SplitPreview -Rebuild` to preview the published structure. Port 8769 serves the shorter [English manual](http://127.0.0.1:8769/manual/) and [French manual](http://127.0.0.1:8769/fr/manuel/), plus [Why We Help](http://127.0.0.1:8769/primer/) and [Pourquoi aidons-nous?](http://127.0.0.1:8769/fr/precis/). Run `node manual-poc/smoke.cjs --split-preview` to check these four editions.

The production build separates the 18 practical chapters from the eight primer chapters. The primer opens with primer-en.md or primer-fr.md and has its own sidebar, search and PDF. The former /concepts/ and /fr/concepts/ indexes redirect to their respective primer homepages. The default local preview on port 8765 retains the earlier combined structure for comparison.

## Editing the manual

The welcome pages use the introductory paragraphs in content/en/lab-manual.md and content/fr/guide-labo.md. The Hugo fallback still renders its index below those paragraphs. Quarto provides chapter navigation in the sidebar.

Edit only content/en and content/fr for page text. The generator reads title, summary, URL and body, resolves all 26 chapter pairs and both primer overviews, then generates disposable projects and outputs under .tools/manual-poc. The generator reads the seven groups directly from the Hugo partial. Keep its dictionary syntax and one group per line. Related links do not create extra chapters. Add both translations before adding a key. Update the expected chapter count in smoke.cjs and review both builds. Quarto receives one project per locale, sharing one template, brand and stylesheet. The switcher uses the counterpart slug and returns to the same chapter, without retaining scroll position. Included links use section IDs. Other links go to the corresponding live Hugo pages. The adapter handles the current single-line front matter, relative links, relref, reading_step, psychological_safety and student_project_tree. Unknown shortcode syntax fails the build. Use a YAML parser before adding multiline metadata. The checkboxes reset on reload as on the source page.

## Publishing with Hugo

Pages builds Hugo, installs the Quarto books, runs the combined browser test and indexes the site with Pagefind before uploading one artifact. The menus lead to /manual/ and /fr/manuel/. The manual welcome pages and Research pages link to /primer/ and /fr/precis/. Former Quarto primer URLs under the manual redirect to the primer with the original fragments. The adapter replaces the generated /lab-manual/ and /fr/guide-labo/ indexes with redirects. The build replaces individual Hugo pages with automatic redirects to their matching chapters. JavaScript preserves query strings and fragments, with a meta refresh and a plain link as fallbacks. The generated site links directly to the new destinations, including links from Hugo templates. Both old manual PDF paths serve the shorter manuals. The Hugo-only preview falls back to the original indexes.

To reproduce the release locally use Go, Hugo Extended, Node, pnpm, Quarto and Python with Pillow as pinned in package.json and .github/workflows/build.yml. Start with a clean checkout.

~~~sh
pnpm install --frozen-lockfile
hugo --minify --baseURL https://labosage.com/
python manual-poc/build.py --publish
pnpm run pagefind
python manual-poc/serve.py public 8765
~~~

In another terminal run node manual-poc/smoke.cjs --integrated with Chrome installed. Set MANUAL_ORIGIN if using another port. Rerun Hugo before each integrated build. The standalone book preview is faster for chapter edits.

The shared spacing.typ sets type size and spacing for all PDFs. Check print pagination, tables and diagram readability after template changes. For the old Playwright export see [legacy instructions](../scripts/MANUAL-PDF.md). To roll back, revert the integration and rerun Pages.

## Source inventory

The following inventory lists the 26 pairs by topic. The preview retains the seven original Hugo groups, with separate groups for interns, graduate applicants and postdocs. It includes the [English](../content/en/concepts.md) and [French](../content/fr/concepts.md) reading guides before the primers.

### Lab life and expectations

- [lab-philosophy](../content/en/lab-philosophy.md) · [philosophie-labo](../content/fr/philosophie-labo.md)
- [supervision-capacity](../content/en/supervision-capacity.md) · [capacite-encadrement](../content/fr/capacite-encadrement.md)
- [community](../content/en/community.md) · [communaute](../content/fr/communaute.md)

### Undergraduate studies

- [hidden-curriculum](../content/en/hidden-curriculum.md) · [curriculum-cache](../content/fr/curriculum-cache.md)
- [planning-university-workload](../content/en/planning-university-workload.md) · [planifier-charge-travail](../content/fr/planifier-charge-travail.md)
- [research-experience-access](../content/en/research-experience-access.md) · [acces-experience-recherche](../content/fr/acces-experience-recherche.md)
- [choosing-student-project](../content/en/choosing-student-project.md) · [choisir-projet-etudiant](../content/fr/choisir-projet-etudiant.md)
- [preparing-graduate-applications](../content/en/preparing-graduate-applications.md) · [preparer-candidature-doctorat](../content/fr/preparer-candidature-doctorat.md)
- [recommendation-letters](../content/en/recommendation-letters.md) · [lettres-recommandation](../content/fr/lettres-recommandation.md)

### Internships, graduate studies and visiting positions

- [research-internships](../content/en/research-internships.md) · [stages-de-recherche](../content/fr/stages-de-recherche.md)
- [psyd-applicants](../content/en/psyd-applicants.md) · [candidatures-dpsy](../content/fr/candidatures-dpsy.md)
- [applicant-funding](../content/en/applicant-funding.md) · [financement-candidatures](../content/fr/financement-candidatures.md)
- [postdoc-applicants](../content/en/postdoc-applicants.md) · [candidatures-postdoc](../content/fr/candidatures-postdoc.md)

### Working in the lab

- [ra-onboarding](../content/en/ra-onboarding.md) · [accueil-auxiliaires](../content/fr/accueil-auxiliaires.md)
- [research-skills](../content/en/research-skills.md) · [competences-recherche](../content/fr/competences-recherche.md)
- [power-user](../content/en/power-user.md) · [devenir-un-power-user](../content/fr/devenir-un-power-user.md)
- [keyboard-shortcuts](../content/en/keyboard-shortcuts.md) · [raccourcis-clavier](../content/fr/raccourcis-clavier.md)
- [ai-policy](../content/en/ai-policy.md) · [politique-ia](../content/fr/politique-ia.md)

### Concept primers

- [well-being-and-prosociality](../content/en/well-being-and-prosociality.md) · [bien-etre-et-prosocialite](../content/fr/bien-etre-et-prosocialite.md)
- [prosocial-behavior](../content/en/prosocial-behavior.md) · [comportement-prosocial](../content/fr/comportement-prosocial.md)
- [measuring-prosocial-behavior](../content/en/measuring-prosocial-behavior.md) · [mesurer-comportement-prosocial](../content/fr/mesurer-comportement-prosocial.md)
- [persons-and-situations](../content/en/persons-and-situations.md) · [personnes-et-situations](../content/fr/personnes-et-situations.md)
- [empathy-and-compassion](../content/en/empathy-and-compassion.md) · [empathie-et-compassion](../content/fr/empathie-et-compassion.md)
- [altruism](../content/en/altruism.md) · [altruisme](../content/fr/altruisme.md)
- [intention-to-action](../content/en/intention-to-action.md) · [intention-et-action](../content/fr/intention-et-action.md)
- [robust-prosociality](../content/en/robust-prosociality.md) · [prosocialite-robuste](../content/fr/prosocialite-robuste.md)
