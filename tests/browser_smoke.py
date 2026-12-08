"""Repeatable real-Chromium smoke tests for the standalone report.

Optional development dependency:
    python -m pip install playwright
    playwright install chromium

Run:
    python tests/browser_smoke.py
    python tests/browser_smoke.py --mutation no-listener

The mutation modes are negative controls: they must fail and prove that the
sharing checks exercise actual behavior rather than mere API names in source.
"""

import argparse
import io
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
REPORT_URL = "https://hammanek.github.io/mikeses-chat-report/"


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class MutatingHandler(QuietHandler):
    mutation = "none"

    def send_head(self):
        if self.path in {"/", "/index.html"} and self.mutation != "none":
            content = (ROOT / "index.html").read_text(encoding="utf-8")
            if self.mutation == "no-listener":
                content = content.replace(
                    'shareButton.addEventListener("click", async () => {',
                    'shareButton.addEventListener("never", async () => {',
                )
            elif self.mutation == "no-fallback":
                content = content.replace(
                    "          } catch (error) {\n            showManualFallback();\n          }",
                    "          } catch (error) {\n            announce(\"Fallback was removed by mutation\");\n          }",
                )
            else:
                raise ValueError(f"Unknown mutation: {self.mutation}")
            payload = content.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html;charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            return io.BytesIO(payload)
        return super().send_head()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mutation", choices=["none", "no-listener", "no-fallback"], default="none")
    args = parser.parse_args()

    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise SystemExit("Install the optional dev dependency with: python -m pip install playwright") from exc

    handler = partial(MutatingHandler, directory=str(ROOT))
    handler.func.mutation = args.mutation
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    local_url = f"http://127.0.0.1:{server.server_address[1]}/"
    passed = []

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            try:
                for width, height in [(320, 568), (390, 844), (768, 1024), (1280, 800)]:
                    context = browser.new_context(viewport={"width": width, "height": height}, is_mobile=width < 800, has_touch=width < 800)
                    page = context.new_page()
                    errors = []
                    external = []
                    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
                    page.on("request", lambda request: external.append(request.url) if not request.url.startswith((local_url, "data:")) else None)
                    page.goto(local_url, wait_until="networkidle")
                    layout = page.evaluate("""() => ({
                      overflow: document.documentElement.scrollWidth > document.documentElement.clientWidth,
                      smallControls: [...document.querySelectorAll('a,button,summary,input')]
                        .filter(el => !el.classList.contains('skip-link') && el.getClientRects().length)
                        .map(el => { const r = el.getBoundingClientRect(); return {name: el.id || el.textContent.trim(), width: r.width, height: r.height}; })
                        .filter(box => box.width < 44 || box.height < 44)
                    })""")
                    assert not layout["overflow"], (width, layout)
                    assert not layout["smallControls"], (width, layout)
                    assert not errors, (width, errors)
                    assert not external, (width, external)
                    context.close()
                    passed.append(f"viewport-{width}")
                    print(f"PASS viewport {width} × {height}: no overflow, 44px controls, clean network")

                context = browser.new_context(java_script_enabled=False, viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
                page = context.new_page()
                page.goto(local_url, wait_until="networkidle")
                assert page.locator("h1").is_visible()
                assert page.locator("#metodika-title").is_visible()
                assert not page.locator("#share-button").is_visible()
                assert page.locator("#permalink").is_visible()
                details = page.locator("#prasata details").first
                details.locator("summary").click()
                assert details.get_attribute("open") is not None
                assert details.locator("blockquote").first.is_visible()
                context.close()
                passed.append("no-js")
                print("PASS no-JS: full content, permalink and native details")

                context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
                page = context.new_page()
                page.goto(local_url, wait_until="networkidle")
                summary = page.locator("#prasata summary").first
                summary.click()
                assert page.locator("#prasata details").first.get_attribute("open") is not None
                summary.focus()
                page.keyboard.press("Space")
                assert page.locator("#prasata details").first.get_attribute("open") is None
                focus = summary.evaluate("el => ({width: getComputedStyle(el).outlineWidth, style: getComputedStyle(el).outlineStyle})")
                assert focus == {"width": "3px", "style": "solid"}, focus
                context.close()
                passed.append("details-keyboard")
                print("PASS details and keyboard focus")

                context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, reduced_motion="reduce")
                page = context.new_page()
                page.goto(local_url, wait_until="networkidle")
                motion = page.evaluate("""() => ({
                  matches: matchMedia('(prefers-reduced-motion: reduce)').matches,
                  scroll: getComputedStyle(document.documentElement).scrollBehavior,
                  animations: document.getAnimations().length
                })""")
                assert motion == {"matches": True, "scroll": "auto", "animations": 0}, motion
                context.close()
                passed.append("reduced-motion")
                print("PASS reduced motion")

                context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
                page = context.new_page()
                page.add_init_script("""
                  window.__copiedText = null;
                  Object.defineProperty(navigator, 'share', {configurable:true, value:undefined});
                  Object.defineProperty(navigator, 'clipboard', {configurable:true, value:{writeText:async text => { window.__copiedText=text; }}});
                """)
                page.goto(local_url, wait_until="networkidle")
                page.locator("#share-button").click()
                page.wait_for_function("window.__copiedText !== null", timeout=4000)
                copied = page.evaluate("window.__copiedText")
                assert copied == REPORT_URL, copied
                assert "zkopírovaný" in page.locator("#share-status").inner_text()
                assert not page.locator("#share-button").is_disabled()
                context.close()
                passed.append("clipboard")
                print("PASS clipboard sharing uses canonical permalink")

                context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
                page = context.new_page()
                page.add_init_script("""
                  window.__shareData = null;
                  Object.defineProperty(navigator, 'share', {configurable:true, value:async data => { window.__shareData=data; }});
                """)
                page.goto(local_url, wait_until="networkidle")
                page.locator("#share-button").click()
                page.wait_for_function("window.__shareData !== null", timeout=4000)
                shared = page.evaluate("window.__shareData")
                assert shared["url"] == REPORT_URL, shared
                assert "na cestě" in page.locator("#share-status").inner_text()
                context.close()
                passed.append("native-share")
                print("PASS native sharing")

                context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
                page = context.new_page()
                page.add_init_script("""
                  window.__copyCalls = 0;
                  Object.defineProperty(navigator, 'share', {configurable:true, value:async () => { throw new DOMException('Cancelled','AbortError'); }});
                  Object.defineProperty(navigator, 'clipboard', {configurable:true, value:{writeText:async () => { window.__copyCalls++; }}});
                """)
                page.goto(local_url, wait_until="networkidle")
                page.locator("#share-button").click()
                page.wait_for_function("document.getElementById('share-status').textContent.includes('zrušené')")
                assert page.evaluate("window.__copyCalls") == 0
                assert not page.locator("#share-button").is_disabled()
                context.close()
                passed.append("share-abort")
                print("PASS share cancellation does not copy")

                context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
                page = context.new_page()
                page.add_init_script("""
                  Object.defineProperty(navigator, 'share', {configurable:true, value:async () => { throw new DOMException('Denied','NotAllowedError'); }});
                  Object.defineProperty(navigator, 'clipboard', {configurable:true, value:{writeText:async () => { throw new Error('Denied'); }}});
                """)
                page.goto(local_url, wait_until="networkidle")
                page.locator("#share-button").click()
                page.wait_for_function("document.activeElement.id === 'permalink'", timeout=4000)
                selection = page.locator("#permalink").evaluate("el => [el.selectionStart, el.selectionEnd]")
                assert selection == [0, len(REPORT_URL)], selection
                assert "označený" in page.locator("#share-status").inner_text()
                context.close()
                passed.append("manual-fallback")
                print("PASS manual fallback focuses and selects full permalink")
            finally:
                browser.close()
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)

    print(f"BROWSER SMOKE OK: {len(passed)} scenarios, mutation={args.mutation}")


if __name__ == "__main__":
    main()
