#!/usr/bin/env python3
"""Browser QA: actual rendered SVG motion, controls, 11 locales, RTL and live-site smoke tests."""
from __future__ import annotations
import argparse, functools, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
LOCALES = ["en","fa","de","fr","nl","pl","es","it","ro","sr-latn","sr-cyrl"]
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args): pass

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--origin", default="", help="Run against the deployed site instead of a local dist/ build.")
    args = parser.parse_args()
    server = None
    if args.origin:
        origin = args.origin.rstrip("/")
    else:
        if not (DIST / "en/index.html").is_file():
            raise SystemExit("Build dist/ before running browser QA.")
        server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(DIST)))
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        origin = f"http://127.0.0.1:{server.server_port}"
    errors = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={"width":1440,"height":1000}, device_scale_factor=1)
            page.on("pageerror", lambda exc: errors.append(str(exc)))
            response = page.goto(origin + "/en/", wait_until="networkidle", timeout=45000)
            assert response and response.status == 200, f"Homepage did not load: {origin}/en/"
            assert page.locator("[data-gas-graphic]").count() == 1
            assert page.locator("[data-flow-dot]").count() >= 5
            assert page.locator("animateMotion[data-flow-motion]").count() >= 5
            assert page.locator("#flow-main").count() == 1
            assert page.locator(".reference-card img").count() == 2

            dot = page.locator('[data-flow-dot="main"]')
            def point():
                return dot.evaluate("""el => {
                  const r=el.getBoundingClientRect();
                  return {x:r.left+r.width/2,y:r.top+r.height/2};
                }""")
            page.wait_for_timeout(200)
            a = point()
            page.wait_for_timeout(800)
            b = point()
            distance = ((b["x"]-a["x"])**2 + (b["y"]-a["y"])**2)**0.5
            assert distance > 2.0, f"Rendered SVG particle did not move: {a}->{b} ({distance:.2f}px)"
            feature = page.locator("[data-gas-graphic]")
            assert feature.get_attribute("data-motion-state") == "playing"

            toggle = page.locator("[data-motion-toggle]")
            assert toggle.get_attribute("aria-pressed") == "true"
            toggle.click()
            assert toggle.get_attribute("aria-pressed") == "false"
            page.wait_for_timeout(100)
            p1 = point(); page.wait_for_timeout(500); p2 = point()
            paused_distance = ((p2["x"]-p1["x"])**2 + (p2["y"]-p1["y"])**2)**0.5
            assert paused_distance < 0.8, f"Pause did not hold particle position: {p1}->{p2}"
            toggle.click()
            assert toggle.get_attribute("aria-pressed") == "true"
            page.wait_for_timeout(700)
            p3 = point()
            resumed_distance = ((p3["x"]-p2["x"])**2 + (p3["y"]-p2["y"])**2)**0.5
            assert resumed_distance > 1.5, f"Resume did not restart visible motion: {p2}->{p3}"

            theme = page.locator("[data-theme-toggle]")
            old_theme = page.locator("html").get_attribute("data-theme")
            theme.click(); new_theme = page.locator("html").get_attribute("data-theme")
            assert old_theme != new_theme; theme.click()

            for width,height in [(375,844),(390,844),(768,1024),(1024,900),(1440,1000),(844,390)]:
                page.set_viewport_size({"width":width,"height":height}); page.wait_for_timeout(80)
                overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                assert overflow <= 1, f"Horizontal overflow at {width}x{height}: {overflow}px"
                assert page.locator(".topbar").is_visible()
            page.set_viewport_size({"width":375,"height":844})
            mobile = page.locator(".mobile-nav"); assert mobile.is_visible()
            mobile.locator("summary").click(); assert mobile.evaluate("(el) => el.open")
            mobile.locator(".mobile-nav-panel a").first.click(); assert not mobile.evaluate("(el) => el.open")

            for locale in LOCALES:
                response = page.goto(origin + f"/{locale}/", wait_until="domcontentloaded", timeout=45000)
                assert response and response.status == 200, f"Missing homepage: {locale}"
                assert page.locator("[data-gas-graphic]").count() == 1
                assert page.locator(".visual-context").count() == 1
                page.set_viewport_size({"width":390,"height":844})
                page.locator(".language-menu summary").click()
                result = page.locator(".language-list").evaluate("""el => {
                  const r=el.getBoundingClientRect(), s=getComputedStyle(el);
                  return {width:r.width,left:r.left,right:r.right,cols:s.gridTemplateColumns,scrollWidth:el.scrollWidth,clientWidth:el.clientWidth};
                }""")
                assert result["width"] <= 180, f"{locale}: language dropdown too wide: {result}"
                assert result["left"] >= -1 and result["right"] <= 391, f"{locale}: language dropdown clipped: {result}"
                assert len(result["cols"].split()) == 1, f"{locale}: not a single column: {result}"
                assert result["scrollWidth"] <= result["clientWidth"] + 1, f"{locale}: language contents clipped: {result}"
                page.locator(".language-menu summary").click()

            page.emulate_media(reduced_motion="reduce")
            page.goto(origin + "/en/", wait_until="networkidle", timeout=45000)
            feature = page.locator("[data-gas-graphic]")
            assert feature.get_attribute("data-motion-state") == "paused"
            dot = page.locator('[data-flow-dot="main"]')
            rm1 = point(); page.wait_for_timeout(500); rm2 = point()
            reduced_distance = ((rm2["x"]-rm1["x"])**2 + (rm2["y"]-rm1["y"])**2)**0.5
            assert reduced_distance < 0.8, "Reduced-motion preference was ignored"
            page.locator("[data-motion-toggle]").click(); page.wait_for_timeout(700)
            rm3 = point()
            explicit_distance = ((rm3["x"]-rm2["x"])**2 + (rm3["y"]-rm2["y"])**2)**0.5
            assert explicit_distance > 1.5, "Explicit play did not work under reduced-motion"

            article = page.goto(origin + "/fa/articles/ahu-recovery/", wait_until="networkidle", timeout=45000)
            assert article and article.status == 200
            assert page.locator(".article-body section").count() >= 4
            assert page.locator(".article-toc").count() == 1
            assert page.locator(".theme-toggle").count() == 1
            for asset in ["/assets/fatemeh-v2.css","/assets/fatemeh-v2.js","/assets/building-services-context.jpeg","/assets/cnc-training-context.jpeg"]:
                asset_response=page.request.get(origin + asset, timeout=45000)
                assert asset_response.status == 200, f"Missing asset: {asset} ({asset_response.status})"
            assert not errors, f"Browser JavaScript errors: {errors}"
            browser.close()
    finally:
        if server:
            server.shutdown(); server.server_close()
    print(f"PASS: rendered SVG particles move ({distance:.1f}px), pause holds ({paused_distance:.2f}px), resume moves ({resumed_distance:.1f}px), and reduced-motion/explicit play work.")
    print("PASS: 11 locales, one-column language menus, responsive layouts, mobile nav, theme, local images and article reading UI.")

if __name__ == "__main__": main()
