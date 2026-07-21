# Sai Sudharshan Ravi CV

This repository contains a self-contained CV website for GitHub Pages. It uses
plain HTML and CSS, so there are no local package installs or build steps.

## Project layout

- `public/index.html` - landing page with paper and CV options
- `public/cv.html` - the CV website
- `public/assets/styles.css` - responsive styling
- `public/assets/ECOS_draft_template_followed.pdf` - full paper PDF
- `public/assets/Sai_Sudharshan_Ravi_CV.pdf` - downloadable CV PDF
- `public/assets/headshot_final.png` - profile image
- `scripts/generate_consulting_cv_pdf.py` - regenerates the consulting-focused CV PDF
- `public/assets/*-logo.*` - affiliation and experience logos
- `public/assets/favicon.svg` - browser icon
- `.github/workflows/pages.yml` - GitHub Pages deployment workflow

## Preview locally

Open `public/index.html` in a browser. Because the site is static and all assets
use relative paths, no local server is required.

## Deploy on GitHub Pages

1. Create a GitHub repository named `sai_cv`.
2. Push this repository to GitHub.
3. In GitHub, open **Settings > Pages** and set the source to **GitHub Actions**.
4. Wait for the `Deploy CV to GitHub Pages` workflow to finish.

Expected public URL:

`https://sai-ravi-epfl.github.io/sai_cv/`

The workflow publishes the contents of `public/`.

## Updating the CV

Edit the text in `public/index.html`. Replace the PDF or portrait in
`public/assets/` while keeping the same filenames, or update the matching links
in `index.html`.

To regenerate the consulting-focused PDF:

```sh
python3 scripts/generate_consulting_cv_pdf.py
```

## QR code

`public/assets/qr-code-assumed-site-url.png` and
`public/assets/qr-code-url.txt` target the expected GitHub Pages URL. Regenerate
them after deployment if the published URL differs.
