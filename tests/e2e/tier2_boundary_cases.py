"""Tier 2 E2E Boundary & Corpus Edge-Case Tests (T2-01 through T2-09)."""

from __future__ import annotations

import collections
import json
import tempfile
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

import cv2
import numpy as np
from PIL import Image

from .common import (
    PRISCILLA_JUNIORS_PRESETS,
    TestResult,
    cli_compose,
    find_unsupported_char,
    get_web_repo,
    get_ws_repo,
    list_ws_font_dirs,
    load_bac_module,
    load_progress,
    load_python_module,
    normalize_indices,
    parse_fonts_data_js,
    parse_readme_structure,
    playwright_session,
    run_test_case,
)


def _find_added_preset_covering(
    progress: Dict,
    required_indices: Set[int],
    *,
    prefer_exact_subset: bool = True,
) -> Optional[Tuple[str, Set[int]]]:
    matches: List[Tuple[str, Set[int]]] = []
    for entry in progress.get("added", []):
        idxs = set(normalize_indices(entry))
        if required_indices.issubset(idxs):
            preset = entry.get("preset")
            if isinstance(preset, str) and preset.strip():
                matches.append((preset, idxs))
    if not matches:
        return None
    if prefer_exact_subset:
        matches.sort(key=lambda item: (len(item[1]), item[0]))
    return matches[0]


def _count_enclosed_bg_pixels(bmp: np.ndarray) -> int:
    """Count background (False) pixels enclosed inside a 2D boolean glyph bitmap."""
    padded = np.pad(bmp.astype(bool), 1, mode="constant", constant_values=False)
    h, w = padded.shape
    visited = np.zeros((h, w), dtype=bool)
    queue: collections.deque[Tuple[int, int]] = collections.deque([(0, 0)])
    visited[0, 0] = True
    while queue:
        r, c = queue.popleft()
        for nr, nc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
            if 0 <= nr < h and 0 <= nc < w and not visited[nr, nc] and not padded[nr, nc]:
                visited[nr, nc] = True
                queue.append((nr, nc))
    enclosed = (~padded) & (~visited)
    return int(enclosed.sum())


def _test_t2_01_readme_table_contiguity() -> str:
    web = get_web_repo()
    readme = parse_readme_structure(web)
    _, fonts_db = parse_fonts_data_js(web)

    assert readme["table_contiguous"], (
        f"README.md Built-in Bitmap Fonts table is split by blank/non-pipe line(s): "
        f"{readme['table_bad_lines'][:5]}"
    )
    assert not readme["table_cell_errors"], (
        f"README.md table cell/separator error(s): {readme['table_cell_errors'][:5]}"
    )
    assert len(readme["table_ids"]) == len(set(readme["table_ids"])), (
        "README.md table contains duplicate preset IDs"
    )
    assert set(readme["table_ids"]) == set(fonts_db.keys()), (
        f"README.md table row count ({len(readme['table_ids'])}) != fonts-data.js ({len(fonts_db)})"
    )
    return f"README.md Markdown table strictly contiguous ({len(readme['table_ids'])} rows, 5 cols each)"


def _test_t2_02_priscilla_license_integrity() -> str:
    _, fonts_db = parse_fonts_data_js()
    filet_ids = sorted(pid for pid in fonts_db if pid.startswith("priscilla-filet-"))
    netting_ids = sorted(pid for pid in fonts_db if pid.startswith("priscilla-netting-"))

    assert filet_ids, "Expected >= 1 installed priscilla-filet-* preset to verify license integrity"
    assert netting_ids, "Expected >= 1 installed priscilla-netting-* preset to verify license integrity"
    missing_juniors = [pid for pid in PRISCILLA_JUNIORS_PRESETS if pid not in fonts_db]
    assert not missing_juniors, f"Original Priscilla Juniors presets missing: {missing_juniors}"

    with playwright_session() as (page, page_errors, _):
        # 1. Verify all 5 original Priscilla Juniors presets
        for pid in PRISCILLA_JUNIORS_PRESETS:
            page.locator(f".font-card[data-font='{pid}']").click()
            page.click("#btn-font-info")
            assert page.is_visible("#font-info-modal"), f"Modal did not open for {pid}"
            src_html = page.inner_html("#font-info-source")
            lic_text = page.inner_text("#font-info-license")
            assert "PriscillaJuniorsCrossStitchBook" in src_html, (
                f"{pid}: missing PriscillaJuniorsCrossStitchBook in #font-info-source ({src_html!r})"
            )
            assert "1914" in lic_text and "Public Domain" in lic_text and "CC0 1.0" in lic_text, (
                f"{pid}: unexpected Juniors license text: {lic_text!r}"
            )
            page.keyboard.press("Escape")
            assert not page.is_visible("#font-info-modal"), f"Modal failed to close for {pid}"

        # 2. Verify all priscilla-filet-* and priscilla-netting-* presets use meta.license
        checked_new = 0
        for pid in filet_ids + netting_ids:
            meta = fonts_db[pid].get("meta", {})
            expected_lic = str(meta.get("license", "")).strip()
            expected_pub = str(meta.get("source_publication", "")).strip()
            assert expected_lic, f"{pid}: missing meta.license in fonts-data.js"
            assert expected_pub, f"{pid}: missing meta.source_publication in fonts-data.js"

            page.locator(f".font-card[data-font='{pid}']").click()
            page.click("#btn-font-info")
            assert page.is_visible("#font-info-modal"), f"Modal did not open for {pid}"
            src_text = page.inner_text("#font-info-source")
            lic_text = page.inner_text("#font-info-license")

            assert "Original 1914 printed cross-stitch charts" not in lic_text, (
                f"{pid}: F03 regression — Juniors license override leaked into #font-info-license ({lic_text!r})"
            )
            assert expected_lic in lic_text, (
                f"{pid}: #font-info-license ({lic_text!r}) does not contain meta.license ({expected_lic!r})"
            )
            assert expected_pub in src_text, (
                f"{pid}: #font-info-source ({src_text!r}) does not contain meta.source_publication ({expected_pub!r})"
            )
            page.keyboard.press("Escape")
            assert not page.is_visible("#font-info-modal"), f"Modal failed to close for {pid}"
            checked_new += 1

        assert not page_errors, f"Playwright pageerror(s): {page_errors}"

    return (
        f"Verified 5 Juniors + {len(filet_ids)} priscilla-filet + "
        f"{len(netting_ids)} priscilla-netting ({checked_new} new) modal licenses"
    )


def _test_t2_03_sheet_polarity_and_geometry() -> str:
    ws = get_ws_repo()
    bac = load_bac_module()
    ws_ids = list_ws_font_dirs(ws)
    assert ws_ids, "No presets found under tools/fonts/"

    defects: List[str] = []
    glyph_total = 0
    for pid in ws_ids:
        pdir = ws / "tools" / "fonts" / pid
        pbm_path = pdir / "sheet.pbm"
        boxes_path = pdir / "glyph_boxes.json"

        with Image.open(pbm_path) as im:
            if im.mode != "1":
                defects.append(f"{pid}: mode={im.mode!r} != '1'")
                continue
            w_img, h_img = im.size

        boxes = json.loads(boxes_path.read_text(encoding="utf-8"))
        meta = boxes.get("_meta", {})
        if meta.get("sheet_size") != [w_img, h_img]:
            defects.append(f"{pid}: _meta.sheet_size={meta.get('sheet_size')} != [{w_img}, {h_img}]")

        fg, inverted = bac.load_binary_source(pbm_path)
        fg_ratio = float(fg.sum()) / float(fg.size) if fg.size else 1.0
        if inverted is not False:
            defects.append(f"{pid}: load_binary_source inverted=True (fg_ratio={fg_ratio:.3f})")
        if not (fg_ratio < 0.5):
            defects.append(f"{pid}: fg_ratio={fg_ratio:.3f} >= 0.5")

        for ch, box in boxes.items():
            if ch.startswith("_"):
                continue
            glyph_total += 1
            x0, y0, x1, y1 = int(box["x0"]), int(box["y0"]), int(box["x1"]), int(box["y1"])
            if not (0 <= x0 <= x1 < w_img and 0 <= y0 <= y1 < h_img):
                defects.append(f"{pid}[{ch!r}]: box ({x0},{y0},{x1},{y1}) out of [0..{w_img-1}, 0..{h_img-1}]")
                continue
            sub_fg = int(fg[y0 : y1 + 1, x0 : x1 + 1].sum())
            if sub_fg <= 0:
                defects.append(f"{pid}[{ch!r}]: 0 foreground pixels in box")

    assert not defects, f"{len(defects)} sheet/geometry defect(s): " + "; ".join(defects[:8])
    return f"All {len(ws_ids)} sheets (mode='1', fg<50%) and {glyph_total} glyph boxes valid"


def _test_t2_04_deferred_item5_dillmont_italic_lower() -> str:
    progress = load_progress()
    for d in progress.get("deferred", []):
        if 5 in normalize_indices(d):
            raise AssertionError(f"Item #5 is still in progress.json deferred: {d!r}")

    match = _find_added_preset_covering(progress, {5})
    assert match is not None, "Item #5 not found in progress.json added"
    preset_id, _ = match

    ws = get_ws_repo()
    _, fonts_db = parse_fonts_data_js()
    assert preset_id in list_ws_font_dirs(ws), f"#5 preset {preset_id!r} missing from tools/fonts/"
    assert preset_id in fonts_db, f"#5 preset {preset_id!r} missing from fonts-data.js"

    bac = load_bac_module()
    pdir = ws / "tools" / "fonts" / preset_id
    fg, _ = bac.load_binary_source(pdir / "sheet.pbm")
    gmap, _ = bac.build_glyph_map(fg, glyph_boxes_path=pdir / "glyph_boxes.json")

    required_37 = set("abcdefghijklmnopqrstuvwxyz.0123456789")
    missing = sorted(required_37 - set(gmap.keys()))
    assert not missing, f"{preset_id}: missing required glyphs from 37-char set: {missing}"

    with tempfile.TemporaryDirectory(prefix="e2e_t2_04_") as tmp_str:
        text = "abcdefghijklm\nnopqrstuvwxyz\n.0123456789"
        proc, data = cli_compose(preset_id, text, Path(tmp_str), extra_args=["--stem", "item5"])
        assert proc.returncode == 0 and data is not None, (
            f"{preset_id}: compose failed (rc={proc.returncode}): {proc.stderr.strip()}"
        )
        assert data.get("verified_bit_exact") is True, f"{preset_id}: verified_bit_exact != True"

    enclosed = _count_enclosed_bg_pixels(gmap["4"]["bmp"])
    assert enclosed >= 1, (
        f"{preset_id}: glyph '4' has closed interior counter (enclosed background pixels={enclosed}, expected >= 1)"
    )
    return f"{preset_id} installed, 37/37 glyphs bit-exact, glyph '4' open counter={enclosed} px"


def _test_t2_05_merged_76_77_seven_mesh() -> str:
    progress = load_progress()
    # Prefer entry covering both 76 & 77, else any added entry covering 77
    match = _find_added_preset_covering(progress, {76, 77}) or _find_added_preset_covering(progress, {77})
    assert match is not None, "No progress.json added entry covering #77 (7-mesh compact alphabet)"
    preset_id, covered = match

    ws = get_ws_repo()
    _, fonts_db = parse_fonts_data_js()
    assert preset_id in list_ws_font_dirs(ws), f"#76+#77 preset {preset_id!r} missing from tools/fonts/"
    assert preset_id in fonts_db, f"#76+#77 preset {preset_id!r} missing from fonts-data.js"

    bac = load_bac_module()
    pdir = ws / "tools" / "fonts" / preset_id
    fg, _ = bac.load_binary_source(pdir / "sheet.pbm")
    gmap, _ = bac.build_glyph_map(fg, glyph_boxes_path=pdir / "glyph_boxes.json")

    expected_az = set("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    missing = sorted(expected_az - set(gmap.keys()))
    assert not missing, f"{preset_id} (indices {sorted(covered)}): missing A-Z glyphs {missing}"

    with tempfile.TemporaryDirectory(prefix="e2e_t2_05_") as tmp_str:
        proc, data = cli_compose(
            preset_id,
            "ABCDEFGHIJKLM\nNOPQRSTUVWXYZ",
            Path(tmp_str),
            extra_args=["--stem", "m76_77"],
        )
        assert proc.returncode == 0 and data is not None, (
            f"{preset_id}: compose failed (rc={proc.returncode}): {proc.stderr.strip()}"
        )
        assert data.get("verified_bit_exact") is True, f"{preset_id}: verified_bit_exact != True"

    return f"{preset_id} (idx={sorted(covered)}) has complete 26-letter A-Z incl. Y/Z, bit-exact"


def _test_t2_06_priscilla_filet_fig111_114_merges() -> str:
    progress = load_progress()
    ws = get_ws_repo()
    ws_ids = set(list_ws_font_dirs(ws))
    _, fonts_db = parse_fonts_data_js()
    bac = load_bac_module()

    groups = [
        ("Fig. 111", {135, 137, 145}, "Y"),
        ("Fig. 112", {136, 138, 143}, "X"),
        ("Fig. 113", {139, 141, 134}, "Y"),
        ("Fig. 114", {140, 142, 144}, "X"),
    ]
    resolved: List[str] = []
    with tempfile.TemporaryDirectory(prefix="e2e_t2_06_") as tmp_str:
        tmp_root = Path(tmp_str)
        for label, req_idxs, merged_char in groups:
            match = _find_added_preset_covering(progress, req_idxs)
            assert match is not None, (
                f"{label}: no progress.json added entry covering indices {sorted(req_idxs)}"
            )
            pid, _ = match
            assert pid in ws_ids and pid in fonts_db, (
                f"{label} ({pid}): not installed in both repos (in_ws={pid in ws_ids}, in_web={pid in fonts_db})"
            )
            pdir = ws / "tools" / "fonts" / pid
            fg, _ = bac.load_binary_source(pdir / "sheet.pbm")
            gmap, _ = bac.build_glyph_map(fg, glyph_boxes_path=pdir / "glyph_boxes.json")
            assert merged_char in gmap, (
                f"{label} ({pid}): missing merged glyph {merged_char!r} (has {len(gmap)} glyphs)"
            )
            assert len(gmap) >= 24, f"{label} ({pid}): unexpectedly small glyph count {len(gmap)}"

            probe = "".join(ch for ch in ("A", "M", "N", merged_char, "Z") if ch in gmap)
            out_dir = tmp_root / pid
            out_dir.mkdir(parents=True, exist_ok=True)
            proc, data = cli_compose(pid, probe, out_dir, extra_args=["--stem", "fig"])
            assert proc.returncode == 0 and data is not None, (
                f"{label} ({pid}): compose failed (rc={proc.returncode}): {proc.stderr.strip()}"
            )
            assert data.get("verified_bit_exact") is True, f"{label} ({pid}): verified_bit_exact != True"
            resolved.append(f"{label}={pid}({merged_char})")

    return "All 4 Fig. 111–114 merges verified bit-exact: " + ", ".join(resolved)


def _test_t2_07_variety_166_167_orientation() -> str:
    progress = load_progress()
    match = _find_added_preset_covering(progress, {166, 167})
    assert match is not None, "No progress.json added entry covering both #166 and #167"
    pid, covered = match

    ws = get_ws_repo()
    _, fonts_db = parse_fonts_data_js()
    assert pid in list_ws_font_dirs(ws), f"#166+#167 preset {pid!r} missing from tools/fonts/"
    assert pid in fonts_db, f"#166+#167 preset {pid!r} missing from fonts-data.js"

    bac = load_bac_module()
    pdir = ws / "tools" / "fonts" / pid
    fg, _ = bac.load_binary_source(pdir / "sheet.pbm")
    gmap, _ = bac.build_glyph_map(fg, glyph_boxes_path=pdir / "glyph_boxes.json")

    missing = sorted(set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") - set(gmap.keys()))
    assert not missing, f"{pid}: missing A-Z glyphs: {missing}"

    with tempfile.TemporaryDirectory(prefix="e2e_t2_07_") as tmp_str:
        proc, data = cli_compose(
            pid,
            "ABCDEFGHIJKLM\nNOPQRSTUVWXYZ",
            Path(tmp_str),
            extra_args=["--stem", "variety"],
        )
        assert proc.returncode == 0 and data is not None, (
            f"{pid}: compose failed (rc={proc.returncode}): {proc.stderr.strip()}"
        )
        assert data.get("verified_bit_exact") is True, f"{pid}: verified_bit_exact != True"

    # Signal 1: Z central interior diagonal ([0.25h:0.75h, 0.20w:0.80w])
    zbmp = gmap["Z"]["bmp"].astype(bool)
    zh, zw = zbmp.shape
    core = zbmp[round(0.25 * zh) : round(0.75 * zh), round(0.20 * zw) : round(0.80 * zw)]
    ch, cw = core.shape
    assert ch >= 2 and cw >= 2, f"{pid}: Z central interior crop too small: {core.shape}"
    tl = int(core[: ch // 2, : cw // 2].sum())
    tr = int(core[: ch // 2, cw - cw // 2 :].sum())
    bl = int(core[ch - ch // 2 :, : cw // 2].sum())
    br = int(core[ch - ch // 2 :, cw - cw // 2 :].sum())
    anti_diag = tr + bl
    main_diag = tl + br
    ys, xs = np.nonzero(core)
    assert len(xs) >= 2 and float(xs.std()) > 0 and float(ys.std()) > 0, (
        f"{pid}: Z central interior has degenerate diagonal pixels (count={len(xs)})"
    )
    corr_xy = float(np.corrcoef(xs, ys)[0, 1])
    assert anti_diag > main_diag and corr_xy < -0.3, (
        f"{pid}: Z appears horizontally mirrored! anti_diag={anti_diag}, "
        f"main_diag={main_diag}, corr_xy={corr_xy:.3f} (expected anti_diag > main_diag and corr_xy < -0.3)"
    )

    # Signal 2: U middle-band Roman stem weight ([0.20h:0.70h])
    ubmp = gmap["U"]["bmp"].astype(bool)
    uh, uw = ubmp.shape
    mid = ubmp[round(0.20 * uh) : round(0.70 * uh), :]
    left_fg = int(mid[:, : uw // 2].sum())
    right_fg = int(mid[:, uw - uw // 2 :].sum())
    assert left_fg > right_fg, (
        f"{pid}: U appears horizontally mirrored! left_fg={left_fg}, right_fg={right_fg} "
        f"(expected thick-left Roman downstroke left_fg > right_fg)"
    )

    return (
        f"{pid} (idx={sorted(covered)}) 26/26 A-Z bit-exact, non-mirrored "
        f"(Z anti={anti_diag}>main={main_diag} corr={corr_xy:.2f}; U L={left_fg}>R={right_fg})"
    )


def _test_t2_08_negative_unsupported_char_handling() -> str:
    _, fonts_db = parse_fonts_data_js()
    assert "brooks-numerals-6" in fonts_db, "Expected brooks-numerals-6 preset for negative test"

    # Find an uppercase-only preset lacking '@'
    upper_preset = None
    for pid in sorted(fonts_db.keys()):
        gkeys = set(fonts_db[pid].get("glyphs", {}).keys())
        if "A" in gkeys and "a" not in gkeys and "@" not in gkeys:
            upper_preset = pid
            break
    assert upper_preset is not None, "Could not find an uppercase-only preset lacking '@'"

    # 1. CLI negative checks
    with tempfile.TemporaryDirectory(prefix="e2e_t2_08_") as tmp_str:
        tmp_root = Path(tmp_str)
        p1, _ = cli_compose("brooks-numerals-6", "A", tmp_root / "c1")
        assert p1.returncode != 0 and "KeyError" in p1.stderr, (
            f"CLI compose brooks-numerals-6 with 'A' expected KeyError, got rc={p1.returncode} stderr={p1.stderr!r}"
        )
        p2, _ = cli_compose(upper_preset, "@", tmp_root / "c2")
        assert p2.returncode != 0 and "KeyError" in p2.stderr, (
            f"CLI compose {upper_preset} with '@' expected KeyError, got rc={p2.returncode} stderr={p2.stderr!r}"
        )

    # 2. Web UI negative check
    bad_ch = find_unsupported_char(list(fonts_db["brooks-numerals-6"]["glyphs"].keys()))
    with playwright_session() as (page, page_errors, _):
        page.locator(".font-card[data-font='brooks-numerals-6']").click()
        page.fill("#text-input", f"12{bad_ch}A")
        page.dispatch_event("#text-input", "input")

        is_hidden = page.locator("#missing-char-warn").evaluate("el => el.classList.contains('hidden')")
        assert not is_hidden, "#missing-char-warn stayed hidden when typing unsupported characters"
        warn_text = page.inner_text("#missing-char-warn")
        assert bad_ch in warn_text and "A" in warn_text, (
            f"#missing-char-warn text missing expected skipped chars ({bad_ch!r}, 'A'): {warn_text!r}"
        )
        bbox = page.locator("#chart-canvas").bounding_box()
        assert bbox and bbox["width"] > 0 and bbox["height"] > 0, (
            f"Canvas failed to render remaining valid chars cleanly: bbox={bbox}"
        )

        # Recover cleanly when invalid characters are removed
        page.fill("#text-input", "12")
        page.dispatch_event("#text-input", "input")
        is_hidden_after = page.locator("#missing-char-warn").evaluate("el => el.classList.contains('hidden')")
        assert is_hidden_after, "#missing-char-warn did not hide again after removing invalid chars"
        assert not page_errors, f"Playwright pageerror(s): {page_errors}"

    return f"CLI KeyError on brooks-numerals-6('A') & {upper_preset}('@') + Web #missing-char-warn verified"


def _test_t2_09_short_plate_rectify_safety() -> str:
    ws = get_ws_repo()
    script_path = ws / ".agents" / "skills" / "bitmap-font-digitizer" / "scripts" / "rectify_and_scan_plate.py"
    mod = load_python_module(script_path, f"_e2e_rectify_{abs(hash(str(script_path.resolve())))}")

    # Synthesize a crisp short gridded plate: H=150, W=1200, cols=100, rows=10
    h_img, w_img = 150, 1200
    cols, rows = 100, 10
    img = np.full((h_img, w_img, 3), 245, dtype=np.uint8)
    x0, y0 = 100, 25
    cell = 10
    # Draw minor gridlines (every 10 px) and major gridlines (every 100 px)
    for c in range(cols + 1):
        x = x0 + c * cell
        color = (100, 100, 100) if c % 10 == 0 else (180, 180, 180)
        thickness = 2 if c % 10 == 0 else 1
        cv2.line(img, (x, y0), (x, y0 + rows * cell), color, thickness)
    for r in range(rows + 1):
        y = y0 + r * cell
        color = (100, 100, 100) if r % 10 == 0 else (180, 180, 180)
        thickness = 2 if r % 10 == 0 else 1
        cv2.line(img, (x0, y), (x0 + cols * cell, y), color, thickness)

    with tempfile.TemporaryDirectory(prefix="e2e_t2_09_") as tmp_str:
        tmp_root = Path(tmp_str)
        src_path = tmp_root / "short_plate.png"
        out_path = tmp_root / "short_rect.png"
        assert cv2.imwrite(str(src_path), img), "Failed to write synthetic short plate PNG"
        rect, diag = mod.rectify_major_grid(src_path, cols, rows, out_path)
        assert rect.shape == (100, 1000, 3), f"Unexpected rectified shape: {rect.shape}, expected (100, 1000, 3)"
        assert out_path.is_file(), "rectify_major_grid did not write out_rect_path"
        angle = float(diag["angle_deg"])
        assert abs(angle) < 1.0, f"Unexpected deskew angle on level plate: {angle:.3f} deg"

    return f"rectify_major_grid(H=150, W=1200) succeeded -> shape={rect.shape}, angle={angle:.3f} deg"


def run_tier2() -> List[TestResult]:
    cases = [
        ("T2-01", "README.md Built-in Bitmap Fonts table strict contiguity", _test_t2_01_readme_table_contiguity),
        ("T2-02", "Priscilla Filet/Netting vs Juniors modal license integrity", _test_t2_02_priscilla_license_integrity),
        ("T2-03", "All sheet.pbm mode='1', fg<50%, inclusive bounds & non-empty", _test_t2_03_sheet_polarity_and_geometry),
        ("T2-04", "Deferred #5 (dillmont-italic-lower-10) 37 glyphs & open '4' counter", _test_t2_04_deferred_item5_dillmont_italic_lower),
        ("T2-05", "#76+#77 merged 7-mesh compact alphabet complete A-Z", _test_t2_05_merged_76_77_seven_mesh),
        ("T2-06", "priscillafiletc00robi Fig. 111–114 X/Y merges", _test_t2_06_priscilla_filet_fig111_114_merges),
        ("T2-07", "variety-* #166+#167 complete A-Z & non-mirrored Z/U orientation", _test_t2_07_variety_166_167_orientation),
        ("T2-08", "Negative unsupported-char handling (CLI KeyError + Web warn)", _test_t2_08_negative_unsupported_char_handling),
        ("T2-09", "Short-plate rectify_major_grid safety (H=150, W=1200)", _test_t2_09_short_plate_rectify_safety),
    ]
    return [run_test_case(tid, 2, name, fn) for tid, name, fn in cases]
