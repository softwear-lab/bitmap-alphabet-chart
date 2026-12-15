"""Shared opaque-box E2E infrastructure, dynamic resolvers, CLI/Playwright helpers."""

from __future__ import annotations

import contextlib
import hashlib
import http.server
import importlib.util
import json
import os
import re
import socketserver
import subprocess
import sys
import threading
import time
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple
from xml.etree import ElementTree as ET

# ---------------------------------------------------------------------------
# Production defaults (env overrides active ONLY when explicitly set non-empty)
# ---------------------------------------------------------------------------
DEFAULT_WS_REPO = Path("/home/antigravity/softwear-lab/machine-knitting-workspace")
DEFAULT_WEB_REPO = Path("/home/antigravity/softwear-lab/bitmap-alphabet-chart")
DEFAULT_LETTERS_JSON = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "cadf922c-56be-4d49-be4e-2f33b3e64fc3/scratch/letters_folder.json"
)
DEFAULT_PROGRESS_JSON = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "cadf922c-56be-4d49-be4e-2f33b3e64fc3/scratch/font_intake/progress.json"
)

FONTS_DATA_HEADER = (
    "// Auto-generated bit-exact bitmap alphabet font data from "
    "softwear-lab/machine-knitting-workspace"
)
ORIGINAL_SOFTWEAR_PRESETS = frozenset({"script-italic-11", "crossbar-lower-11"})
PRISCILLA_JUNIORS_PRESETS = (
    "priscilla-script-lower-7",
    "priscilla-block-lower-7",
    "priscilla-simple-caps-7",
    "priscilla-block-caps-8",
    "priscilla-eleven-mesh-11",
)
HEIGHT_METRIC_KEYS = (
    "cap_height",
    "x_height",
    "ascender_height",
    "max_ascender_height",
    "descender_depth",
    "digit_height",
)
ALL_11_BOOKS = (
    "dillmont",
    "wilkie",
    "kirchmaier",
    "coats",
    "toilette",
    "broderies",
    "hertz",
    "alexandre",
    "priscilla-filet",
    "priscilla-netting",
    "variety",
)


def _env_path(var_name: str, default: Path) -> Path:
    val = os.environ.get(var_name, "").strip()
    return Path(val) if val else default


def get_ws_repo() -> Path:
    return _env_path("E2E_WS_REPO", DEFAULT_WS_REPO)


def get_web_repo() -> Path:
    return _env_path("E2E_WEB_REPO", DEFAULT_WEB_REPO)


def get_letters_json() -> Path:
    return _env_path("E2E_LETTERS_JSON", DEFAULT_LETTERS_JSON)


def get_progress_json() -> Path:
    return _env_path("E2E_PROGRESS_JSON", DEFAULT_PROGRESS_JSON)


# ---------------------------------------------------------------------------
# Test result structures & execution wrapper
# ---------------------------------------------------------------------------
@dataclass
class TestResult:
    test_id: str
    tier: int
    name: str
    passed: bool
    duration_s: float
    detail: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def run_test_case(
    test_id: str,
    tier: int,
    name: str,
    fn: Callable[[], str],
) -> TestResult:
    t0 = time.monotonic()
    try:
        detail = fn() or "ok"
        return TestResult(
            test_id=test_id,
            tier=tier,
            name=name,
            passed=True,
            duration_s=round(time.monotonic() - t0, 3),
            detail=detail,
        )
    except AssertionError as exc:
        msg = str(exc).strip() or "Assertion failed"
        return TestResult(
            test_id=test_id,
            tier=tier,
            name=name,
            passed=False,
            duration_s=round(time.monotonic() - t0, 3),
            detail=msg,
        )
    except Exception as exc:
        return TestResult(
            test_id=test_id,
            tier=tier,
            name=name,
            passed=False,
            duration_s=round(time.monotonic() - t0, 3),
            detail=f"{type(exc).__name__}: {exc}",
        )


def format_results_table(results: Sequence[TestResult]) -> str:
    lines: List[str] = []
    by_tier: Dict[int, List[TestResult]] = {}
    for res in results:
        by_tier.setdefault(res.tier, []).append(res)

    for tier in sorted(by_tier):
        tier_res = by_tier[tier]
        passed = sum(1 for r in tier_res if r.passed)
        lines.append(f"\n=== Tier {tier} ({passed}/{len(tier_res)} passed) ===")
        for r in tier_res:
            tag = "PASS" if r.passed else "FAIL"
            lines.append(
                f"  [{tag}] {r.test_id} | {r.name} ({r.duration_s:.2f}s) — {r.detail}"
            )

    total = len(results)
    total_passed = sum(1 for r in results if r.passed)
    total_failed = total - total_passed
    total_time = sum(r.duration_s for r in results)
    lines.append(
        f"\nSUMMARY: {total_passed}/{total} PASSED, {total_failed} FAILED "
        f"(total {total_time:.2f}s)"
    )
    return "\n".join(lines)


def summarize_results(results: Sequence[TestResult]) -> Dict[str, Any]:
    total = len(results)
    passed = sum(1 for r in results if r.passed)
    return {
        "total": total,
        "passed": passed,
        "failed": total - passed,
        "all_passed": passed == total,
        "duration_s": round(sum(r.duration_s for r in results), 3),
        "results": [r.to_dict() for r in results],
    }


# ---------------------------------------------------------------------------
# Dynamic Python module loaders (respect E2E_WS_REPO override)
# ---------------------------------------------------------------------------
def load_python_module(module_path: Path, module_name: str) -> Any:
    if not module_path.is_file():
        raise FileNotFoundError(f"Module file not found: {module_path}")
    spec = importlib.util.spec_from_file_location(module_name, str(module_path))
    if spec is None or spec.loader is None:
        raise ImportError(f"Unable to create import spec for {module_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def load_bac_module() -> Any:
    ws = get_ws_repo()
    return load_python_module(
        ws / "tools" / "bitmap_alphabet_chart.py",
        f"_e2e_bac_{abs(hash(str(ws.resolve())))}",
    )


# ---------------------------------------------------------------------------
# Subprocess CLI helpers
# ---------------------------------------------------------------------------
def run_cli(
    args: Sequence[str],
    *,
    timeout: int = 90,
) -> subprocess.CompletedProcess:
    ws = get_ws_repo()
    script = ws / "tools" / "bitmap_alphabet_chart.py"
    if not script.is_file():
        raise FileNotFoundError(f"CLI script not found: {script}")
    cmd = [sys.executable, str(script), *args]
    return subprocess.run(
        cmd,
        cwd=str(ws),
        capture_output=True,
        text=True,
        timeout=timeout,
    )


def cli_list_fonts() -> List[Dict[str, Any]]:
    proc = run_cli(["list-fonts"])
    assert proc.returncode == 0, (
        f"list-fonts failed (rc={proc.returncode}): stderr={proc.stderr.strip()!r}"
    )
    payload = json.loads(proc.stdout)
    assert isinstance(payload, dict) and isinstance(payload.get("fonts"), list), (
        f"Unexpected list-fonts JSON schema: keys={list(payload.keys()) if isinstance(payload, dict) else type(payload)}"
    )
    return payload["fonts"]


def cli_compose(
    font: str,
    text: str,
    out_dir: Path,
    extra_args: Sequence[str] = (),
    *,
    timeout: int = 90,
) -> Tuple[subprocess.CompletedProcess, Optional[Dict[str, Any]]]:
    args = [
        "compose",
        "--font",
        font,
        "--text",
        text,
        "--out-dir",
        str(out_dir),
        *extra_args,
    ]
    proc = run_cli(args, timeout=timeout)
    parsed: Optional[Dict[str, Any]] = None
    if proc.returncode == 0 and proc.stdout.strip():
        parsed = json.loads(proc.stdout)
    return proc, parsed


# ---------------------------------------------------------------------------
# Repository & corpus file parsers
# ---------------------------------------------------------------------------
def list_ws_font_dirs(ws_repo: Optional[Path] = None) -> List[str]:
    ws = ws_repo or get_ws_repo()
    fonts_root = ws / "tools" / "fonts"
    if not fonts_root.is_dir():
        return []
    return sorted(p.name for p in fonts_root.iterdir() if p.is_dir())


def parse_fonts_data_js(
    web_repo: Optional[Path] = None,
) -> Tuple[str, Dict[str, Dict[str, Any]]]:
    web = web_repo or get_web_repo()
    js_path = web / "fonts-data.js"
    assert js_path.is_file(), f"Missing fonts-data.js at {js_path}"
    raw = js_path.read_text(encoding="utf-8")
    lines = raw.splitlines()
    assert lines, "fonts-data.js is empty"
    header = lines[0]
    m = re.search(r"window\.BITMAP_FONTS\s*=\s*(\{.*\})\s*;?\s*$", raw, re.DOTALL)
    assert m is not None, "Could not parse window.BITMAP_FONTS assignment in fonts-data.js"
    data = json.loads(m.group(1))
    assert isinstance(data, dict), "window.BITMAP_FONTS must be a JSON object"
    return header, data


def parse_index_html_fonts(web_repo: Optional[Path] = None) -> List[str]:
    web = web_repo or get_web_repo()
    html_path = web / "index.html"
    assert html_path.is_file(), f"Missing index.html at {html_path}"
    html = html_path.read_text(encoding="utf-8")
    # Match .font-card buttons' data-font attributes
    matches = re.findall(
        r'<button\b[^>]*class="[^"]*\bfont-card\b[^"]*"[^>]*data-font="([^"]+)"'
        r'|<button\b[^>]*data-font="([^"]+)"[^>]*class="[^"]*\bfont-card\b[^"]*"',
        html,
    )
    return [a or b for a, b in matches]


def parse_skill_md_fonts(ws_repo: Optional[Path] = None) -> List[str]:
    ws = ws_repo or get_ws_repo()
    skill_path = ws / ".agents" / "skills" / "bitmap-alphabet-chart" / "SKILL.md"
    assert skill_path.is_file(), f"Missing SKILL.md at {skill_path}"
    text = skill_path.read_text(encoding="utf-8")
    m = re.search(r"^##\s+Saved Built-in Fonts\b.*$", text, re.MULTILINE)
    assert m is not None, "Missing '## Saved Built-in Fonts' section in SKILL.md"
    after = text[m.end() :]
    next_h2 = re.search(r"^##\s+", after, re.MULTILINE)
    section = after[: next_h2.start()] if next_h2 else after
    return re.findall(r"^\s*-\s+\*\*`([a-z0-9][a-z0-9-]*)`\*\*", section, re.MULTILINE)


def parse_readme_structure(web_repo: Optional[Path] = None) -> Dict[str, Any]:
    web = web_repo or get_web_repo()
    readme_path = web / "README.md"
    assert readme_path.is_file(), f"Missing README.md at {readme_path}"
    text = readme_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    count_m = re.search(r"^- \*\*(\d+) bit-exact built-in bitmap fonts\*\*:", text, re.MULTILINE)
    count_header = int(count_m.group(1)) if count_m else None

    # Locate Built-in Bitmap Fonts table region
    t_start = next((i for i, ln in enumerate(lines) if ln.startswith("| Preset ID |")), None)
    assert t_start is not None, "Missing '| Preset ID |' table header in README.md"
    h_start = next(
        (i for i in range(t_start + 1, len(lines)) if lines[i].startswith("### ")),
        len(lines),
    )

    # Slice up to the last pipe-delimited line before first ### heading
    raw_region = lines[t_start:h_start]
    last_pipe = None
    for idx in range(len(raw_region) - 1, -1, -1):
        if raw_region[idx].strip().startswith("|"):
            last_pipe = idx
            break
    assert last_pipe is not None and last_pipe >= 1, "README table has no rows"
    table_lines = raw_region[: last_pipe + 1]

    bad_lines: List[Tuple[int, str]] = []
    for offset, ln in enumerate(table_lines):
        stripped = ln.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            bad_lines.append((t_start + offset + 1, ln))

    # Validate separator row and 5-column cell count on pipe lines
    cell_errors: List[str] = []
    if len(table_lines) < 2:
        cell_errors.append("Table missing separator row")
    else:
        sep_cells = [c.strip() for c in table_lines[1].strip().strip("|").split("|")]
        if len(sep_cells) != 5 or not all(re.fullmatch(r":?-{3,}:?", c) for c in sep_cells):
            cell_errors.append(f"Invalid table separator row: {table_lines[1]!r}")
    table_ids: List[str] = []
    for offset, ln in enumerate(table_lines):
        stripped = ln.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = [c.strip() for c in stripped.strip("|").split("|")]
        if len(cells) != 5:
            cell_errors.append(f"Line {t_start + offset + 1}: expected 5 cells, got {len(cells)}")
        if offset >= 2:
            id_m = re.fullmatch(r"`([^`]+)`", cells[0])
            if id_m:
                table_ids.append(id_m.group(1))
            else:
                cell_errors.append(f"Line {t_start + offset + 1}: bad Preset ID cell {cells[0]!r}")

    # Specimen sections between first ### and ## Font Sources & License
    sources_m = re.search(r"^##\s+Font Sources\s*&\s*License\b.*$", text, re.MULTILINE)
    sources_pos = sources_m.start() if sources_m else len(text)
    specimens_region = text[:sources_pos]
    spec_matches = list(
        re.finditer(r"^###\s+.+?\(`([^`]+)`\)\s*$", specimens_region, re.MULTILINE)
    )
    specimen_ids: List[str] = []
    specimen_links: Dict[str, List[str]] = {}
    for idx, sm in enumerate(spec_matches):
        pid = sm.group(1)
        specimen_ids.append(pid)
        sec_start = sm.end()
        sec_end = spec_matches[idx + 1].start() if idx + 1 < len(spec_matches) else len(specimens_region)
        sec_body = specimens_region[sec_start:sec_end]
        links = re.findall(r"!\[[^\]]*\]\((previews/[^)]+\.png)\)", sec_body)
        specimen_links[pid] = links

    sources_section = ""
    if sources_m:
        after_src = text[sources_m.end() :]
        next_h2 = re.search(r"^##\s+", after_src, re.MULTILINE)
        sources_section = after_src[: next_h2.start()] if next_h2 else after_src

    return {
        "count_header": count_header,
        "table_contiguous": len(bad_lines) == 0,
        "table_bad_lines": bad_lines,
        "table_cell_errors": cell_errors,
        "table_ids": table_ids,
        "specimen_ids": specimen_ids,
        "specimen_links": specimen_links,
        "has_sources_section": sources_m is not None,
        "sources_section": sources_section,
    }


def load_letters_manifest() -> List[Dict[str, Any]]:
    path = get_letters_json()
    assert path.is_file(), f"Missing letters_folder.json at {path}"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, list), "letters_folder.json must be a JSON array"
    return data


def load_progress() -> Dict[str, Any]:
    path = get_progress_json()
    assert path.is_file(), f"Missing progress.json at {path}"
    data = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), "progress.json must be a JSON object"
    return data


def normalize_indices(entry: Dict[str, Any]) -> List[int]:
    raw = entry.get("idx")
    if isinstance(raw, int):
        return [raw]
    if isinstance(raw, list) and all(isinstance(i, int) for i in raw):
        return list(raw)
    raise AssertionError(f"Invalid 'idx' field in progress entry: {entry!r}")


def normalize_files(entry: Dict[str, Any]) -> List[str]:
    if "files" in entry and isinstance(entry["files"], list):
        return [str(f) for f in entry["files"]]
    if "file" in entry and isinstance(entry["file"], str):
        return [entry["file"]]
    raise AssertionError(f"Missing 'file'/'files' field in progress entry: {entry!r}")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


# ---------------------------------------------------------------------------
# Dynamic 11-book family resolver & probe generators
# ---------------------------------------------------------------------------
def _progress_index_map(progress: Optional[Dict[str, Any]]) -> Dict[str, List[int]]:
    out: Dict[str, List[int]] = {}
    if not progress:
        return out
    for entry in progress.get("added", []):
        preset = entry.get("preset")
        if isinstance(preset, str):
            out.setdefault(preset, []).extend(normalize_indices(entry))
    return out


def classify_book_family(
    preset_id: str,
    meta: Dict[str, Any],
    preset_indices: Optional[Sequence[int]] = None,
) -> Optional[str]:
    pid = preset_id.lower()
    url = str(meta.get("source_url", "")).lower()
    pub = str(meta.get("source_publication", "")).lower()
    src = str(meta.get("source_image", "")).lower()
    blob = " ".join([pid, url, pub, src])

    # Exclude non-11-book baselines cleanly
    if pid in ORIGINAL_SOFTWEAR_PRESETS or pid in PRISCILLA_JUNIORS_PRESETS:
        return None
    if pid.startswith("brooks-") or pid.startswith("dmc-") or "abc-de-la-couture" in url:
        return None

    # Check explicit prefix / URL / publication markers first
    if pid.startswith("priscilla-filet-") or "priscillafiletc00robi" in blob or "priscilla filet" in pub:
        return "priscilla-filet"
    if pid.startswith("priscilla-netting-") or "priscillanetting00robi" in blob or "priscilla netting" in pub:
        return "priscilla-netting"
    if pid.startswith("dillmont-") or "alphabetefrdiest00dill" in blob or "alphabete für die stickerin" in pub or "alphabete fur die stickerin" in pub:
        return "dillmont"
    if pid.startswith("wilkie-") or "crossstitchembro00wilk" in blob or "wilkie" in pub:
        return "wilkie"
    if pid.startswith("kirchmaier-") or "filet_crochet_book_no_1" in blob or "filet_crochet_vol_2" in blob or "kirchmaier" in pub:
        return "kirchmaier"
    if pid.startswith("coats-") or "jpcoats" in blob or "coats" in pub:
        return "coats"
    if pid.startswith("toilette-") or "31962004370163" in blob or "toilette" in pub:
        return "toilette"
    if pid.startswith("broderies-") or "31962004370171" in blob or "broderies" in pub:
        return "broderies"
    if pid.startswith("hertz-") or "31962004370189" in blob or "hertz" in pub or "tapisserie" in pub:
        return "hertz"
    if pid.startswith("alexandre-") or "31962004370197" in blob or "alexandre" in pub:
        return "alexandre"
    if pid.startswith("variety-") or "varietyitaliancu00bost" in blob or "variety" in pub:
        return "variety"

    # Fallback: resolve by corpus index range in progress.json
    if preset_indices:
        idx_set = set(preset_indices)
        ranges = (
            ("dillmont", range(5, 60)),
            ("wilkie", range(60, 72)),
            ("kirchmaier", range(72, 84)),
            ("coats", range(87, 90)),
            ("toilette", range(90, 98)),
            ("broderies", range(99, 105)),
            ("hertz", range(105, 120)),
            ("alexandre", range(120, 126)),
            ("priscilla-filet", range(132, 150)),
            ("priscilla-netting", range(150, 163)),
            ("variety", range(163, 171)),
        )
        for book, rng in ranges:
            if any(i in rng for i in idx_set):
                return book
    return None


def resolve_presets_by_book(
    fonts_db: Dict[str, Dict[str, Any]],
    progress: Optional[Dict[str, Any]] = None,
) -> Dict[str, List[str]]:
    idx_map = _progress_index_map(progress)
    grouped: Dict[str, List[str]] = {book: [] for book in ALL_11_BOOKS}
    for pid in sorted(fonts_db.keys()):
        meta = fonts_db[pid].get("meta", {})
        book = classify_book_family(pid, meta, idx_map.get(pid))
        if book in grouped:
            grouped[book].append(pid)
    return grouped


def pick_representative_preset(
    preset_ids: Sequence[str],
    fonts_db: Dict[str, Dict[str, Any]],
) -> str:
    """Pick a stable representative preset (preferring rich alphabets with >= 6 glyphs)."""
    assert preset_ids, "Cannot pick representative from empty preset list"
    scored = sorted(
        preset_ids,
        key=lambda pid: (
            len(fonts_db[pid].get("glyphs", {})) < 6,
            -len(fonts_db[pid].get("glyphs", {})),
            pid,
        ),
    )
    return scored[0]


def pick_probe_text(
    glyph_keys: Sequence[str],
    *,
    max_chars: int = 4,
    multiline: bool = False,
) -> str:
    usable = [ch for ch in glyph_keys if ch and not ch.isspace()]
    assert usable, "Preset has no printable glyphs"
    # Prefer ASCII alphanumerics for deterministic fast probes
    preferred = [ch for ch in usable if ch.isascii() and ch.isalnum()]
    pool = preferred if len(preferred) >= min(max_chars, len(usable)) else usable
    chosen = pool[: max(1, min(max_chars, len(pool)))]
    if multiline and len(chosen) >= 2:
        mid = len(chosen) // 2
        return "".join(chosen[:mid]) + "\n" + "".join(chosen[mid:])
    return "".join(chosen)


def find_unsupported_char(glyph_keys: Sequence[str]) -> str:
    key_set = set(glyph_keys)
    for cand in ("@", "#", "$", "%", "!", "?", "9", "A", "a", "Ż", "Ω"):
        if cand not in key_set and cand.lower() not in key_set and cand.upper() not in key_set:
            return cand
    raise AssertionError("Could not find an unsupported probe character for preset")


def validate_svg_xml(
    svg_text: str,
    expected_total_cells: Optional[int] = None,
    expected_fg_cells: Optional[int] = None,
) -> Tuple[ET.Element, int, int]:
    root = ET.fromstring(svg_text)
    assert root.tag.endswith("svg"), f"SVG root tag is {root.tag!r}, expected <svg>"
    rects = [el for el in root.iter() if el.tag.endswith("rect")]
    cell_rects = [el for el in rects if el.get("stroke") == "#cccccc"]
    # Fallback for web app SVG export which emits only foreground rects (#141115)
    if not cell_rects:
        cell_rects = [
            el
            for el in rects
            if el.get("fill") not in (None, "none")
            and el.get("width") != "100%"
            and not (el.get("x") == "0" and el.get("y") == "0")
        ]
    fg_rects = [
        el
        for el in cell_rects
        if (el.get("fill") or "").lower() in ("#111111", "#111", "#000000", "#000", "#141115")
    ]
    if expected_total_cells is not None:
        assert len(cell_rects) == expected_total_cells, (
            f"Expected {expected_total_cells} stitch <rect> cells in SVG, got {len(cell_rects)}"
        )
    if expected_fg_cells is not None:
        assert len(fg_rects) == expected_fg_cells, (
            f"Expected {expected_fg_cells} foreground <rect> cells in SVG, got {len(fg_rects)}"
        )
    return root, len(cell_rects), len(fg_rects)


def audit_floats_direct(grid: Any, limit: int = 5) -> Tuple[int, int, int]:
    """Independently compute (long_float_count, max_bg_float, max_fg_float) on a 2D binary grid."""
    long_count = 0
    max_bg = 0
    max_fg = 0
    rows, cols = grid.shape
    for r in range(rows):
        if cols == 0:
            continue
        cur_val = bool(grid[r, 0])
        run_len = 1
        for c in range(1, cols):
            v = bool(grid[r, c])
            if v == cur_val:
                run_len += 1
            else:
                if cur_val:
                    max_fg = max(max_fg, run_len)
                else:
                    max_bg = max(max_bg, run_len)
                if run_len > limit:
                    long_count += 1
                cur_val = v
                run_len = 1
        if cur_val:
            max_fg = max(max_fg, run_len)
        else:
            max_bg = max(max_bg, run_len)
        if run_len > limit:
            long_count += 1
    return long_count, max_bg, max_fg


# ---------------------------------------------------------------------------
# Ephemeral HTTP server & headless Playwright context helpers
# ---------------------------------------------------------------------------
class _ReusableThreadingTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True
    daemon_threads = True


@contextlib.contextmanager
def serve_web_repo(web_repo: Optional[Path] = None) -> Iterator[str]:
    root = str((web_repo or get_web_repo()).resolve())

    class _QuietHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, directory=root, **kwargs)

        def log_message(self, format: str, *args: Any) -> None:
            pass

    httpd = _ReusableThreadingTCPServer(("127.0.0.1", 0), _QuietHandler)
    port = httpd.server_address[1]
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{port}"
    finally:
        httpd.shutdown()
        httpd.server_close()


@contextlib.contextmanager
def playwright_session(
    web_repo: Optional[Path] = None,
    *,
    embed: bool = False,
    accept_downloads: bool = True,
) -> Iterator[Tuple[Any, List[str], str]]:
    from playwright.sync_api import sync_playwright

    with serve_web_repo(web_repo) as base_url:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page(
                viewport={"width": 1440, "height": 900},
                accept_downloads=accept_downloads,
            )
            page_errors: List[str] = []
            page.on("pageerror", lambda err: page_errors.append(str(err)))
            # Deterministically block external Google Fonts requests
            page.route("**/*fonts.g*.com/**", lambda route: route.abort())

            url = f"{base_url}/index.html" + ("?embed=1" if embed else "")
            page.goto(url, wait_until="domcontentloaded")
            page.wait_for_function(
                "() => { const el = document.getElementById('export-dim-note');"
                " return el && el.textContent && el.textContent.includes('×'); }",
                timeout=15000,
            )
            try:
                yield page, page_errors, base_url
            finally:
                browser.close()


def parse_dim_note(dim_text: str) -> Tuple[int, int]:
    m = re.search(r"(\d+)\s*×\s*(\d+)", dim_text)
    assert m is not None, f"Could not parse W×H from #export-dim-note: {dim_text!r}"
    return int(m.group(1)), int(m.group(2))
