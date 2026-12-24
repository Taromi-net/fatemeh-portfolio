#!/usr/bin/env python3
"""Rebuild the portfolio UX layer while preserving every translated content body."""
from __future__ import annotations
import argparse, html, re, shutil
from pathlib import Path

LANGS = {
    "en": {"lang":"en","dir":"ltr","menu":"Menu","theme":"Theme","motion":"Animated gas distribution","caption":"Conceptual flow illustration · not to scale and not an installation drawing.","play":"Play animation","pause":"Pause animation","meter":"GAS METER","valve":"MAIN VALVE","manifold":"DISTRIBUTION","a":"WATER HEATER","b":"HEATING UNIT","c":"COOKER","gallery":"Technical context","building":"Building-services context","cnc":"CNC milling training context","notice":"Reference imagery only. These images are not presented as Fatemeh’s project photography or evidence of professional CNC work.","building_alt":"Illustrative building-services pipework in a mechanical plant room","cnc_alt":"Illustrative CNC milling machine in a workshop"},
    "fa": {"lang":"fa-IR","dir":"rtl","menu":"فهرست","theme":"پوسته","motion":"انیمیشن مسیر توزیع گاز","caption":"شماتیک مفهومی و غیرمقیاس؛ نقشهٔ اجرایی یا محاسبات طراحی نیست.","play":"پخش انیمیشن","pause":"توقف انیمیشن","meter":"کنتور گاز","valve":"شیر قطع اصلی","manifold":"مسیر توزیع","a":"آب‌گرم‌کن","b":"واحد گرمایشی","c":"اجاق","gallery":"زمینهٔ تصویری فنی","building":"زمینهٔ تأسیسات ساختمان","cnc":"زمینهٔ آموزش فرز CNC","notice":"این تصاویر صرفاً مرجع بصری‌اند؛ نمونه‌کار شخصی فاطمه یا مدرک فعالیت حرفه‌ای او در CNC نیستند.","building_alt":"تصویر مرجع لوله‌کشی تأسیسات در موتورخانه","cnc_alt":"تصویر مرجع دستگاه فرز CNC در کارگاه"},
    "de": {"lang":"de-DE","dir":"ltr","menu":"Menü","theme":"Darstellung","motion":"Animierter Gasverteilungsplan","caption":"Schematische Darstellung, nicht maßstabsgetreu und keine Ausführungszeichnung.","play":"Animation abspielen","pause":"Animation anhalten","meter":"GASZÄHLER","valve":"HAUPTVENTIL","manifold":"VERTEILUNG","a":"WARMWASSER","b":"HEIZGERÄT","c":"KOCHFELD","gallery":"Technischer Kontext","building":"Gebäudetechnik","cnc":"CNC-Frässchulung","notice":"Nur Referenzbilder. Sie zeigen weder Fatemehs eigene Projekte noch eine berufliche CNC-Tätigkeit.","building_alt":"Referenzbild von Rohrleitungen in einem Technikraum","cnc_alt":"Referenzbild einer CNC-Fräsmaschine in einer Werkstatt"},
    "fr": {"lang":"fr-FR","dir":"ltr","menu":"Menu","theme":"Thème","motion":"Schéma animé de distribution de gaz","caption":"Schéma conceptuel, non à l’échelle et sans valeur de plan d’exécution.","play":"Lire l’animation","pause":"Mettre en pause","meter":"COMPTEUR DE GAZ","valve":"VANNE PRINCIPALE","manifold":"DISTRIBUTION","a":"CHAUFFE-EAU","b":"CHAUFFAGE","c":"CUISINIÈRE","gallery":"Contexte technique","building":"Installations du bâtiment","cnc":"Formation au fraisage CNC","notice":"Images de référence uniquement. Elles ne représentent pas des réalisations de Fatemeh ni une expérience professionnelle en CNC.","building_alt":"Image de référence de tuyauteries techniques dans un local mécanique","cnc_alt":"Image de référence d’une fraiseuse CNC en atelier"},
    "nl": {"lang":"nl-NL","dir":"ltr","menu":"Menu","theme":"Thema","motion":"Geanimeerd gasdistributieschema","caption":"Conceptueel schema, niet op schaal en geen installatietekening.","play":"Animatie afspelen","pause":"Animatie pauzeren","meter":"GASMETER","valve":"HOOFDAFSLUITER","manifold":"VERDELING","a":"WATERBOILER","b":"VERWARMING","c":"KOOKTOESTEL","gallery":"Technische context","building":"Gebouwinstallaties","cnc":"CNC-freesopleiding","notice":"Alleen referentiebeelden. Dit zijn geen projectfoto’s van Fatemeh en geen bewijs van professionele CNC-ervaring.","building_alt":"Referentiebeeld van leidingwerk in een technische ruimte","cnc_alt":"Referentiebeeld van een CNC-freesmachine in een werkplaats"},
    "pl": {"lang":"pl-PL","dir":"ltr","menu":"Menu","theme":"Motyw","motion":"Animowany schemat dystrybucji gazu","caption":"Schemat koncepcyjny, nie w skali i nie jest rysunkiem wykonawczym.","play":"Odtwórz animację","pause":"Wstrzymaj animację","meter":"GAZOMIERZ","valve":"ZAWÓR GŁÓWNY","manifold":"ROZDZIAŁ","a":"PODGRZEWACZ","b":"URZĄDZENIE GRZEWCZE","c":"KUCHENKA","gallery":"Kontekst techniczny","building":"Instalacje budynkowe","cnc":"Szkolenie z frezowania CNC","notice":"Wyłącznie ilustracje referencyjne. Nie są to zdjęcia projektów Fatemeh ani dowód doświadczenia zawodowego w CNC.","building_alt":"Referencyjne zdjęcie instalacji rurowej w pomieszczeniu technicznym","cnc_alt":"Referencyjne zdjęcie frezarki CNC w warsztacie"},
    "es": {"lang":"es-ES","dir":"ltr","menu":"Menú","theme":"Tema","motion":"Esquema animado de distribución de gas","caption":"Esquema conceptual, no está a escala y no es un plano de instalación.","play":"Reproducir animación","pause":"Pausar animación","meter":"CONTADOR DE GAS","valve":"VÁLVULA PRINCIPAL","manifold":"DISTRIBUCIÓN","a":"CALENTADOR","b":"UNIDAD DE CALEFACCIÓN","c":"COCINA","gallery":"Contexto técnico","building":"Instalaciones del edificio","cnc":"Formación en fresado CNC","notice":"Imágenes de referencia únicamente. No se presentan como proyectos de Fatemeh ni como prueba de experiencia profesional en CNC.","building_alt":"Imagen de referencia de tuberías en una sala técnica","cnc_alt":"Imagen de referencia de una fresadora CNC en un taller"},
    "it": {"lang":"it-IT","dir":"ltr","menu":"Menu","theme":"Tema","motion":"Schema animato di distribuzione del gas","caption":"Schema concettuale, non in scala e non è un disegno esecutivo.","play":"Avvia animazione","pause":"Metti in pausa","meter":"CONTATORE GAS","valve":"VALVOLA PRINCIPALE","manifold":"DISTRIBUZIONE","a":"SCALDACQUA","b":"UNITÀ DI RISCALDAMENTO","c":"PIANO COTTURA","gallery":"Contesto tecnico","building":"Impianti dell’edificio","cnc":"Formazione alla fresatura CNC","notice":"Immagini di riferimento soltanto. Non sono presentate come progetti di Fatemeh né come prova di esperienza professionale CNC.","building_alt":"Immagine di riferimento di tubazioni in un locale tecnico","cnc_alt":"Immagine di riferimento di una fresatrice CNC in officina"},
    "ro": {"lang":"ro-RO","dir":"ltr","menu":"Meniu","theme":"Temă","motion":"Schemă animată de distribuție a gazului","caption":"Schemă conceptuală, fără scară și nu este un desen de execuție.","play":"Redă animația","pause":"Pune animația pe pauză","meter":"CONTOR GAZ","valve":"SUPAPĂ PRINCIPALĂ","manifold":"DISTRIBUȚIE","a":"BOILER","b":"UNITATE DE ÎNCĂLZIRE","c":"ARAGAZ","gallery":"Context tehnic","building":"Instalații pentru clădiri","cnc":"Instruire pentru frezare CNC","notice":"Doar imagini de referință. Nu sunt prezentate ca proiecte ale lui Fatemeh sau ca dovadă a experienței profesionale CNC.","building_alt":"Imagine de referință a conductelor într-o cameră tehnică","cnc_alt":"Imagine de referință a unei mașini de frezat CNC într-un atelier"},
    "sr-latn": {"lang":"sr-Latn-RS","dir":"ltr","menu":"Meni","theme":"Tema","motion":"Animirana šema distribucije gasa","caption":"Konceptualna šema, nije u razmeri i nije izvođački crtež.","play":"Pokreni animaciju","pause":"Pauziraj animaciju","meter":"GASNI MERAČ","valve":"GLAVNI VENTIL","manifold":"DISTRIBUCIJA","a":"BOJLER","b":"JEDINICA ZA GREJANJE","c":"ŠPORET","gallery":"Tehnički kontekst","building":"Instalacije u zgradama","cnc":"Obuka za CNC glodanje","notice":"Samo referentne slike. Ne predstavljaju Fatemehine projekte niti dokaz profesionalnog CNC iskustva.","building_alt":"Referentna slika cevovoda u tehničkoj prostoriji","cnc_alt":"Referentna slika CNC glodalice u radionici"},
    "sr-cyrl": {"lang":"sr-Cyrl-RS","dir":"ltr","menu":"Мени","theme":"Тема","motion":"Анимирана шема дистрибуције гаса","caption":"Концептуална шема, није у размери и није извођачки цртеж.","play":"Покрени анимацију","pause":"Паузирај анимацију","meter":"ГАСНИ МЕРАЧ","valve":"ГЛАВНИ ВЕНТИЛ","manifold":"ДИСТРИБУЦИЈА","a":"БОЈЛЕР","b":"ЈЕДИНИЦА ЗА ГРЕЈАЊЕ","c":"ШПОРЕТ","gallery":"Технички контекст","building":"Инсталације у зградама","cnc":"Обука за CNC глодање","notice":"Само референтне слике. Не представљају Фатемехине пројекте нити доказ професионалног CNC искуства.","building_alt":"Референтна слика цевовода у техничкој просторији","cnc_alt":"Референтна слика CNC глодалице у радионици"}
}

def tag_close_position(source: str, tag: str, class_name: str):
    pattern = re.compile(r"<" + tag + r"\b[^>]*>", re.I)
    for match in pattern.finditer(source):
        classes = re.search(r'class=["\']([^"\']*)["\']', match.group(0), re.I)
        if not classes or class_name not in classes.group(1).split():
            continue
        depth = 1
        token_re = re.compile(r"</?" + tag + r"\b[^>]*>", re.I)
        for token in token_re.finditer(source, match.end()):
            if token.group(0).startswith("</"):
                depth -= 1
                if depth == 0:
                    return token.start(), token.end()
            else:
                depth += 1
    return None

def diagram(data):
    svg = r'''
<figure class="gas-plan-feature" data-gas-graphic data-motion-state="playing" aria-labelledby="gas-plan-heading">
  <div class="diagram-topline"><div><span class="diagram-kicker">ENGINEERING MOTION / 01</span><h2 id="gas-plan-heading">__TITLE__</h2></div><span class="diagram-status"><i aria-hidden="true"></i> LIVE FLOW</span></div>
  <div class="diagram-stage">
    <svg class="gas-diagram-svg" viewBox="0 0 900 470" width="900" height="470" role="img" aria-labelledby="gas-svg-title gas-svg-desc" xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink">
      <title id="gas-svg-title">__TITLE__</title><desc id="gas-svg-desc">__CAPTION__</desc>
      <defs>
        <pattern id="diagram-grid" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#dce5dc" stroke-width="1"/></pattern>
        <linearGradient id="pipe-gold" x1="0" x2="1"><stop offset="0" stop-color="#f7d36e"/><stop offset="1" stop-color="#d99d27"/></linearGradient>
        <linearGradient id="appliance-fill" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#edf2ed"/></linearGradient>
        <filter id="soft-glow" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="5" result="blur"/><feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
      </defs>
      <rect x="0" y="0" width="900" height="470" rx="20" fill="#f8faf6"/>
      <rect x="0" y="0" width="900" height="470" rx="20" fill="url(#diagram-grid)" opacity=".72"/>
      <g class="diagram-annotations">
        <path d="M48 120H852" stroke="#d3ddd4" stroke-width="1" stroke-dasharray="3 8"/>
        <path d="M48 410H852" stroke="#d3ddd4" stroke-width="1" stroke-dasharray="3 8"/>
        <text x="48" y="72" class="diagram-overline">GAS SUPPLY / LOW-PRESSURE SYSTEM</text>
        <text x="852" y="72" text-anchor="end" class="diagram-overline">SCHEMATIC • CONCEPT ONLY</text>
      </g>
      <g class="diagram-device" transform="translate(42 188)">
        <rect x="0" y="0" width="112" height="104" rx="14" fill="url(#appliance-fill)" stroke="#33443b" stroke-width="2.2"/>
        <rect x="15" y="15" width="82" height="35" rx="7" fill="#e3ece6" stroke="#8fa397"/>
        <path d="M27 39a21 21 0 0 1 42 0" fill="none" stroke="#0c7454" stroke-width="2"/>
        <path d="M48 38l13-15" stroke="#0c7454" stroke-width="2.5" stroke-linecap="round"/>
        <circle cx="48" cy="38" r="3" fill="#0c7454"/>
        <text x="56" y="70" text-anchor="middle" class="device-label">__METER__</text>
        <text x="56" y="87" text-anchor="middle" class="device-small">G-01</text>
      </g>
      <g fill="none" stroke-linecap="round" stroke-linejoin="round">
        <path class="pipe-base" d="M154 240H344M344 240H818M474 240V342M626 240V342M778 240V342" stroke="url(#pipe-gold)" stroke-width="15"/>
        <path class="pipe-hatch" d="M154 240H344M344 240H818M474 240V342M626 240V342M778 240V342" stroke="#4b4a3e" stroke-width="5" stroke-dasharray="2 16"/>
        <path class="flow-trace" d="M154 240H344M344 240H818M474 240V342M626 240V342M778 240V342" stroke="#fff6cb" stroke-width="4" stroke-dasharray="2 22"/>
      </g>
      <g class="valve-symbol" transform="translate(344 240)">
        <circle r="18" fill="#fffdf4" stroke="#35463b" stroke-width="2"/>
        <path d="M-11 -11L11 11M-11 11L11 -11" stroke="#35463b" stroke-width="2.6"/>
        <path d="M0 -18V-34M-12 -34H12" stroke="#0c7454" stroke-width="3" stroke-linecap="round"/>
        <circle class="node-pulse" r="25" fill="none" stroke="#0c7454" stroke-width="1.5"/>
      </g>
      <g class="junction-node"><circle cx="474" cy="240" r="7" fill="#0c7454" stroke="#fff" stroke-width="3"/><circle cx="626" cy="240" r="7" fill="#0c7454" stroke="#fff" stroke-width="3"/><circle cx="778" cy="240" r="7" fill="#0c7454" stroke="#fff" stroke-width="3"/></g>
      <g class="diagram-labels">
        <text x="344" y="174" text-anchor="middle" class="pipe-label">__VALVE__</text>
        <text x="624" y="174" text-anchor="middle" class="pipe-label">__MANIFOLD__</text>
        <path d="M344 182V202M624 182V202" stroke="#8a9a8e" stroke-width="1.2" stroke-dasharray="3 4"/>
      </g>
      <g class="appliance" transform="translate(409 342)">
        <rect width="130" height="79" rx="11" fill="url(#appliance-fill)" stroke="#34453b" stroke-width="2"/>
        <path d="M17 14H113M17 21H113" stroke="#cbd7cc" stroke-width="1.4"/>
        <rect x="18" y="31" width="94" height="27" rx="5" fill="#e6eee7"/>
        <path d="M57 51c-9-7 3-11 1-17 12 9 12 16 1 20z" fill="#3d9cd6"/>
        <circle cx="103" cy="44" r="4" fill="#0c7454"/>
        <text x="65" y="71" text-anchor="middle" class="appliance-label">__A__</text>
      </g>
      <g class="appliance" transform="translate(561 342)">
        <rect width="130" height="79" rx="11" fill="url(#appliance-fill)" stroke="#34453b" stroke-width="2"/>
        <path d="M15 16H115" stroke="#cbd7cc" stroke-width="1.4"/>
        <rect x="17" y="25" width="96" height="34" rx="5" fill="#e6eee7" stroke="#c6d4c8"/>
        <path d="M31 52c-6-9 4-12 4-19 9 7 9 13 1 19z" fill="#3d9cd6"/>
        <path d="M62 52c-6-9 4-12 4-19 9 7 9 13 1 19z" fill="#3d9cd6"/>
        <text x="65" y="71" text-anchor="middle" class="appliance-label">__B__</text>
      </g>
      <g class="appliance" transform="translate(713 342)">
        <rect width="130" height="79" rx="11" fill="url(#appliance-fill)" stroke="#34453b" stroke-width="2"/>
        <rect x="15" y="15" width="100" height="23" rx="6" fill="#e6eee7" stroke="#c6d4c8"/>
        <circle cx="39" cy="27" r="6" fill="none" stroke="#34453b" stroke-width="2"/><circle cx="65" cy="27" r="6" fill="none" stroke="#34453b" stroke-width="2"/><circle cx="91" cy="27" r="6" fill="none" stroke="#34453b" stroke-width="2"/>
        <path d="M39 49c-5-7 4-9 3-15 8 7 8 12 0 16z" fill="#3d9cd6"/>
        <text x="65" y="71" text-anchor="middle" class="appliance-label">__C__</text>
      </g>
      <g class="flow-tracks" fill="none" stroke="none">
        <path id="flow-main" d="M154 240H344"/><path id="flow-manifold" d="M344 240H818"/>
        <path id="flow-a" d="M474 240V342"/><path id="flow-b" d="M626 240V342"/><path id="flow-c" d="M778 240V342"/>
      </g>
      <g class="flow-particles" filter="url(#soft-glow)">
        <circle class="flow-dot" data-flow-dot="main" data-flow-path="flow-main" data-offset="0.08" data-speed="0.11" cx="0" cy="0" r="8">
          <animateMotion data-flow-motion="main" begin="indefinite" dur="3.8s" repeatCount="indefinite"><mpath href="#flow-main" xlink:href="#flow-main"/></animateMotion>
        </circle>
        <circle class="flow-dot" data-flow-dot="manifold" data-flow-path="flow-manifold" data-offset="0.35" data-speed="0.085" cx="0" cy="0" r="8">
          <animateMotion data-flow-motion="manifold" begin="indefinite" dur="6.2s" repeatCount="indefinite"><mpath href="#flow-manifold" xlink:href="#flow-manifold"/></animateMotion>
        </circle>
        <circle class="flow-dot" data-flow-dot="branch-a" data-flow-path="flow-a" data-offset="0.12" data-speed="0.17" cx="0" cy="0" r="7">
          <animateMotion data-flow-motion="branch-a" begin="indefinite" dur="2.2s" repeatCount="indefinite"><mpath href="#flow-a" xlink:href="#flow-a"/></animateMotion>
        </circle>
        <circle class="flow-dot" data-flow-dot="branch-b" data-flow-path="flow-b" data-offset="0.45" data-speed="0.14" cx="0" cy="0" r="7">
          <animateMotion data-flow-motion="branch-b" begin="indefinite" dur="2.8s" repeatCount="indefinite"><mpath href="#flow-b" xlink:href="#flow-b"/></animateMotion>
        </circle>
        <circle class="flow-dot" data-flow-dot="branch-c" data-flow-path="flow-c" data-offset="0.7" data-speed="0.16" cx="0" cy="0" r="7">
          <animateMotion data-flow-motion="branch-c" begin="indefinite" dur="2.5s" repeatCount="indefinite"><mpath href="#flow-c" xlink:href="#flow-c"/></animateMotion>
        </circle>
      </g>
      <g class="diagram-footer-labels">
        <rect x="48" y="435" width="205" height="24" rx="12" fill="#e9f1eb"/><circle cx="63" cy="447" r="4" fill="#0c7454"/>
        <text x="76" y="451" class="footer-label">CONTROLLED FLOW PATH</text>
        <text x="852" y="452" text-anchor="end" class="footer-label">CONCEPTUAL / NOT TO SCALE</text>
      </g>
    </svg>
  </div>
  <figcaption class="diagram-bottomline"><span>__CAPTION__</span><button type="button" class="motion-toggle" data-motion-toggle aria-pressed="true"><svg class="motion-icon" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path d="M8 5v14l11-7z" fill="currentColor"/></svg><span data-motion-label>__PAUSE__</span></button></figcaption>
</figure>'''
    replacements = {"__TITLE__":data["motion"],"__CAPTION__":data["caption"],"__METER__":data["meter"],"__VALVE__":data["valve"],"__MANIFOLD__":data["manifold"],"__A__":data["a"],"__B__":data["b"],"__C__":data["c"],"__PAUSE__":data["pause"]}
    for old, new in replacements.items():
        svg = svg.replace(old, html.escape(new))
    svg = svg.replace('data-motion-state="playing"', 'data-motion-state="playing" data-play-label="' + html.escape(data["play"], quote=True) + '" data-pause-label="' + html.escape(data["pause"], quote=True) + '"')
    return svg

def context_gallery(data):
    return f'''
<section class="visual-context" aria-labelledby="visual-context-heading">
  <div class="visual-context-head"><div><p class="eyebrow">REFERENCE MATERIAL</p><h2 id="visual-context-heading">{html.escape(data["gallery"])}</h2></div><p>{html.escape(data["notice"])}</p></div>
  <div class="reference-grid">
    <figure class="reference-card"><img src="/assets/building-services-context.jpeg" width="512" height="288" loading="lazy" decoding="async" alt="{html.escape(data["building_alt"], quote=True)}"><figcaption><strong>{html.escape(data["building"])}</strong><span>{html.escape(data["notice"])}</span></figcaption></figure>
    <figure class="reference-card"><img src="/assets/cnc-training-context.jpeg" width="512" height="288" loading="lazy" decoding="async" alt="{html.escape(data["cnc_alt"], quote=True)}"><figcaption><strong>{html.escape(data["cnc"])}</strong><span>{html.escape(data["notice"])}</span></figcaption></figure>
  </div>
</section>'''

def add_mobile_controls(source, data):
    if 'class="desktop-nav"' not in source:
        return source
    match = re.search(r'(<nav class="desktop-nav"[^>]*>)(.*?)(</nav>)', source, re.S)
    if match and 'class="mobile-nav"' not in source:
        links = match.group(2)
        mobile = ('<details class="mobile-nav"><summary aria-label="' + html.escape(data["menu"], quote=True) + '">'
                  '<svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg>'
                  '<span>' + html.escape(data["menu"]) + '</span></summary><nav class="mobile-nav-panel" aria-label="' + html.escape(data["menu"], quote=True) + '">' + links + '</nav></details>')
        source = source[:match.end()] + mobile + source[match.end():]
    close = '</details></header>'
    if close in source and 'data-theme-toggle' not in source:
        button = ('</details><button class="theme-toggle" type="button" data-theme-toggle aria-pressed="false" aria-label="' +
                  html.escape(data["theme"], quote=True) + '"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M12 2v2m0 16v2M4.93 4.93l1.42 1.42m11.3 11.3 1.42 1.42M2 12h2m16 0h2M4.93 19.07l1.42-1.42m11.3-11.3 1.42-1.42" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg><span>' +
                  html.escape(data["theme"]) + '</span></button></header>')
        source = source.replace(close, button, 1)
    if 'class="reading-progress"' not in source:
        source = source.replace('</header>', '</header><div class="reading-progress" aria-hidden="true"><span></span></div>', 1)
    return source

def add_global_assets(source):
    if "/assets/fatemeh-v2.css" not in source:
        source = source.replace("</head>", '<link rel="stylesheet" href="/assets/fatemeh-v2.css"></head>', 1)
    if "/assets/fatemeh-v2.js" not in source:
        source = source.replace("</body>", '<script src="/assets/fatemeh-v2.js" defer></script></body>', 1)
    return source

def transform_home(source, locale, data):
    if 'data-gas-graphic' not in source:
        end = tag_close_position(source, "div", "hero-grid")
        if end is None:
            raise RuntimeError(f"Missing .hero-grid in {locale}")
        source = source[:end[0]] + diagram(data) + source[end[0]:]
    if 'class="visual-context"' not in source:
        hero_end = tag_close_position(source, "section", "hero")
        if hero_end is None:
            raise RuntimeError(f"Missing .hero section in {locale}")
        source = source[:hero_end[1]] + context_gallery(data) + source[hero_end[1]:]
    return source

def build(source_root: Path, output_root: Path, asset_root: Path):
    if not (source_root / "en/index.html").is_file():
        raise SystemExit("Expected baseline/en/index.html")
    if not (source_root / "sitemap.xml").is_file():
        raise SystemExit("Expected baseline/sitemap.xml")
    if output_root.exists():
        shutil.rmtree(output_root)
    shutil.copytree(source_root, output_root)
    assets_out = output_root / "assets"
    assets_out.mkdir(parents=True, exist_ok=True)
    for name in ("building-services-context.jpeg", "cnc-training-context.jpeg"):
        src = asset_root / name
        if not src.is_file():
            raise SystemExit(f"Missing reference asset: {src}")
        shutil.copy2(src, assets_out / name)
    (assets_out / "fatemeh-v2.css").write_text(CSS.read_text(encoding="utf-8"), encoding="utf-8")
    (assets_out / "fatemeh-v2.js").write_text(JS.read_text(encoding="utf-8"), encoding="utf-8")
    for locale, data in LANGS.items():
        page = output_root / locale / "index.html"
        if not page.is_file():
            raise SystemExit(f"Missing homepage: {page}")
        source = transform_home(page.read_text(encoding="utf-8"), locale, data)
        source = add_mobile_controls(source, data)
        source = add_global_assets(source)
        page.write_text(source, encoding="utf-8")
    article_pages = sorted(output_root.glob("*/articles/*/index.html"))
    if len(article_pages) != 55:
        raise SystemExit(f"Expected 55 translated articles, found {len(article_pages)}")
    default = LANGS["en"]
    for page in article_pages:
        locale = page.parent.parent.parent.name
        source = page.read_text(encoding="utf-8")
        source = add_mobile_controls(source, LANGS.get(locale, default))
        source = add_global_assets(source)
        page.write_text(source, encoding="utf-8")
    root_index = output_root / "index.html"
    root_index.write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="refresh" content="0;url=/en/"><link rel="canonical" href="https://fatemeh.taromi.net/en/"><title>Fatemeh Emamdadi Taromi</title><a href="/en/">Continue to the portfolio</a></html>', encoding="utf-8")
    (output_root / "CNAME").write_text("fatemeh.taromi.net\n", encoding="utf-8")
    pages = len(list(output_root.rglob("index.html")))
    if pages < 67:
        raise SystemExit(f"Expected at least 67 HTML pages, found {pages}")
    for locale in LANGS:
        text = (output_root / locale / "index.html").read_text(encoding="utf-8")
        for required in ('data-gas-graphic', 'data-flow-dot="main"', 'data-motion-toggle', 'visual-context', 'fatemeh-v2.js', 'fatemeh-v2.css'):
            if required not in text:
                raise SystemExit(f"{locale}: missing {required}")
    for page in article_pages:
        text = page.read_text(encoding="utf-8")
        if 'class="article-body"' not in text or 'fatemeh-v2.css' not in text:
            raise SystemExit(f"Article content/style was not preserved: {page}")
    print(f"Built {pages} pages: 11 localized homepages + {len(article_pages)} translated articles.")
    print("Motion graphic: SVG paths + JS path-position animation + visible play/pause control.")
    print("Reference images copied locally; article bodies retained; RTL language selector restyled.")

if __name__ == "__main__":
    ROOT = Path(__file__).resolve().parent
    CSS = ROOT / "fatemeh-v2.css"
    JS = ROOT / "fatemeh-v2.js"
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", default="baseline", help="Baseline site root")
    parser.add_argument("--assets", default="assets", help="Repository asset directory")
    parser.add_argument("--output", default="dist", help="GitHub Pages output directory")
    args = parser.parse_args()
    build(Path(args.source), Path(args.output), Path(args.assets))
