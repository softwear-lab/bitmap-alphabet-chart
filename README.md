# Bitmap Alphabet Chart

Bit-exact 1-bit bitmap alphabet typesetter for machine knitting (Brother KH-930 / KR-850), Fair Isle colorwork, and cross-stitch — part of the [Softwear Lab](https://softwear-lab.github.io/) studio.

## Features
- **Bit-exact built-in bitmap fonts**: `script-italic-11` (`a–z`, `A–Z`, `0–9`, + all 18 Polish diacritics) and `crossbar-lower-11` (`a–z` + 9 lowercase Polish diacritics).
- **Deterministic typesetting**: Smart auto-kerning (prevents touching diagonals), letter/word/line spacing, alignment, padding, and fixed KH-930 canvas widths.
- **Brother Grid & Knit Gauge (4:3) views**: Bottom-up knit row numbering, 5/10 major gridlines, Fair Isle float `> N` warning overlay, and live KH-930 horizontal mirror preview.
- **Exports**: 1-to-1 1-bit PNG, KH-930 horizontally mirrored 1-bit PNG, numbered vector SVG chart, and 1-click handoff to Knitting Chart Generator inside the Softwear Lab Hub.
- **Bilingual EN / PL & Light / Dark themes**: Synced automatically when embedded in the Softwear Lab Hub.

## Local Testing
```bash
python3 -m http.server 8000
python3 tests/test_alphabet.py
```
