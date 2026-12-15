"""Tier 3 E2E Pairwise Cross-Book & Bit-for-Bit Parity Tests (T3-01 through T3-03)."""

from __future__ import annotations

import io
import tempfile
from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
from PIL import Image

from .common import (
    ALL_11_BOOKS,
    TestResult,
    cli_compose,
    get_ws_repo,
    list_ws_font_dirs,
    load_bac_module,
    load_progress,
    parse_dim_note,
    parse_fonts_data_js,
    pick_probe_text,
    pick_representative_preset,
    playwright_session,
    resolve_presets_by_book,
    run_test_case,
    validate_svg_xml,
)


def _require_all_11_books() -> Tuple[Dict[str, Dict], Dict[str, List[str]]]:
    _, fonts_db = parse_fonts_data_js()
    progress = load_progress()
    by_book = resolve_presets_by_book(fonts_db, progress)
    missing_books = [book for book in ALL_11_BOOKS if not by_book.get(book)]
    assert not missing_books, (
        f"Missing installed presets for {len(missing_books)}/11 digitized book(s): {missing_books} "
        f"(present: {[b for b in ALL_11_BOOKS if by_book.get(b)]})"
    )
    return fonts_db, by_book


def _test_t3_01_cli_pairwise_11_books() -> str:
    fonts_db, by_book = _require_all_11_books()
    combos = [
        ("left", 1.25),
        ("center", 1.35),
        ("right", 1.50),
    ]
    checked: List[str] = []

    with tempfile.TemporaryDirectory(prefix="e2e_t3_01_") as tmp_str:
        tmp_root = Path(tmp_str)
        for idx, book in enumerate(ALL_11_BOOKS):
            pid = pick_representative_preset(by_book[book], fonts_db)
            glyph_keys = list(fonts_db[pid]["glyphs"].keys())
            probe = pick_probe_text(glyph_keys, max_chars=4, multiline=True)
            align, gauge_aspect = combos[idx % len(combos)]

            out_dir = tmp_root / book
            out_dir.mkdir(parents=True, exist_ok=True)
            proc, data = cli_compose(
                pid,
                probe,
                out_dir,
                extra_args=[
                    "--align",
                    align,
                    "--gauge-aspect",
                    str(gauge_aspect),
                    "--stem",
                    book.replace("-", "_"),
                ],
            )
            assert proc.returncode == 0 and data is not None, (
                f"{book} ({pid}): compose failed (rc={proc.returncode}): {proc.stderr.strip()}"
            )
            assert data.get("verified_bit_exact") is True, f"{book} ({pid}): verified_bit_exact != True"

            stats = data["stats"]
            w_sts = int(stats["width"])
            h_sts = int(stats["height"])
            fg_sts = int(stats["foreground_stitches"])
            outputs = data["outputs"]

            # 1-bit PNG & exact horizontal mirror
            with Image.open(outputs["1bit_png"]) as im_bmp, Image.open(outputs["mirrored_1bit_png"]) as im_mir:
                assert im_bmp.mode == "1", f"{book} ({pid}): 1bit_png mode={im_bmp.mode!r}"
                assert im_mir.mode == "1", f"{book} ({pid}): mirrored_1bit_png mode={im_mir.mode!r}"
                assert im_bmp.size == (w_sts, h_sts), f"{book} ({pid}): 1bit size {im_bmp.size} != {(w_sts, h_sts)}"
                assert im_mir.size == (w_sts, h_sts), f"{book} ({pid}): mir size {im_mir.size} != {(w_sts, h_sts)}"
                arr_bmp = np.asarray(im_bmp)
                arr_mir = np.asarray(im_mir)
                assert np.array_equal(arr_mir, np.fliplr(arr_bmp)), (
                    f"{book} ({pid}): 1bit_mirrored.png is not exact horizontal mirror of 1bit.png"
                )

            # Gauge aspect PNG dimensions (cell_h=14, cell_w=max(8, round(14*aspect)))
            expected_cell_w = max(8, int(round(14 * gauge_aspect)))
            expected_cell_h = 14
            assert expected_cell_w > expected_cell_h, "Test config must enforce cell_w > cell_h"
            with Image.open(outputs["gauge_chart_png"]) as im_gauge:
                expected_size = (64 + expected_cell_w * w_sts, 68 + expected_cell_h * h_sts)
                assert im_gauge.size == expected_size, (
                    f"{book} ({pid}): gauge_chart_png size {im_gauge.size} != expected {expected_size} "
                    f"(aspect={gauge_aspect})"
                )

            # Valid XML SVG with matching stitch <rect> counts
            svg_text = Path(outputs["chart_svg"]).read_text(encoding="utf-8")
            validate_svg_xml(
                svg_text,
                expected_total_cells=w_sts * h_sts,
                expected_fg_cells=fg_sts,
            )
            checked.append(f"{book}:{pid}({align},a={gauge_aspect})")

    return f"All 11 digitized books passed CLI pairwise matrix: {', '.join(checked[:4])} (+{len(checked)-4} more)"


def _test_t3_02_playwright_pairwise_11_books() -> str:
    fonts_db, by_book = _require_all_11_books()
    checked: List[str] = []

    with playwright_session() as (page, page_errors, _):
        # Expand Export Options drawer once for BMP / SVG / Export Mirror checks
        page.click("#export-options-details > summary")

        for idx, book in enumerate(ALL_11_BOOKS):
            pid = pick_representative_preset(by_book[book], fonts_db)
            glyph_keys = list(fonts_db[pid]["glyphs"].keys())
            probe = pick_probe_text(glyph_keys, max_chars=4, multiline=True)

            card = page.locator(f".font-card[data-font='{pid}']")
            card.click()
            assert card.get_attribute("aria-pressed") == "true", f"{book} ({pid}): card did not activate"

            page.fill("#text-input", probe)
            page.dispatch_event("#text-input", "input")

            assert page.locator("#missing-char-warn").evaluate("el => el.classList.contains('hidden')"), (
                f"{book} ({pid}): unexpected missing-char warning for valid probe {probe!r}"
            )
            w_sts, h_sts = parse_dim_note(page.inner_text("#export-dim-note"))
            assert w_sts > 0 and h_sts > 0, f"{book} ({pid}): invalid dim note ({w_sts}x{h_sts})"

            bbox = page.locator("#chart-canvas").bounding_box()
            assert bbox and bbox["width"] > 0 and bbox["height"] > 0, (
                f"{book} ({pid}): canvas has zero bounding box: {bbox}"
            )

            # Font info modal check
            page.click("#btn-font-info")
            assert page.is_visible("#font-info-modal"), f"{book} ({pid}): font info modal did not open"
            assert page.inner_text("#font-info-id").strip() == pid, f"{book} ({pid}): wrong #font-info-id"
            src_text = page.inner_text("#font-info-source").strip()
            lic_text = page.inner_text("#font-info-license").strip()
            assert src_text, f"{book} ({pid}): empty #font-info-source"
            assert lic_text, f"{book} ({pid}): empty #font-info-license"
            page.keyboard.press("Escape")
            assert not page.is_visible("#font-info-modal"), f"{book} ({pid}): modal did not close on Escape"

            # Pairwise interactive toggles across books
            page.click(".view-btn[data-view='knit']")
            knit_bbox = page.locator("#chart-canvas").bounding_box()
            assert knit_bbox and knit_bbox["width"] > 0, f"{book} ({pid}): knit view canvas collapsed"
            page.click(".view-btn[data-view='grid']")

            page.check("#chk-show-floats")
            assert page.is_visible("#float-warning-pill"), f"{book} ({pid}): float pill hidden when checked"
            page.uncheck("#chk-show-floats")

            page.check("#chk-preview-mirror")
            page.uncheck("#chk-preview-mirror")

            if idx % 3 == 0:
                page.click("#lang-toggle-btn")
                assert page.evaluate("() => document.documentElement.lang") == "pl", (
                    f"{book} ({pid}): EN->PL language toggle failed"
                )
                page.click("#lang-toggle-btn")
                assert page.evaluate("() => document.documentElement.lang") == "en", (
                    f"{book} ({pid}): PL->EN language toggle failed"
                )

            # Export un-mirrored 1-bit BMP
            if page.is_checked("#chk-export-mirror"):
                page.uncheck("#chk-export-mirror")
            with page.expect_download() as dl_unmir:
                page.click("#btn-download-bmp")
            unmir_bytes = Path(dl_unmir.value.path()).read_bytes()
            with Image.open(io.BytesIO(unmir_bytes)) as im_unmir:
                assert im_unmir.format == "BMP" and im_unmir.mode == "1", (
                    f"{book} ({pid}): expected 1-bit BMP, got {im_unmir.format}/{im_unmir.mode}"
                )
                assert im_unmir.size == (w_sts, h_sts), (
                    f"{book} ({pid}): BMP size {im_unmir.size} != {(w_sts, h_sts)}"
                )
                arr_unmir = np.asarray(im_unmir)

            # Export mirrored 1-bit BMP & verify exact horizontal mirror
            page.check("#chk-export-mirror")
            with page.expect_download() as dl_mir:
                page.click("#btn-download-bmp")
            assert dl_mir.value.suggested_filename.endswith("_kh930_mirror.bmp"), (
                f"{book} ({pid}): unexpected mirrored BMP filename {dl_mir.value.suggested_filename!r}"
            )
            mir_bytes = Path(dl_mir.value.path()).read_bytes()
            with Image.open(io.BytesIO(mir_bytes)) as im_mir:
                assert im_mir.format == "BMP" and im_mir.mode == "1", (
                    f"{book} ({pid}): mirrored BMP format/mode={im_mir.format}/{im_mir.mode}"
                )
                assert im_mir.size == (w_sts, h_sts), (
                    f"{book} ({pid}): mirrored BMP size {im_mir.size} != {(w_sts, h_sts)}"
                )
                arr_mir = np.asarray(im_mir)
            assert np.array_equal(arr_mir, np.fliplr(arr_unmir)), (
                f"{book} ({pid}): mirrored BMP pixels do not match np.fliplr(unmirrored BMP)"
            )
            page.uncheck("#chk-export-mirror")

            # Export Chart SVG & validate XML + foreground stitch rect count
            with page.expect_download() as dl_svg:
                page.click("#btn-download-svg")
            svg_text = Path(dl_svg.value.path()).read_text(encoding="utf-8")
            # Foreground stitches in 1-bit BMP are pixel 0 (False in bool array)
            expected_fg = int((arr_unmir == 0).sum())
            validate_svg_xml(svg_text, expected_fg_cells=expected_fg)

            checked.append(f"{book}:{pid}")

        assert not page_errors, f"Playwright pageerror(s): {page_errors}"

    return f"All 11 digitized books passed Playwright UI/Modal/Toggles/BMP+Mirror+SVG ({len(checked)} books)"


def _test_t3_03_bit_for_bit_glyph_parity() -> str:
    ws = get_ws_repo()
    bac = load_bac_module()
    ws_ids = list_ws_font_dirs(ws)
    _, fonts_db = parse_fonts_data_js()

    assert set(ws_ids) == set(fonts_db.keys()), (
        f"Preset set mismatch: tools/fonts({len(ws_ids)}) vs fonts-data.js({len(fonts_db)})"
    )

    mismatches: List[str] = []
    glyph_count = 0
    for pid in ws_ids:
        pdir = ws / "tools" / "fonts" / pid
        fg, _ = bac.load_binary_source(pdir / "sheet.pbm")
        gmap, _ = bac.build_glyph_map(fg, glyph_boxes_path=pdir / "glyph_boxes.json")
        js_glyphs = fonts_db[pid].get("glyphs", {})

        if set(gmap.keys()) != set(js_glyphs.keys()):
            mismatches.append(
                f"{pid}: key mismatch py-js={sorted(set(gmap) - set(js_glyphs))[:5]} "
                f"js-py={sorted(set(js_glyphs) - set(gmap))[:5]}"
            )
            continue

        for ch, g in gmap.items():
            glyph_count += 1
            jg = js_glyphs[ch]
            py_rows = ["".join("1" if px else "0" for px in row) for row in g["bmp"]]
            if (
                jg.get("w") != int(g["w"])
                or jg.get("h") != int(g["h"])
                or jg.get("topRel") != int(g["top_rel"])
                or jg.get("botRel") != int(g["bot_rel"])
                or jg.get("rows") != py_rows
            ):
                mismatches.append(
                    f"{pid}[{ch!r}]: mismatch (py=({g['w']}x{g['h']}, {g['top_rel']}..{g['bot_rel']}) "
                    f"vs js=({jg.get('w')}x{jg.get('h')}, {jg.get('topRel')}..{jg.get('botRel')}) or rows differ)"
                )
                if len(mismatches) >= 8:
                    break
        if len(mismatches) >= 8:
            break

    assert not mismatches, f"Bit-for-bit glyph map parity failures: " + "; ".join(mismatches)
    return f"100% bit-for-bit glyph parity across all {len(ws_ids)} presets ({glyph_count} glyphs)"


def run_tier3() -> List[TestResult]:
    cases = [
        ("T3-01", "CLI pairwise matrix across all 11 digitized books", _test_t3_01_cli_pairwise_11_books),
        ("T3-02", "Playwright UI/Modal/Toggles/BMP+SVG matrix across all 11 books", _test_t3_02_playwright_pairwise_11_books),
        ("T3-03", "Bit-for-bit CLI <-> window.BITMAP_FONTS glyph parity (100%)", _test_t3_03_bit_for_bit_glyph_parity),
    ]
    return [run_test_case(tid, 3, name, fn) for tid, name, fn in cases]
