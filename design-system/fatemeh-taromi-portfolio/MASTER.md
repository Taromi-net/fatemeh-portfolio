# Fatemeh Taromi Portfolio — Design System

Generated with the Design Pro Max skill on 2026-12-24; tailored to an independent mechanical-engineering portfolio.

## Product and direction
Personal portfolio / CV, not a SaaS dashboard. Audience: engineering recruiters, building-services and MEP teams, CAD/design hiring managers. Visual direction: **Motion-driven + Minimalism & Swiss style**, with a storytelling landing page. Motion explains a meter-to-valve-to-branch route rather than decorating the page.

The style database returned no direct match for the narrower “editorial technical portfolio” query. The portfolio product lookup returned Motion-Driven + Minimalism & Swiss Style and marked it RTL-compatible (full). A fallback was selected from the general design-system result, then tuned manually.

## Tokens

| Role | Value |
|---|---|
| Page | #F5F7F2 |
| Surface | #FFFFFF |
| Soft surface | #EDF2EB |
| Ink | #17271F |
| Secondary text | #34483D |
| Muted | #56675D |
| Primary green | #0A7350 |
| Dark green | #07563D |
| Gas route | #E6B64B |
| Flow accent | #2C85B7 |
| Border | #D6DFD6 |

A semantic dark theme is also included. Persian copy uses system fallback fonts first (Vazirmatn, Noto Sans Arabic, Tahoma) and does not call a third-party font CDN; no self-hosted licensed Persian font was present in the repository.

## Layout
- Sticky lightweight header; primary nav on desktop; native details menu on mobile.
- Hero uses a two-column editorial grid: profile statement and snapshot alongside the gas-plan animation; tablet/mobile collapse to one column.
- Single-column language list with bounded width and logical positioning in RTL/LTR.
- Former-repository imagery is explicitly captioned as illustrative context, not project evidence.
- Existing 55 translated technical article bodies and CV remain intact; article typography, metadata, table of contents, sources and related links receive the new reading layout.

## Motion system
The gas-plan SVG has path geometry for the main line and three branches. Five particles use native SVG animateMotion/mpath geometry to move along those paths. JavaScript explicitly starts, pauses and resumes the SVG animation timeline; a requestAnimationFrame/getPointAtLength fallback is retained for engines without SMIL. The play/pause control changes the real animation state. Motion pauses offscreen and when the tab is hidden. prefers-reduced-motion disables autoplay; an explicit play action remains available. Playwright measures the rendered dot bounding boxes to prove movement, pause, resume and reduced-motion behavior; a post-deployment job repeats the same test against the live custom domain.

## Accessibility and performance
- Native buttons and details elements, keyboard focus rings, visible labels, 44px+ primary controls.
- Reduced-motion behavior, transform-only micro-interactions, no scroll-jacking or autoplay video.
- No external runtime dependencies or Google Fonts calls.
- Local images include intrinsic dimensions and lazy loading; article and home content remains present in HTML without JavaScript.
- Test sizes: 375, 390, 768, 844-landscape, 1024 and 1440px.
- Browser tests verify that SVG dot coordinates really move; pause halts them; resume restarts them; reduced motion disables autoplay; 11 locale homepages and language menus remain within viewport.

## Content boundaries
The diagram is conceptual and explicitly not to scale or an engineering installation drawing. Former-repository images are reference imagery, not evidence of Fatemeh's own project outputs or professional CNC experience.
