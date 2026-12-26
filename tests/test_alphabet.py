#!/usr/bin/env python3
"""End-to-end Playwright smoke & export test for softwear-lab/bitmap-alphabet-chart."""

import http.server
import io
import socketserver
import sys
import threading
from pathlib import Path
from PIL import Image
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
            page = browser.new_page(viewport={"width": 1440, "height": 900}, accept_downloads=True)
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
            for fk, expected_cnt in [
                ("priscilla-script-lower-7", "36"),
                ("priscilla-block-lower-7", "36"),
                ("priscilla-simple-caps-7", "36"),
                ("priscilla-block-caps-8", "36"),
                ("priscilla-eleven-mesh-11", "35"),
                ("dillmont-holbein-caps-7", "47"),
                ("dillmont-gothic-lower-7", "46"),
                ("dillmont-gothic-caps-10", "36"),
            ]:
                page.click(f".font-card[data-font='{fk}']")
                page.wait_for_timeout(100)
                assert page.inner_text("#glyph-count-badge").strip() == expected_cnt, f"Unexpected glyph count for {fk}"
                assert page.locator("#missing-char-warn").evaluate("el => el.classList.contains('hidden')"), f"Polish diacritics should resolve cleanly in {fk}"

            # 2b. Font Source & License info modal (on active Priscilla font)
            page.click(".font-card[data-font='priscilla-eleven-mesh-11']")
            page.wait_for_timeout(100)
            page.click("#btn-font-info")
            page.wait_for_timeout(100)
            assert page.is_visible("#font-info-modal"), "Font Source & License modal did not open"
            src_html = page.inner_html("#font-info-source")
            lic_text = page.inner_text("#font-info-license")
            assert "https://archive.org/details/PriscillaJuniorsCrossStitchBook" in src_html, f"Missing Archive.org source link: {src_html}"
            assert "Public Domain" in lic_text and "CC0 1.0" in lic_text, f"Missing license details: {lic_text}"
            page.keyboard.press("Escape")
            page.wait_for_timeout(100)
            assert not page.is_visible("#font-info-modal"), "Esc did not close Font Source modal"
            print("[PASS] Font Source & License info modal verified (Archive.org + Public Domain / CC0 1.0)")

            page.click(".font-card[data-font='dillmont-gothic-lower-7']")
            page.wait_for_timeout(100)
            print("[PASS] Polish diacritics & public-domain font presets verified (incl. 5 Priscilla + 3 Dillmont Tafel 10 fonts)")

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

            # 4. 2-Tab Help Modal via '?' shortcut & Esc close
            page.locator("body").click(position={"x": 10, "y": 10})
            page.keyboard.press("?")
            page.wait_for_timeout(120)
            assert page.is_visible("#help-modal"), "'?' shortcut did not open Help modal"
            page.click(".help-tab-btn[data-help-tab='tips']")
            page.wait_for_timeout(100)
            assert page.is_visible("#help-panel-tips"), "Shortcuts & Tips tab did not activate"
            page.keyboard.press("Escape")
            page.wait_for_timeout(100)
            assert not page.is_visible("#help-modal"), "Esc did not close Help modal"
            print("[PASS] 2-Tab Help Modal (? shortcut, Shortcuts & Tips tab, Esc close)")

            # 5. Export options drawer: Mirror KH-930 + True 1-bit BMP verified via PIL + Visual Grid PNG + Chart SVG
            page.click("#export-options-details > summary")
            page.wait_for_timeout(120)
            page.check("#chk-export-mirror")
            with page.expect_download() as dl_bmp:
                page.click("#btn-download-bmp")
            bmp_dl = dl_bmp.value
            assert bmp_dl.suggested_filename.endswith("_kh930_mirror.bmp"), f"Unexpected BMP filename: {bmp_dl.suggested_filename}"
            bmp_bytes = Path(bmp_dl.path()).read_bytes()
            im_bmp = Image.open(io.BytesIO(bmp_bytes))
            assert im_bmp.format == "BMP" and im_bmp.mode == "1", f"Expected 1-bit BMP, got format={im_bmp.format} mode={im_bmp.mode}"
            print(f"[PASS] True 1-bit BMP export verified with PIL ({im_bmp.size[0]}x{im_bmp.size[1]}, mode={im_bmp.mode}, {bmp_dl.suggested_filename})")

            with page.expect_download() as dl_svg:
                page.click("#btn-download-svg")
            svg_text = Path(dl_svg.value.path()).read_text(encoding="utf-8")
            assert svg_text.startswith("<svg") and "</svg>" in svg_text
            print(f"[PASS] Numbered Chart SVG export ({dl_svg.value.suggested_filename})")

            page.click(".seg-btn[data-png-style='grid']")
            page.wait_for_timeout(100)
            with page.expect_download() as dl_grid:
                page.click("#btn-download-png")
            im_grid = Image.open(dl_grid.value.path())
            assert im_grid.width > im_bmp.width * 8, f"Visual Grid PNG should be upscaled numbered grid, got {im_grid.size}"
            print(f"[PASS] Visual Grid PNG export ({im_grid.size[0]}x{im_grid.size[1]})")

            # 6. EN / PL toggle
            page.click("#lang-toggle-btn")
            page.wait_for_timeout(100)
            assert "Pobierz" in page.inner_text("#btn-download-png")
            page.click("#lang-toggle-btn")
            page.wait_for_timeout(100)
            assert "Download" in page.inner_text("#btn-download-png")
            print("[PASS] EN / PL language toggle")

            # 6b. Expanded zoom (15% - 600%), category filter & preview prev/next arrows
            for _ in range(5):
                page.click("#btn-zoom-out")
            assert page.inner_text("#zoom-val").strip() == "15%", f"Expected 15% min zoom, got {page.inner_text('#zoom-val')}"
            page.click("#zoom-val")
            assert page.inner_text("#zoom-val").strip() == "100%"
            for _ in range(8):
                page.click("#btn-zoom-in")
            assert page.inner_text("#zoom-val").strip() == "600%", f"Expected 600% max zoom, got {page.inner_text('#zoom-val')}"
            page.click("#zoom-val")

            total_cards = page.locator("#font-selector .font-card:not(.is-filtered-out)").count()
            assert total_cards >= 50, f"Expected >=50 visible font cards in All view, got {total_cards}"
            page.click("#font-cat-pills .cat-pill[data-cat='gothic']")
            gothic_cards = page.locator("#font-selector .font-card:not(.is-filtered-out)").count()
            assert 0 < gothic_cards < total_cards, f"Expected gothic subset, got {gothic_cards}/{total_cards}"
            page.click("#font-cat-pills .cat-pill[data-cat='all']")
            assert page.locator("#font-selector .font-card:not(.is-filtered-out)").count() == total_cards

            before_font = page.locator("#font-selector .font-card.active").get_attribute("data-font")
            page.click("#btn-font-next")
            page.wait_for_timeout(80)
            after_next = page.locator("#font-selector .font-card.active").get_attribute("data-font")
            assert after_next != before_font, "Preview Next button should switch active font"
            page.click("#btn-font-prev")
            page.wait_for_timeout(80)
            after_prev = page.locator("#font-selector .font-card.active").get_attribute("data-font")
            assert after_prev == before_font, "Preview Prev button should restore previous font"
            print(f"[PASS] Expanded zoom (15%-600%), category filter ({gothic_cards}/{total_cards} gothic), & preview prev/next arrows")

            # 7. Embedded mode (?embed=1) + Open in Chart Generator handoff
            page.goto(f"http://127.0.0.1:{port}/index.html?embed=1", wait_until="networkidle")
            assert page.is_visible("#btn-send-to-chartgen"), "Handoff button should show in embed mode"
            assert page.is_visible("#btn-help"), "Footer Help button should stay visible in embed mode"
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
            print(f"[PASS] Embedded mode, footer Help & Chart Generator handoff ({handoff['cols']}x{handoff['rows']})")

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
