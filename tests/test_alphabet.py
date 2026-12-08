#!/usr/bin/env python3
"""End-to-end Playwright smoke test for softwear-lab/bitmap-alphabet-chart."""

import http.server
import socketserver
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(REPO_ROOT), **kwargs)

    def log_message(self, format, *args):
        pass


def run_suite() -> int:
    httpd = socketserver.TCPServer(("127.0.0.1", 0), QuietHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()

    failures = []
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(viewport={"width": 1440, "height": 900})
            page_errors = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))

            page.goto(f"http://127.0.0.1:{port}/index.html", wait_until="networkidle")

            # 1. Renders default chart & Brother grid canvas
            dim_text = page.inner_text("#export-dim-note")
            assert "1-bit" in dim_text and "×" in dim_text, f"Unexpected dim readout: {dim_text!r}"
            assert page.locator("#chart-canvas").bounding_box()["width"] > 100
            print(f"[PASS] Default chart rendered ({dim_text})")

            # 2. Polish diacritics + multiline typing + font switch
            page.fill("#text-input", "Żółć\nGęślą")
            page.dispatch_event("#text-input", "input")
            page.wait_for_timeout(150)
            assert page.locator("#missing-char-warn").evaluate("el => el.classList.contains('hidden')"), "Polish diacritics should all resolve cleanly"
            page.click(".font-card[data-font='crossbar-lower-11']")
            page.wait_for_timeout(150)
            assert page.inner_text("#glyph-count-badge").strip() == "35"
            print("[PASS] Polish diacritics & font preset switch (script-italic-11 -> crossbar-lower-11)")

            # 3. View switch (Knit Gauge 4:3) + Floats overlay + KH-930 mirror preview
            page.click(".view-btn[data-view='knit']")
            page.wait_for_timeout(120)
            page.click(".view-btn[data-view='grid']")
            page.check("#chk-show-floats")
            page.wait_for_timeout(120)
            assert page.is_visible("#float-warning-pill"), "Float pill should show when Floats checked"
            page.check("#chk-preview-mirror")
            page.wait_for_timeout(120)
            print(f"[PASS] Knit Gauge view, Floats overlay ({page.inner_text('#float-warning-pill')!r}) & Mirror preview")

            # 4. EN / PL toggle + theme toggle
            page.click("#lang-toggle-btn")
            page.wait_for_timeout(100)
            assert "Pobierz" in page.inner_text("#btn-download-png")
            page.click("#lang-toggle-btn")
            page.wait_for_timeout(100)
            assert "Download" in page.inner_text("#btn-download-png")
            print("[PASS] EN / PL language toggle")

            # 5. Embedded mode (?embed=1) + Open in Chart Generator handoff
            page.goto(f"http://127.0.0.1:{port}/index.html?embed=1", wait_until="networkidle")
            assert page.is_visible("#btn-send-to-chartgen"), "Handoff button should show in embed mode"
            page.evaluate("""() => {
                window.__lastHandoff = null;
                window.addEventListener('message', (e) => {
                    if (e.data && e.data.type === 'open-in-chart-generator') window.__lastHandoff = e.data;
                });
            }""")
            page.click("#btn-send-to-chartgen")
            page.wait_for_timeout(150)
            handoff = page.evaluate("() => window.__lastHandoff")
            assert handoff and handoff.get("dataUrl", "").startswith("data:image/png") and handoff.get("cols", 0) > 10
            print(f"[PASS] Embedded mode & Chart Generator handoff ({handoff['cols']}x{handoff['rows']})")

            if page_errors:
                failures.append(f"Page errors: {page_errors}")
            browser.close()
    finally:
        httpd.shutdown()

    if failures:
        print("\nFAILURES:", failures)
        return 1
    print("\nALL BITMAP ALPHABET CHART TESTS PASSED!")
    return 0


if __name__ == "__main__":
    sys.exit(run_suite())
