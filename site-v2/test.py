#!/usr/bin/env python3
"""Browser QA: real SVG motion, controls, 11 locales, RTL and responsive layouts."""
from __future__ import annotations
import functools, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
LOCALES = ["en","fa","de","fr","nl","pl","es","it","ro","sr-latn","sr-cyrl"]
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args): pass

def main():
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
            response = page.goto(origin + "/en/", wait_until="networkidle")
            assert response and response.status == 200
            assert page.locator("[data-gas-graphic]").count() == 1
            assert page.locator("[data-flow-dot]").count() >= 5
            assert page.locator("#flow-main").count() == 1
            assert page.locator(".reference-card img").count() == 2
            dot = page.locator('[data-flow-dot="main"]')
            page.wait_for_timeout(250); x1 = float(dot.get_attribute("cx"))
            page.wait_for_timeout(700); x2 = float(dot.get_attribute("cx"))
            assert abs(x2-x1) > 2.0, f"SVG flow particle did not move: {x1}->{x2}"
            toggle = page.locator("[data-motion-toggle]")
            assert toggle.get_attribute("aria-pressed") == "true"
            toggle.click(); assert toggle.get_attribute("aria-pressed") == "false"
            px1 = float(dot.get_attribute("cx")); page.wait_for_timeout(400); px2 = float(dot.get_attribute("cx"))
            assert abs(px2-px1) < .2, "Pause control did not stop the SVG animation"
            toggle.click(); page.wait_for_timeout(650); rx = float(dot.get_attribute("cx"))
            assert abs(rx-px2) > 1.5, "Resume control did not restart the SVG animation"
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
                response = page.goto(origin + f"/{locale}/", wait_until="domcontentloaded")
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
            page.goto(origin + "/en/", wait_until="networkidle")
            feature = page.locator("[data-gas-graphic]")
            assert feature.get_attribute("data-motion-state") == "paused"
            dot = page.locator('[data-flow-dot="main"]')
            rx1 = float(dot.get_attribute("cx")); page.wait_for_timeout(500); rx2 = float(dot.get_attribute("cx"))
            assert abs(rx2-rx1) < .2, "Reduced-motion preference was ignored"
            page.locator("[data-motion-toggle]").click(); page.wait_for_timeout(650)
            rx3 = float(dot.get_attribute("cx"))
            assert abs(rx3-rx2) > 1.5, "Explicit play did not work under reduced motion"
            article = page.goto(origin + "/fa/articles/ahu-recovery/", wait_until="networkidle")
            assert article and article.status == 200
            assert page.locator(".article-body section").count() >= 4
            assert page.locator(".article-toc").count() == 1
            assert page.locator(".theme-toggle").count() == 1
            for asset in ["/assets/fatemeh-v2.css","/assets/fatemeh-v2.js","/assets/building-services-context.jpeg","/assets/cnc-training-context.jpeg"]:
                assert page.request.get(origin + asset).status == 200, f"Missing asset: {asset}"
            assert not errors, f"Browser JavaScript errors: {errors}"
            browser.close()
    finally:
        server.shutdown(); server.server_close()
    print("PASS: SVG flow, pause/resume, reduced motion, 11 locales, RTL/LTR language menus, responsive UI, mobile navigation and article reading UI.")

if __name__ == "__main__": main()
