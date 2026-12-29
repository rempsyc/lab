# Manual PDF maintenance

The [Quarto build](../manual-poc/README.md) produces one complete PDF per language,
including the primers. Both legacy download paths remain available. Run
`pnpm run build` for the combined site.

## Optional legacy Hugo export

The printable English and French manuals are generated from Hugo's rendered pages,
including shortcodes and images. The order and membership come from
`layouts/_partials/lab_manual_tree.html`, shared with the live manual and site index.
Add new manual sections there; do not maintain a separate PDF chapter list.

One-time setup: `pnpm install` and `pnpm exec playwright install chromium`.
After a fresh standalone Hugo
build, `pnpm run manual:pdf` regenerates only the PDFs. Outputs are
`public/downloads/sage-lab-manual-en.pdf` and `sage-lab-manual-fr.pdf`.
Generated PDFs are deployment artifacts, not source files to commit.

Run this export before the Quarto adapter replaces the generated Hugo indexes.
Check pagination after changing print styles, adding a new shortcode, or adding
unusually wide tables. Local preview alone does not regenerate PDFs; run the build
before reviewing PDF downloads. Keep the original page URLs stable: online links
and the manual remain the authoritative current version.
