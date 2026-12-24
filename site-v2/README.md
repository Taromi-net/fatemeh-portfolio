# Fatemeh Taromi — Full UX/UI rebuild

Independent multilingual portfolio at https://fatemeh.taromi.net.

## Rebuild
site-v2/build.py copies the approved multilingual page set from baseline/, retains the published CV and all 55 localized article bodies, and rebuilds the shared UX/UI layer. The new system is in site-v2/fatemeh-v2.css and site-v2/fatemeh-v2.js.

    python site-v2/build.py --source baseline --assets assets --output dist
    python -m pip install playwright
    python -m playwright install chromium
    python site-v2/test.py

## Motion graphic
The hero includes an original responsive inline SVG gas distribution schematic. JavaScript moves five visible flow particles along actual SVG path geometry using getTotalLength() and getPointAtLength(). The visible play/pause control changes the real animation state. Motion pauses offscreen and when the tab becomes hidden. Reduced-motion settings disable autoplay; an explicit play action remains available. The schematic is conceptual, not to scale, and not an installation or calculation drawing.

## UX/UI
- Motion-driven + Swiss/minimal editorial design system.
- Light and dark themes; native mobile navigation; keyboard focus; responsive article reading layout.
- Language selector remains a single narrow vertical list in both RTL and LTR.
- Former-repository images are local reference imagery, clearly labelled as such, not Fatemeh's project evidence.
- No Google Fonts or third-party runtime libraries.
- Original profile copy, CV and all 55 translated technical article bodies are retained.

## Content accuracy
Fatemeh is described only with verified experience in building gas-system design and electrical-panel layout. CNC remains introductory training in progress; no professional CNC job history, machine model, controller operations or manufacturing achievements are claimed. Relocation requires a job offer and employer-sponsored work visa; no current right-to-work in the UK/EU is claimed.

## Deployment
GitHub Actions builds and browser-tests the site, then deploys only from main. DNS, MX and email configuration are not altered by this workflow.
