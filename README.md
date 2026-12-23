# Fatemeh Taromi — multilingual portfolio source

This repository contains the maintainable rebuild of the independent static portfolio for `fatemeh.taromi.net`.

## Verified professional positioning

The current CV describes Fatemeh as a mechanical engineering graduate who is taking introductory CNC milling training. It confirms basic familiarisation with Fanuc controls, a course in progress, no professional CNC employment and no CNC course certificate yet. The site therefore does not present her as an experienced CNC Operator or claim machine models, additional controllers, G-code/M-code, setup duties, metrology equipment, materials, tolerances or production achievements that are not documented.

Earlier paid experience in building-services gas-system design and electrical panel layout is kept separate from CNC training. Novingity is referenced only as an external technical publication/collaboration outlet.

## Languages

English, Persian, German, French, Dutch, Polish, Spanish, Italian, Romanian, Serbian Latin and Serbian Cyrillic.

## Source layout

- `scripts/content.py` — localized homepage and interface copy.
- `scripts/build.py` — static site builder; retains current localized technical article bodies while rebuilding homepage and shared page chrome.
- `scripts/validate.py` — structural and Chromium browser tests.
- `assets/site.css` — responsive interface and accessible motion styling.
- `assets/articles.css` — article styling.
- `assets/site.js` — navigation, language dropdown positioning and optional reveal motion.
- `assets/building-services-context.jpeg` and `assets/cnc-training-context.jpeg` — illustrative reference images carried over from the previous repository. Captions explicitly state they are not Fatemeh's project photography or evidence of professional CNC operation.
- `release/fatemeh_site_dist_current.zip` — original published static package used to preserve CV and article sources.

## Gas-plan motion

The homepage hero contains an original, localized SVG gas-distribution schematic inspired by the flat gas-plan visual language observed on Novingity. It shows a meter, main isolation valve, branched pipe routes and generic appliance nodes. The linework uses restrained safety-yellow pipework, dark hatch marks and blue flame details with a deep engineering-green accent.

The gas path has animated flow dashes and staggered node pulses. The observed Novingity gas-plan drawing itself was static; the new movement is an original enhancement. The diagram is conceptual, not to scale, and is not an installation drawing or a design calculation. Its title and description are localized and accessible. The `prefers-reduced-motion` setting disables the looping motion and leaves the static diagram visible.

## Build and test

Python 3.10+ is recommended.

```bash
python -m pip install -r requirements.txt
mkdir -p /tmp/fatemeh-legacy
unzip -q release/fatemeh_site_dist_current.zip -d /tmp/fatemeh-legacy
python scripts/build.py --legacy-dir /tmp/fatemeh-legacy
python scripts/validate.py
```

The builder finds the legacy site root containing `index.html`, `sitemap.xml` and `robots.txt`. It writes the static output to `dist/`.

## UX and accessibility

- Light technical-editorial palette: warm paper, graphite, engineering green, safety-yellow gas routes and restrained blue flame details.
- System fonts only; no runtime framework or third-party runtime calls.
- Native `<details>` navigation controls.
- Language selector is a single vertical list capped at 152px; it is positioned from the trigger and clamped to the viewport in RTL and LTR. Escape closes the list.
- Footer language links are also a narrow single column.
- Visible keyboard focus, skip link, descriptive SVG, lazy-loaded illustrative photos and touch targets sized for mobile.
- Motion is progressive enhancement; `prefers-reduced-motion: reduce` disables looping gas-flow motion and reveal effects.
- Persian pages use `dir="rtl"`; Serbian Cyrillic is left-to-right.

## Content status

Homepage and interface copy are rewritten in all 11 languages. The bodies of the 55 existing translated technical articles have been retained rather than altered without source/technical review. The content matrix records this remaining task.

## Deployment

GitHub Actions extracts the maintainable source package, builds the static site, runs browser validation, and deploys only from `main`. DNS, MX, email settings and domain configuration are not changed by the workflow.
