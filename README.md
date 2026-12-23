# Fatemeh Emamdadi Taromi — Portfolio

Independent, static multilingual portfolio for Fatemeh Emamdadi Taromi.

## Professional profile and accuracy

The published CV documents a BEng in Mechanical Engineering (2021–2025), experience in building-services gas-system design and electrical panel layout, and introductory CNC milling training in progress. It does **not** document professional CNC employment or a completed CNC qualification. The portfolio therefore presents CNC as training, not as established shop-floor employment. It does not claim machine models, additional controllers, G-code/M-code work, machine setup, metrology equipment or production results without evidence.

Novingity is referenced only as an external technical publication/collaboration outlet.

## Languages

English, Persian, German, French, Dutch, Polish, Spanish, Italian, Romanian, Serbian Latin and Serbian Cyrillic.

## Design and accessibility

- Responsive technical-editorial visual system with restrained industrial accents.
- Compact, single-column language selector (maximum 152px), positioned to remain visible in RTL and LTR layouts.
- Keyboard-operable navigation, visible focus, semantic landmarks and reduced-motion support.
- Static HTML/CSS/JS; no runtime framework or third-party runtime requests.
- Persian content uses RTL layout.

## Build and validation

The source package is stored in `source/chunks/` as nine Base64 parts. The workflow reassembles the archive, checks its SHA-256 digest, extracts the source, builds against the current static release and runs Playwright/Chromium validation.

```bash
cat source/chunks/*.b64 | tr -d '\r\n' | base64 --decode > /tmp/fatemeh-source.tar.xz
echo "8455cc14a5e2fc37fa96da11e63f15575bb44bb7b82799c82a2f9941adcf9b03  /tmp/fatemeh-source.tar.xz" | sha256sum --check -
tar -xJf /tmp/fatemeh-source.tar.xz
python -m pip install -r requirements.txt
python -m playwright install chromium
unzip -q release/fatemeh_site_dist_current.zip -d /tmp/fatemeh-legacy
python scripts/build.py --legacy-dir /tmp/fatemeh-legacy
python scripts/validate.py
```

## Content status

Homepage and shared interface copy have been rewritten in all 11 languages. The 55 existing localized technical-article bodies are preserved pending a separate technical/editorial review; they are not presented as evidence of practical CNC employment. See the content matrix and audit report in the release preview.

## Deployment

Only a successful build-and-test run on `main` can deploy to GitHub Pages. The workflow does not modify domain DNS, MX records, email configuration or GitHub Pages custom-domain settings.
