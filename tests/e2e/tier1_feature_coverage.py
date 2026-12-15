"""Tier 1 E2E Feature Coverage Tests (T1-01 through T1-06)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Dict, List, Set

from PIL import Image

from .common import (
    FONTS_DATA_HEADER,
    HEIGHT_METRIC_KEYS,
    ORIGINAL_SOFTWEAR_PRESETS,
    TestResult,
    cli_compose,
    cli_list_fonts,
    get_web_repo,
    get_ws_repo,
    list_ws_font_dirs,
    load_letters_manifest,
    load_progress,
    normalize_files,
    normalize_indices,
    parse_fonts_data_js,
    parse_index_html_fonts,
    parse_readme_structure,
    parse_skill_md_fonts,
    run_test_case,
)


def _test_t1_01_list_fonts_and_meta() -> str:
    fonts = cli_list_fonts()
    ws_dirs = list_ws_font_dirs()
    assert fonts, "list-fonts returned 0 presets"

    discovered_names = [f["name"] for f in fonts]
    assert len(discovered_names) == len(set(discovered_names)), "Duplicate preset names in list-fonts"
    missing_from_cli = sorted(set(ws_dirs) - set(discovered_names))
    assert not missing_from_cli, f"Presets in tools/fonts/ missing from list-fonts: {missing_from_cli}"

    errors: List[str] = []
    for entry in fonts:
        pid = entry["name"]
        meta = entry.get("meta")
        if not isinstance(meta, dict):
            errors.append(f"{pid}: missing _meta dict")
            continue
        if meta.get("name") != pid:
            errors.append(f"{pid}: _meta.name={meta.get('name')!r} != {pid!r}")
        if not isinstance(meta.get("description"), str) or not meta["description"].strip():
            errors.append(f"{pid}: missing/empty _meta.description")
        if not isinstance(meta.get("source_image"), str) or not meta["source_image"].strip():
            errors.append(f"{pid}: missing/empty _meta.source_image")
        ss = meta.get("sheet_size")
        if not (isinstance(ss, list) and len(ss) == 2 and all(isinstance(v, int) and v > 0 for v in ss)):
            errors.append(f"{pid}: invalid _meta.sheet_size={ss!r}")
        if not any(isinstance(meta.get(k), (int, float)) and meta[k] > 0 for k in HEIGHT_METRIC_KEYS):
            errors.append(f"{pid}: missing height metric in {HEIGHT_METRIC_KEYS}")
        if entry.get("glyph_count", 0) <= 0:
            errors.append(f"{pid}: glyph_count={entry.get('glyph_count')}")
        if not Path(entry["sheet_path"]).is_file():
            errors.append(f"{pid}: sheet_path missing: {entry['sheet_path']}")
        if not Path(entry["glyph_boxes_path"]).is_file():
            errors.append(f"{pid}: glyph_boxes_path missing: {entry['glyph_boxes_path']}")

        if pid not in ORIGINAL_SOFTWEAR_PRESETS:
            pub = meta.get("source_publication")
            lic = meta.get("license")
            if not isinstance(pub, str) or not pub.strip():
                errors.append(f"{pid}: vintage preset missing _meta.source_publication")
            if not isinstance(lic, str) or not lic.strip():
                errors.append(f"{pid}: vintage preset missing _meta.license")
            elif "public domain" not in lic.lower() and "cc0" not in lic.lower():
                errors.append(f"{pid}: _meta.license lacks Public Domain/CC0 marker: {lic!r}")

    assert not errors, f"{len(errors)} metadata defect(s): " + "; ".join(errors[:8])
    return f"list-fonts discovered {len(fonts)} presets with complete _meta"


def _test_t1_02_compose_bit_exact_all_presets() -> str:
    fonts = cli_list_fonts()
    assert fonts, "No fonts discovered for T1-02"
    failures: List[str] = []
    total_chars = 0

    with tempfile.TemporaryDirectory(prefix="e2e_t1_02_") as tmp_str:
        tmp_root = Path(tmp_str)
        for entry in fonts:
            pid = entry["name"]
            raw_chars = (entry.get("characters") or "") + (entry.get("composites") or "")
            # Deduplicate preserving order while skipping whitespace
            seen: Set[str] = set()
            unique_chars: List[str] = []
            for ch in raw_chars:
                if not ch.isspace() and ch not in seen:
                    seen.add(ch)
                    unique_chars.append(ch)
            if not unique_chars:
                failures.append(f"{pid}: zero printable characters")
                continue

            # Wrap into lines of 13 chars so tall ornate fonts stay tidy and fast
            lines = [
                "".join(unique_chars[i : i + 13]) for i in range(0, len(unique_chars), 13)
            ]
            text = "\n".join(lines)
            out_dir = tmp_root / pid
            out_dir.mkdir(parents=True, exist_ok=True)
            proc, data = cli_compose(pid, text, out_dir, extra_args=["--stem", "full"])
            if proc.returncode != 0 or data is None:
                failures.append(f"{pid}: compose rc={proc.returncode} stderr={proc.stderr.strip()[:160]!r}")
                continue
            if data.get("verified_bit_exact") is not True:
                failures.append(f"{pid}: verified_bit_exact={data.get('verified_bit_exact')!r}")
                continue
            fg_px = data.get("verified_fg_pixels")
            stat_fg = data.get("stats", {}).get("foreground_stitches")
            if not isinstance(fg_px, int) or fg_px <= 0 or fg_px != stat_fg:
                failures.append(f"{pid}: verified_fg_pixels={fg_px} vs stats.foreground_stitches={stat_fg}")
                continue
            if len(data.get("placements", [])) != len(unique_chars):
                failures.append(
                    f"{pid}: placements={len(data.get('placements', []))} != expected {len(unique_chars)}"
                )
                continue
            outputs = data.get("outputs", {})
            required_keys = ("1bit_png", "mirrored_1bit_png", "chart_png", "gauge_chart_png", "chart_svg")
            missing_outs = [
                k for k in required_keys
                if k not in outputs or not Path(outputs[k]).is_file() or Path(outputs[k]).stat().st_size == 0
            ]
            if missing_outs:
                failures.append(f"{pid}: missing/empty outputs {missing_outs}")
                continue
            total_chars += len(unique_chars)

    assert not failures, f"{len(failures)}/{len(fonts)} preset(s) failed compose: " + "; ".join(failures[:6])
    return f"All {len(fonts)} presets ({total_chars} total glyphs) passed verified_bit_exact + 5 outputs"


def _test_t1_03_dual_repo_parity() -> str:
    ws = get_ws_repo()
    web = get_web_repo()

    ws_ids = list_ws_font_dirs(ws)
    assert ws_ids, f"No preset directories found under {ws / 'tools' / 'fonts'}"

    # 1. Verify tools/fonts/<id>/{sheet.pbm, glyph_boxes.json, preview.png}
    ws_errors: List[str] = []
    for pid in ws_ids:
        pdir = ws / "tools" / "fonts" / pid
        pbm = pdir / "sheet.pbm"
        boxes = pdir / "glyph_boxes.json"
        prev = pdir / "preview.png"
        if not pbm.is_file():
            ws_errors.append(f"{pid}: missing sheet.pbm")
        else:
            with Image.open(pbm) as im:
                if im.mode != "1":
                    ws_errors.append(f"{pid}: sheet.pbm mode={im.mode!r}, expected '1'")
        if not boxes.is_file():
            ws_errors.append(f"{pid}: missing glyph_boxes.json")
        else:
            try:
                json.loads(boxes.read_text(encoding="utf-8"))
            except Exception as exc:
                ws_errors.append(f"{pid}: invalid glyph_boxes.json ({exc})")
        if not prev.is_file():
            ws_errors.append(f"{pid}: missing preview.png")
        else:
            try:
                with Image.open(prev) as im:
                    im.verify()
            except Exception as exc:
                ws_errors.append(f"{pid}: unreadable tools/fonts preview.png ({exc})")
    assert not ws_errors, "Workspace font dir defects: " + "; ".join(ws_errors[:6])

    # 2. fonts-data.js header & entries
    header, fonts_db = parse_fonts_data_js(web)
    assert header == FONTS_DATA_HEADER, (
        f"fonts-data.js line-1 header mismatch:\n  got:      {header!r}\n  expected: {FONTS_DATA_HEADER!r}"
    )
    js_ids = sorted(fonts_db.keys())
    for pid, entry in fonts_db.items():
        assert entry.get("name") == pid, f"fonts-data.js entry {pid!r} has name={entry.get('name')!r}"
        assert entry.get("meta", {}).get("name") == pid, (
            f"fonts-data.js entry {pid!r} has meta.name={entry.get('meta', {}).get('name')!r}"
        )

    # 3. index.html .font-card[data-font="<id>"]
    html_ids_list = parse_index_html_fonts(web)
    assert len(html_ids_list) == len(set(html_ids_list)), (
        f"Duplicate data-font cards in index.html ({len(html_ids_list)} vs {len(set(html_ids_list))})"
    )
    html_ids = sorted(html_ids_list)

    # 4. previews/<id>.png
    previews_dir = web / "previews"
    assert previews_dir.is_dir(), f"Missing previews directory: {previews_dir}"
    preview_files = sorted(previews_dir.glob("*.png"))
    preview_ids = [p.stem for p in preview_files]
    bad_previews: List[str] = []
    for p in preview_files:
        try:
            with Image.open(p) as im:
                im.verify()
        except Exception as exc:
            bad_previews.append(f"{p.name}: {exc}")
    assert not bad_previews, "Unreadable web previews: " + "; ".join(bad_previews[:6])

    # 5. README.md
    readme = parse_readme_structure(web)
    assert readme["count_header"] == len(ws_ids), (
        f"README.md font count header={readme['count_header']} != installed count {len(ws_ids)}"
    )
    assert len(readme["table_ids"]) == len(set(readme["table_ids"])), "Duplicate IDs in README.md table"
    assert len(readme["specimen_ids"]) == len(set(readme["specimen_ids"])), "Duplicate specimen headings in README.md"
    table_ids = sorted(readme["table_ids"])
    specimen_ids = sorted(readme["specimen_ids"])

    missing_spec_links = [
        pid
        for pid in specimen_ids
        if f"previews/{pid}.png" not in readme["specimen_links"].get(pid, [])
    ]
    assert not missing_spec_links, f"README specimen sections missing previews/<id>.png link: {missing_spec_links[:8]}"

    assert readme["has_sources_section"], "README.md missing '## Font Sources & License' section"
    src_sec = readme["sources_section"]
    assert "public domain" in src_sec.lower() and "cc0 1.0" in src_sec.lower(), (
        "README.md '## Font Sources & License' must reference both 'Public Domain' and 'CC0 1.0'"
    )
    missing_source_refs: List[str] = []
    seen_slugs: Set[str] = set()
    for pid, entry in fonts_db.items():
        if pid in ORIGINAL_SOFTWEAR_PRESETS:
            continue
        url = str(entry.get("meta", {}).get("source_url", "")).strip()
        if url:
            slug = url.rstrip("/").split("/")[-1]
            if slug and slug not in seen_slugs:
                seen_slugs.add(slug)
                if slug.lower() not in src_sec.lower():
                    missing_source_refs.append(f"{slug} (from {pid})")
    assert not missing_source_refs, (
        f"README.md '## Font Sources & License' missing digitized source URL/slugs: {missing_source_refs[:8]}"
    )

    # 6. SKILL.md
    skill_ids_list = parse_skill_md_fonts(ws)
    assert len(skill_ids_list) == len(set(skill_ids_list)), "Duplicate preset bullets in SKILL.md"
    skill_ids = sorted(skill_ids_list)

    # Compare all 6 sets
    sets_map: Dict[str, Set[str]] = {
        "tools/fonts": set(ws_ids),
        "fonts-data.js": set(js_ids),
        "index.html": set(html_ids),
        "previews/*.png": set(preview_ids),
        "README.md table": set(table_ids),
        "README.md specimens": set(specimen_ids),
        "SKILL.md": set(skill_ids),
    }
    ref_set = sets_map["tools/fonts"]
    diffs: List[str] = []
    for label, s in sets_map.items():
        if s != ref_set:
            missing = sorted(ref_set - s)
            extra = sorted(s - ref_set)
            diffs.append(f"{label} (missing={missing[:5]}, extra={extra[:5]})")
    assert not diffs, "Dual-repo 1-to-1 parity mismatch vs tools/fonts: " + "; ".join(diffs)

    return f"1-to-1 parity across all 7 surfaces ({len(ws_ids)} presets, {len(seen_slugs)} source URLs)"


def _test_t1_04_progress_json_170_accounting() -> str:
    letters = load_letters_manifest()
    assert len(letters) == 170, f"Expected 170 entries in letters_folder.json, got {len(letters)}"
    progress = load_progress()

    deferred = progress.get("deferred", [])
    assert isinstance(deferred, list), f"progress.json 'deferred' must be a list, got {type(deferred)}"
    assert len(deferred) == 0, (
        f"Expected 0 unresolved deferred items (with #5 moved to added), got {len(deferred)}: {deferred}"
    )

    ws_ids = set(list_ws_font_dirs())
    _, fonts_db = parse_fonts_data_js()
    js_ids = set(fonts_db.keys())

    added_indices: Set[int] = set()
    skipped_indices: Set[int] = set()
    filename_mismatches: List[str] = []
    missing_presets: List[str] = []
    bad_reasons: List[str] = []

    for entry in progress.get("added", []):
        idxs = normalize_indices(entry)
        files = normalize_files(entry)
        assert len(idxs) == len(files), (
            f"added entry idx/files length mismatch: {entry!r}"
        )
        for i, fname in zip(idxs, files):
            assert 1 <= i <= 170, f"added idx out of 1..170 range: {i}"
            expected_name = letters[i - 1]["name"]
            if fname != expected_name:
                filename_mismatches.append(f"#{i}: got {fname!r} expected {expected_name!r}")
            added_indices.add(i)
        preset = entry.get("preset")
        if not isinstance(preset, str) or not preset.strip():
            missing_presets.append(f"added entry missing preset: {entry!r}")
        else:
            if preset not in ws_ids or preset not in js_ids:
                missing_presets.append(
                    f"{preset} (in_ws={preset in ws_ids}, in_web={preset in js_ids})"
                )

    for entry in progress.get("skipped", []):
        idxs = normalize_indices(entry)
        files = normalize_files(entry)
        assert len(idxs) == len(files), (
            f"skipped entry idx/files length mismatch: {entry!r}"
        )
        for i, fname in zip(idxs, files):
            assert 1 <= i <= 170, f"skipped idx out of 1..170 range: {i}"
            expected_name = letters[i - 1]["name"]
            if fname != expected_name:
                filename_mismatches.append(f"#{i}: got {fname!r} expected {expected_name!r}")
            skipped_indices.add(i)
        reason = entry.get("reason")
        if not isinstance(reason, str) or not reason.strip():
            bad_reasons.append(f"skipped #{idxs}: missing/empty reason")

    overlap = sorted(added_indices & skipped_indices)
    assert not overlap, f"Indices appear in BOTH added and skipped: {overlap}"
    assert not filename_mismatches, f"Filename mismatches vs letters_folder.json: {filename_mismatches[:6]}"
    assert not bad_reasons, f"Skipped entries without reason: {bad_reasons[:6]}"
    assert not missing_presets, f"Added presets missing from repos: {missing_presets[:6]}"
    assert 5 in added_indices, "Deferred item #5 (dillmont-italic-lower-10) must be moved into added"

    covered = added_indices | skipped_indices
    missing = sorted(set(range(1, 171)) - covered)
    assert not missing, (
        f"progress.json accounts for {len(covered)}/170 files "
        f"(added={len(added_indices)}, skipped={len(skipped_indices)}, missing={len(missing)}: {missing[:12]})"
    )
    return (
        f"170/170 accounted (added={len(added_indices)} indices across "
        f"{len(progress.get('added', []))} presets, skipped={len(skipped_indices)}, deferred=0)"
    )


def _test_t1_05_existing_test_alphabet() -> str:
    web = get_web_repo()
    script = web / "tests" / "test_alphabet.py"
    assert script.is_file(), f"Missing existing test suite: {script}"
    proc = subprocess.run(
        [sys.executable, str(script)],
        cwd=str(web),
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert proc.returncode == 0, (
        f"tests/test_alphabet.py failed (rc={proc.returncode}): "
        f"stdout={proc.stdout[-300:]!r} stderr={proc.stderr[-300:]!r}"
    )
    return "Existing tests/test_alphabet.py passed (exit 0)"


def _test_t1_06_sync_tokens_hygiene() -> str:
    ws = get_ws_repo()
    p_unstaged = subprocess.run(
        ["git", "-C", str(ws), "-c", "core.fileMode=false", "diff", "--", "tools/sync_tokens.py"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert p_unstaged.returncode == 0, f"git diff failed (rc={p_unstaged.returncode}): {p_unstaged.stderr.strip()}"
    assert p_unstaged.stdout == "", (
        f"tools/sync_tokens.py has unexpected content diff:\n{p_unstaged.stdout[:300]}"
    )

    p_staged = subprocess.run(
        ["git", "-C", str(ws), "diff", "--cached", "--", "tools/sync_tokens.py"],
        capture_output=True,
        text=True,
        timeout=30,
    )
    assert p_staged.returncode == 0, f"git diff --cached failed (rc={p_staged.returncode}): {p_staged.stderr.strip()}"
    assert p_staged.stdout == "", (
        f"tools/sync_tokens.py is staged in git index:\n{p_staged.stdout[:300]}"
    )
    return "tools/sync_tokens.py has zero content diff and is unstaged"


def run_tier1() -> List[TestResult]:
    cases = [
        ("T1-01", "CLI list-fonts discovery & complete _meta", _test_t1_01_list_fonts_and_meta),
        ("T1-02", "CLI compose verified_bit_exact on all installed presets", _test_t1_02_compose_bit_exact_all_presets),
        ("T1-03", "Dual-repo 1-to-1 parity across all 7 surfaces", _test_t1_03_dual_repo_parity),
        ("T1-04", "progress.json 170/170 accounting & zero deferred", _test_t1_04_progress_json_170_accounting),
        ("T1-05", "Existing tests/test_alphabet.py passes cleanly", _test_t1_05_existing_test_alphabet),
        ("T1-06", "Repo hygiene: tools/sync_tokens.py untouched", _test_t1_06_sync_tokens_hygiene),
    ]
    return [run_test_case(tid, 1, name, fn) for tid, name, fn in cases]
