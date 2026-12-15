"""Tier 4 E2E Real-World Machine-Knitting & Cross-Stitch Workflow Scenarios (T4-01 through T4-06)."""

from __future__ import annotations

import base64
import io
import tempfile
from pathlib import Path
from typing import Dict, List

import numpy as np
from PIL import Image

from .common import (
    ALL_11_BOOKS,
    TestResult,
    audit_floats_direct,
    cli_compose,
    get_web_repo,
    get_ws_repo,
    list_ws_font_dirs,
    load_progress,
    normalize_indices,
    parse_dim_note,
    parse_fonts_data_js,
    pick_probe_text,
    pick_representative_preset,
    playwright_session,
    resolve_presets_by_book,
    run_test_case,
    sha256_file,
    validate_svg_xml,
)


def _test_t4_01_monogram_banner() -> str:
    _, fonts_db = parse_fonts_data_js()
    # Select a large display capital preset supporting A, B, C (preferring dillmont-* or priscilla-netting-*)
    candidates = [
        pid
        for pid, entry in fonts_db.items()
        if all(ch in entry.get("glyphs", {}) for ch in ("A", "B", "C"))
    ]
    assert candidates, "No preset found supporting 'A', 'B', 'C' for monogram banner"

    def _cap_height(pid: str) -> int:
        meta = fonts_db[pid].get("meta", {})
        for k in ("cap_height", "ascender_height", "max_ascender_height"):
            if isinstance(meta.get(k), (int, float)):
                return int(meta[k])
        return max(g["h"] for g in fonts_db[pid]["glyphs"].values())

    preferred = [
        pid for pid in candidates if pid.startswith(("dillmont-", "priscilla-netting-"))
    ]
    pool = preferred or candidates
    preset_id = sorted(pool, key=lambda p: (-_cap_height(p), p))[0]

    with tempfile.TemporaryDirectory(prefix="e2e_t4_01_") as tmp_str:
        tmp_root = Path(tmp_str)
        p_base, d_base = cli_compose(
            preset_id,
            "A B C",
            tmp_root / "base",
            extra_args=[
                "--align", "center", "--space-width", "4",
                "--pad-x", "0", "--pad-y", "0", "--stem", "mono_base",
            ],
        )
        assert p_base.returncode == 0 and d_base is not None, f"Base CLI compose failed: {p_base.stderr}"
        p_pad, d_pad = cli_compose(
            preset_id,
            "A B C",
            tmp_root / "pad",
            extra_args=[
                "--align", "center", "--space-width", "4",
                "--pad-x", "2", "--pad-y", "2", "--stem", "mono_pad",
            ],
        )
        assert p_pad.returncode == 0 and d_pad is not None, f"Padded CLI compose failed: {p_pad.stderr}"
        assert d_pad.get("verified_bit_exact") is True, "Monogram banner CLI compose not bit-exact"

        bw, bh = int(d_base["stats"]["width"]), int(d_base["stats"]["height"])
        pw, ph = int(d_pad["stats"]["width"]), int(d_pad["stats"]["height"])
        assert (pw, ph) == (bw + 4, bh + 4), (
            f"Expected pad-x=2, pad-y=2 dimensions {(bw+4, bh+4)}, got {(pw, ph)}"
        )
        svg_cli = Path(d_pad["outputs"]["chart_svg"]).read_text(encoding="utf-8")
        validate_svg_xml(
            svg_cli,
            expected_total_cells=pw * ph,
            expected_fg_cells=int(d_pad["stats"]["foreground_stitches"]),
        )

    # Web UI visual grid PNG + SVG export
    with playwright_session() as (page, page_errors, _):
        page.locator(f".font-card[data-font='{preset_id}']").click()
        page.fill("#text-input", "A B C")
        page.dispatch_event("#text-input", "input")

        page.click("#fine-tune-details > summary")
        page.fill("#input-pad-x", "0")
        page.dispatch_event("#input-pad-x", "input")
        page.fill("#input-pad-y", "0")
        page.dispatch_event("#input-pad-y", "input")
        web_bw, web_bh = parse_dim_note(page.inner_text("#export-dim-note"))
        assert (web_bw, web_bh) == (bw, bh), (
            f"Web UI unpadded dims {(web_bw, web_bh)} != CLI unpadded dims {(bw, bh)}"
        )

        page.fill("#input-pad-x", "2")
        page.dispatch_event("#input-pad-x", "input")
        page.fill("#input-pad-y", "2")
        page.dispatch_event("#input-pad-y", "input")

        web_w, web_h = parse_dim_note(page.inner_text("#export-dim-note"))
        assert (web_w, web_h) == (pw, ph), (
            f"Web UI padded dims {(web_w, web_h)} != CLI padded dims {(pw, ph)}"
        )

        page.click("#export-options-details > summary")
        page.click("#png-style-switch .seg-btn[data-png-style='grid']")
        with page.expect_download() as dl_grid:
            page.click("#btn-download-png")
        with Image.open(dl_grid.value.path()) as im_grid:
            expected_grid_size = (50 + 16 * web_w, 44 + 16 * web_h)
            assert im_grid.size == expected_grid_size, (
                f"Visual Grid PNG size {im_grid.size} != expected {expected_grid_size}"
            )

        with page.expect_download() as dl_svg:
            page.click("#btn-download-svg")
        svg_web = Path(dl_svg.value.path()).read_text(encoding="utf-8")
        validate_svg_xml(svg_web, expected_fg_cells=int(d_pad["stats"]["foreground_stitches"]))
        assert not page_errors, f"Playwright pageerror(s): {page_errors}"

    return f"Monogram banner ({preset_id}, {pw}x{ph} padded) bit-exact CLI + Visual Grid PNG & SVG verified"


def _test_t4_02_baby_blanket_name_and_year() -> str:
    _, fonts_db = parse_fonts_data_js()
    # Select a vintage alphabet preset supporting 'A','N','M','Y' (or lowercase)
    alpha_pid = None
    for pid in sorted(fonts_db.keys()):
        if pid in ("script-italic-11", "crossbar-lower-11"):
            continue
        g = set(fonts_db[pid].get("glyphs", {}).keys())
        if {"A", "N"}.issubset(g) or {"a", "n"}.issubset(g):
            alpha_pid = pid
            break
    assert alpha_pid is not None, "No vintage alphabet preset found for blanket name"

    # Select a companion numeral preset supporting 0-9
    num_pid = None
    preferred_num = [
        pid
        for pid in sorted(fonts_db.keys())
        if set("0123456789").issubset(fonts_db[pid].get("glyphs", {}).keys())
        and any(k in pid for k in ("numeral", "brooks-numerals", "hertz", "dillmont", "priscilla-filet"))
    ]
    if preferred_num:
        num_pid = preferred_num[0]
    else:
        for pid in sorted(fonts_db.keys()):
            if set("0123456789").issubset(fonts_db[pid].get("glyphs", {}).keys()):
                num_pid = pid
                break
    assert num_pid is not None, "No companion numeral preset found supporting 0-9"

    name_text = "ANNA\nNANA" if "A" in fonts_db[alpha_pid]["glyphs"] else "anna\nnana"
    year_text = "1914"

    with tempfile.TemporaryDirectory(prefix="e2e_t4_02_") as tmp_str:
        tmp_root = Path(tmp_str)
        # First measure natural width to pick a valid KH-930 canvas width <= 200
        p0, d0 = cli_compose(alpha_pid, name_text, tmp_root / "probe", extra_args=["--stem", "probe"])
        assert p0.returncode == 0 and d0 is not None, f"Name probe failed: {p0.stderr}"
        canvas_w = max(80, min(200, int(d0["stats"]["width"]) + 10))
        assert canvas_w <= 200, f"Selected name preset exceeds 200 needles: {d0['stats']['width']}"

        p_name, d_name = cli_compose(
            alpha_pid,
            name_text,
            tmp_root / "name",
            extra_args=["--canvas-width", str(canvas_w), "--align", "center", "--gauge-aspect", "1.35", "--stem", "name"],
        )
        assert p_name.returncode == 0 and d_name is not None, f"Name compose failed: {p_name.stderr}"
        assert d_name.get("verified_bit_exact") is True
        assert d_name["stats"]["width"] == canvas_w
        assert d_name["stats"]["kh930_200_needle_ok"] is True

        p_year, d_year = cli_compose(
            num_pid,
            year_text,
            tmp_root / "year",
            extra_args=["--canvas-width", str(canvas_w), "--align", "center", "--gauge-aspect", "1.35", "--stem", "year"],
        )
        assert p_year.returncode == 0 and d_year is not None, f"Year compose failed: {p_year.stderr}"
        assert d_year.get("verified_bit_exact") is True
        assert d_year["stats"]["width"] == canvas_w
        assert d_year["stats"]["kh930_200_needle_ok"] is True

        for label, payload in (("name", d_name), ("year", d_year)):
            with Image.open(payload["outputs"]["gauge_chart_png"]) as im_g:
                assert im_g.mode == "RGB" and im_g.width > 0 and im_g.height > 0, (
                    f"{label} gauge_chart_png invalid: mode={im_g.mode} size={im_g.size}"
                )

    return f"Blanket name ({alpha_pid}) + year ({num_pid}) aligned to {canvas_w} sts, bit-exact & KH-930 OK"


def _test_t4_03_kh930_mirror_and_float_audit() -> str:
    _, fonts_db = parse_fonts_data_js()
    preset_id = next(
        (pid for pid in ("dmc-couture-caps-7", "priscilla-block-caps-8", "script-italic-11") if pid in fonts_db),
        sorted(fonts_db.keys())[0],
    )
    gkeys = list(fonts_db[preset_id]["glyphs"].keys())
    short_probe = pick_probe_text(gkeys, max_chars=8, multiline=True)
    # Build a guaranteed >200 needle string by repeating a wide glyph
    sample_ch = next((c for c in gkeys if c.isalnum()), gkeys[0])
    ch_w = int(fonts_db[preset_id]["glyphs"][sample_ch]["w"])
    repeat_n = max(30, (220 // max(1, ch_w + 1)) + 4)
    wide_probe = sample_ch * repeat_n

    with tempfile.TemporaryDirectory(prefix="e2e_t4_03_") as tmp_str:
        tmp_root = Path(tmp_str)
        p_ok, d_ok = cli_compose(preset_id, short_probe, tmp_root / "ok", extra_args=["--stem", "kh_ok"])
        assert p_ok.returncode == 0 and d_ok is not None, f"KH-930 ok compose failed: {p_ok.stderr}"
        assert d_ok.get("verified_bit_exact") is True
        assert d_ok["stats"]["kh930_200_needle_ok"] is True and d_ok["stats"]["width"] <= 200

        with Image.open(d_ok["outputs"]["1bit_png"]) as im1, Image.open(d_ok["outputs"]["mirrored_1bit_png"]) as im2:
            arr1 = np.asarray(im1)
            arr2 = np.asarray(im2)
            assert np.array_equal(arr2, np.fliplr(arr1)), "CLI mirrored PNG != np.fliplr(1bit PNG)"
            # 1bit.png uses black=0 for foreground, white=255 for background
            fg_grid = arr1 == 0
            long_cnt, max_bg, max_fg = audit_floats_direct(fg_grid, limit=5)
            assert long_cnt == d_ok["stats"]["long_float_count"], (
                f"Direct float audit count {long_cnt} != CLI stats {d_ok['stats']['long_float_count']}"
            )
            assert max_bg == d_ok["stats"]["max_bg_float"], (
                f"Direct max_bg {max_bg} != CLI stats {d_ok['stats']['max_bg_float']}"
            )
            assert max_fg == d_ok["stats"]["max_fg_float"], (
                f"Direct max_fg {max_fg} != CLI stats {d_ok['stats']['max_fg_float']}"
            )

        p_wide, d_wide = cli_compose(preset_id, wide_probe, tmp_root / "wide", extra_args=["--stem", "kh_wide"])
        assert p_wide.returncode == 0 and d_wide is not None, f"KH-930 wide compose failed: {p_wide.stderr}"
        assert d_wide["stats"]["width"] > 200 and d_wide["stats"]["kh930_200_needle_ok"] is False, (
            f"Expected wide chart >200 sts with kh930_200_needle_ok=False, got {d_wide['stats']}"
        )

    # Playwright UI checks: KH-930 warn/ok badge + floats + mirrored BMP pixel reversal
    with playwright_session() as (page, page_errors, _):
        page.locator(f".font-card[data-font='{preset_id}']").click()
        page.fill("#text-input", wide_probe)
        page.dispatch_event("#text-input", "input")
        assert page.locator("#kh930-pill").evaluate("el => el.classList.contains('warn')"), (
            f"Expected #kh930-pill.warn for wide string ({page.inner_text('#kh930-pill')!r})"
        )

        page.fill("#text-input", short_probe)
        page.dispatch_event("#text-input", "input")
        assert page.locator("#kh930-pill").evaluate("el => el.classList.contains('ok')"), (
            f"Expected #kh930-pill.ok for short string ({page.inner_text('#kh930-pill')!r})"
        )

        page.check("#chk-show-floats")
        assert page.is_visible("#float-warning-pill"), "#float-warning-pill not visible when Floats checked"

        page.click("#export-options-details > summary")
        if page.is_checked("#chk-export-mirror"):
            page.uncheck("#chk-export-mirror")
        with page.expect_download() as dl_a:
            page.click("#btn-download-bmp")
        with Image.open(io.BytesIO(Path(dl_a.value.path()).read_bytes())) as im_a:
            assert im_a.format == "BMP" and im_a.mode == "1"
            arr_a = np.asarray(im_a)

        page.check("#chk-export-mirror")
        with page.expect_download() as dl_b:
            page.click("#btn-download-bmp")
        with Image.open(io.BytesIO(Path(dl_b.value.path()).read_bytes())) as im_b:
            assert im_b.format == "BMP" and im_b.mode == "1"
            arr_b = np.asarray(im_b)
        assert np.array_equal(arr_b, np.fliplr(arr_a)), "Web UI mirrored BMP != np.fliplr(unmirrored BMP)"
        assert not page_errors, f"Playwright pageerror(s): {page_errors}"

    return (
        f"KH-930 ok/warn ({d_ok['stats']['width']} vs {d_wide['stats']['width']} sts), "
        f"float audit ({long_cnt} >5), & CLI/Web mirror BMP verified"
    )


def _test_t4_04_embed_multi_book_handoff() -> str:
    _, fonts_db = parse_fonts_data_js()
    progress = load_progress()
    by_book = resolve_presets_by_book(fonts_db, progress)
    available_books = [b for b in ALL_11_BOOKS if by_book.get(b)]
    assert len(available_books) >= 5, (
        f"Need presets from >= 5 digitized books for multi-book comparison, "
        f"found only {len(available_books)}: {available_books}"
    )

    # Pick 5 distinct books spread across the corpus
    preferred_order = ("dillmont", "kirchmaier", "toilette", "priscilla-filet", "variety")
    chosen_books = [b for b in preferred_order if b in available_books]
    for b in available_books:
        if len(chosen_books) >= 5:
            break
        if b not in chosen_books:
            chosen_books.append(b)

    verified_handoffs: List[str] = []
    with playwright_session(embed=True) as (page, page_errors, _):
        assert not page.is_visible(".app-header"), ".app-header must be hidden in ?embed=1 mode"
        assert page.is_visible("#btn-send-to-chartgen"), "#btn-send-to-chartgen must be visible in ?embed=1 mode"

        page.evaluate(
            """() => {
                window.__e2eHandoffs = [];
                window.addEventListener('message', (e) => {
                    if (e.data && e.data.type === 'open-in-chart-generator') {
                        window.__e2eHandoffs.push(e.data);
                    }
                });
            }"""
        )

        for idx, book in enumerate(chosen_books):
            pid = pick_representative_preset(by_book[book], fonts_db)
            probe = pick_probe_text(list(fonts_db[pid]["glyphs"].keys()), max_chars=3)
            page.locator(f".font-card[data-font='{pid}']").click()
            page.fill("#text-input", probe)
            page.dispatch_event("#text-input", "input")

            dim_w, dim_h = parse_dim_note(page.inner_text("#export-dim-note"))
            page.click("#btn-send-to-chartgen")
            page.wait_for_function(
                f"() => window.__e2eHandoffs.length >= {idx + 1}",
                timeout=5000,
            )
            msg = page.evaluate(f"() => window.__e2eHandoffs[{idx}]")
            assert msg["type"] == "open-in-chart-generator"
            assert msg.get("preferOriginal") is True, f"{pid}: preferOriginal={msg.get('preferOriginal')!r}"
            assert str(msg.get("filename", "")).endswith(".png"), f"{pid}: bad filename {msg.get('filename')!r}"
            assert (int(msg["cols"]), int(msg["rows"])) == (dim_w, dim_h), (
                f"{pid}: handoff dims {(msg['cols'], msg['rows'])} != readout {(dim_w, dim_h)}"
            )
            data_url = str(msg.get("dataUrl", ""))
            prefix = "data:image/png;base64,"
            assert data_url.startswith(prefix), f"{pid}: unexpected dataUrl prefix"
            raw_png = base64.b64decode(data_url[len(prefix) :])
            with Image.open(io.BytesIO(raw_png)) as im:
                assert im.size == (dim_w, dim_h), f"{pid}: decoded PNG size {im.size} != {(dim_w, dim_h)}"
                rgb = np.asarray(im.convert("RGB"))
                uniq = set(np.unique(rgb).tolist())
                assert uniq.issubset({0, 255}), f"{pid}: non-monochrome pixels in handoff PNG: {uniq}"
            verified_handoffs.append(f"{book}:{pid}({dim_w}x{dim_h})")

        assert not page_errors, f"Playwright pageerror(s): {page_errors}"

    return f"Verified ?embed=1 postMessage handoff across {len(verified_handoffs)} books: {', '.join(verified_handoffs)}"


def _test_t4_05_european_heritage_towel_chart() -> str:
    _, fonts_db = parse_fonts_data_js()
    progress = load_progress()

    # Resolve #5 dynamically from progress.json
    item5_preset = None
    for entry in progress.get("added", []):
        if 5 in normalize_indices(entry):
            item5_preset = entry.get("preset")
            break
    assert item5_preset and item5_preset in fonts_db, (
        f"Item #5 (dillmont-italic-lower-10) must be installed for heritage towel scenario (resolved={item5_preset!r})"
    )

    polish_text = "Żółć\nGęślą"
    item5_text = "krosno 1900."

    with tempfile.TemporaryDirectory(prefix="e2e_t4_05_") as tmp_str:
        tmp_root = Path(tmp_str)
        for pid, text in (
            ("script-italic-11", polish_text),
            ("priscilla-script-lower-7", polish_text),
            (item5_preset, item5_text),
        ):
            proc, data = cli_compose(pid, text, tmp_root / pid, extra_args=["--stem", "heritage"])
            assert proc.returncode == 0 and data is not None, (
                f"{pid}: CLI compose failed (rc={proc.returncode}): {proc.stderr.strip()}"
            )
            assert data.get("verified_bit_exact") is True, f"{pid}: verified_bit_exact != True"

    with playwright_session() as (page, page_errors, _):
        for pid, text in (
            ("script-italic-11", polish_text),
            ("priscilla-script-lower-7", polish_text),
            (item5_preset, item5_text),
        ):
            page.locator(f".font-card[data-font='{pid}']").click()
            page.fill("#text-input", text)
            page.dispatch_event("#text-input", "input")
            assert page.locator("#missing-char-warn").evaluate("el => el.classList.contains('hidden')"), (
                f"{pid}: unexpected #missing-char-warn for {text!r}"
            )
            w_sts, h_sts = parse_dim_note(page.inner_text("#export-dim-note"))
            assert w_sts > 0 and h_sts > 0

        # Toggle EN -> PL -> EN
        page.click("#lang-toggle-btn")
        assert page.evaluate("() => document.documentElement.lang") == "pl"
        assert "Pobierz" in page.inner_text("#btn-download-png")
        page.click("#lang-toggle-btn")
        assert page.evaluate("() => document.documentElement.lang") == "en"
        assert "Download" in page.inner_text("#btn-download-png")
        assert not page_errors, f"Playwright pageerror(s): {page_errors}"

    return f"Polish composites + #5 ({item5_preset}) + EN/PL toggle verified end-to-end"


def _test_t4_06_full_corpus_playwright_and_sha256_sweep() -> str:
    ws = get_ws_repo()
    web = get_web_repo()
    ws_ids = list_ws_font_dirs(ws)
    _, fonts_db = parse_fonts_data_js(web)

    assert ws_ids, "No installed presets found in tools/fonts/"
    assert set(ws_ids) == set(fonts_db.keys()), (
        f"tools/fonts({len(ws_ids)}) != fonts-data.js({len(fonts_db)})"
    )

    # Part A: Byte-for-byte SHA-256 preview.png parity across 100% of presets
    sha_mismatches: List[str] = []
    for pid in ws_ids:
        ws_prev = ws / "tools" / "fonts" / pid / "preview.png"
        web_prev = web / "previews" / f"{pid}.png"
        if not ws_prev.is_file() or not web_prev.is_file():
            sha_mismatches.append(f"{pid}: missing preview (ws={ws_prev.is_file()}, web={web_prev.is_file()})")
            continue
        if sha256_file(ws_prev) != sha256_file(web_prev):
            sha_mismatches.append(f"{pid}: preview.png SHA-256 mismatch between repos")
    assert not sha_mismatches, f"{len(sha_mismatches)} preview SHA-256 mismatch(es): {sha_mismatches[:6]}"

    # Part B: 100% Playwright round-trip sweep across every installed preset
    with playwright_session(web) as (page, page_errors, _):
        live_keys = sorted(page.evaluate("() => Object.keys(window.BITMAP_FONTS || {})"))
        assert live_keys == ws_ids, (
            f"Live window.BITMAP_FONTS keys ({len(live_keys)}) != tools/fonts ({len(ws_ids)})"
        )

        for pid in ws_ids:
            glyphs = fonts_db[pid]["glyphs"]
            probe = pick_probe_text(list(glyphs.keys()), max_chars=3)

            card = page.locator(f".font-card[data-font='{pid}']")
            card.click()
            page.fill("#text-input", probe)
            page.dispatch_event("#text-input", "input")

            badge = page.inner_text("#glyph-count-badge").strip()
            assert badge == str(len(glyphs)), (
                f"{pid}: #glyph-count-badge={badge!r} != expected {len(glyphs)}"
            )
            w_sts, h_sts = parse_dim_note(page.inner_text("#export-dim-note"))
            assert w_sts > 0 and h_sts > 0, f"{pid}: invalid dims ({w_sts}x{h_sts})"

            bbox = page.locator("#chart-canvas").bounding_box()
            assert bbox and bbox["width"] > 0 and bbox["height"] > 0, f"{pid}: empty canvas bbox"

            page.click("#btn-font-info")
            assert page.is_visible("#font-info-modal"), f"{pid}: modal failed to open"
            assert page.inner_text("#font-info-id").strip() == pid, f"{pid}: modal #font-info-id mismatch"
            page.keyboard.press("Escape")
            assert not page.is_visible("#font-info-modal"), f"{pid}: modal failed to close"

        assert not page_errors, f"Playwright pageerror(s): {page_errors}"

    return f"100% corpus sweep ({len(ws_ids)} presets): Playwright UI+Modal + SHA-256 preview parity OK"


def run_tier4() -> List[TestResult]:
    cases = [
        ("T4-01", "Vintage Sampler Monogram Banner (CLI + Web Grid PNG/SVG)", _test_t4_01_monogram_banner),
        ("T4-02", "Multi-Line Baby Blanket Name + Birth Year (KH-930 aligned)", _test_t4_02_baby_blanket_name_and_year),
        ("T4-03", "Brother KH-930 200-Needle Mirror + Fair Isle Float Audit", _test_t4_03_kh930_mirror_and_float_audit),
        ("T4-04", "Multi-Book Comparison & ?embed=1 Chart Generator Handoff", _test_t4_04_embed_multi_book_handoff),
        ("T4-05", "Multi-Script European Heritage Towel (Polish + #5 + EN/PL)", _test_t4_05_european_heritage_towel_chart),
        ("T4-06", "Full-Corpus 100% Playwright Sweep + SHA-256 Preview Parity", _test_t4_06_full_corpus_playwright_and_sha256_sweep),
    ]
    return [run_test_case(tid, 4, name, fn) for tid, name, fn in cases]
