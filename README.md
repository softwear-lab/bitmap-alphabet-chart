# Bitmap Alphabet Chart

Bit-exact 1-bit bitmap alphabet typesetter for machine knitting (Brother KH-930 / KR-850), Fair Isle colorwork, and cross-stitch — part of the [Softwear Lab](https://softwear-lab.github.io/) studio.

## Features
- **7 bit-exact built-in bitmap fonts**: `script-italic-11`, `crossbar-lower-11`, plus 5 vintage cross-stitch alphabets digitized from *Priscilla Juniors' Cross Stitch Book* (`priscilla-script-lower-7`, `priscilla-block-lower-7`, `priscilla-simple-caps-7`, `priscilla-block-caps-8`, `priscilla-eleven-mesh-11`) — all with matching Polish diacritics (`ą ć ę ł ń ó ś ź ż` / `Ą Ć Ę Ł Ń Ó Ś Ź Ż`).
- **Deterministic typesetting**: Smart auto-kerning (prevents touching diagonals), letter/word/line spacing, alignment, padding, and fixed KH-930 canvas widths.
- **Brother Grid & Knit Gauge (4:3) views**: Bottom-up knit row numbering, 5/10 major gridlines, Fair Isle float `> N` warning overlay, and live KH-930 horizontal mirror preview.
- **Exports**: 1-to-1 1-bit PNG, upscaled numbered Visual Grid PNG, true 1-bit Windows BMP (`img2track` / `AYAB`), KH-930 horizontal mirror toggle, numbered vector Chart SVG, clipboard PNG copy, and 1-click handoff to Knitting Chart Generator inside the Softwear Lab Hub.
- **Bilingual EN / PL, 2-tab Help modal (`?`), & Light / Dark themes**: Synced automatically when embedded in the Softwear Lab Hub.

## Built-in Bitmap Fonts

| Preset ID | Label in App | Characters | Polish Diacritics | Height Metrics |
| --- | --- | --- | --- | --- |
| `script-italic-11` | **Script Italic 11** | `a–z`, `A–Z`, `0–9` | 18 (`ą–ż`, `Ą–Ż`) | 6 x-h · 11 cap · 5 desc |
| `crossbar-lower-11` | **Crossbar Lower 11** | `a–z` | 9 (`ą–ż`) | 7 x-h · 11–12 asc · 6 desc |
| `priscilla-script-lower-7` | **Small Script 7** | `a–z`, `.` | 9 (`ą–ż`) | 4 x-h · 7 asc · 4 desc |
| `priscilla-block-lower-7` | **Small Block 7** | `a–z`, `.` | 9 (`ą–ż`) | 5 x-h · 7 asc · 3 desc |
| `priscilla-simple-caps-7` | **Simple Caps 7** | `A–Z`, `.` | 9 (`Ą–Ż`) | 7 cap |
| `priscilla-block-caps-8` | **Block Caps 8** | `A–Z`, `.` | 9 (`Ą–Ż`) | 8 cap |
| `priscilla-eleven-mesh-11` | **Eleven-Mesh 11 (Priscilla Towels)** | `A–Z` | 9 (`Ą–Ż`) | 11 cap |

### Script Italic 11 (`script-italic-11`)
![Script Italic 11 whole-alphabet specimen](previews/script-italic-11.png)

### Crossbar Lower 11 (`crossbar-lower-11`)
![Crossbar Lower 11 whole-alphabet specimen](previews/crossbar-lower-11.png)

### Small Script 7 (`priscilla-script-lower-7`)
Digitized from [*Priscilla Juniors' Cross Stitch Book*](https://archive.org/details/PriscillaJuniorsCrossStitchBook) (1914, p. 30) — slanted lowercase script (`a–z`, `.`, plus 9 lowercase Polish diacritics):

![Small Script 7 whole-alphabet specimen](previews/priscilla-script-lower-7.png)

### Small Block 7 (`priscilla-block-lower-7`)
Digitized from [*Priscilla Juniors' Cross Stitch Book*](https://archive.org/details/PriscillaJuniorsCrossStitchBook) (1914, p. 30) — compact serifed lowercase block letters (`a–z`, `.`, plus 9 lowercase Polish diacritics):

![Small Block 7 whole-alphabet specimen](previews/priscilla-block-lower-7.png)

### Simple Caps 7 (`priscilla-simple-caps-7`)
Digitized from [*Priscilla Juniors' Cross Stitch Book*](https://archive.org/details/PriscillaJuniorsCrossStitchBook) (1914, p. 31) — delicate 7-row eyelet-serif capitals (`A–Z`, `.`, plus 9 uppercase Polish diacritics):

![Simple Caps 7 whole-alphabet specimen](previews/priscilla-simple-caps-7.png)

### Block Caps 8 (`priscilla-block-caps-8`)
Digitized from [*Priscilla Juniors' Cross Stitch Book*](https://archive.org/details/PriscillaJuniorsCrossStitchBook) (1914, p. 31) — bold 8-row slab-serif capitals (`A–Z`, `.`, plus 9 uppercase Polish diacritics):

![Block Caps 8 whole-alphabet specimen](previews/priscilla-block-caps-8.png)

### Eleven-Mesh 11 (`priscilla-eleven-mesh-11`)
Digitized from [*Priscilla Juniors' Cross Stitch Book*](https://archive.org/details/PriscillaJuniorsCrossStitchBook) (1914, p. 32, "Suitable for Towels") — ornate 11-row notched-serif capitals (`A–Z`, plus 9 uppercase Polish diacritics):

![Eleven-Mesh 11 whole-alphabet specimen](previews/priscilla-eleven-mesh-11.png)

## Font Sources & License
- **Priscilla font presets (`priscilla-script-lower-7`, `priscilla-block-lower-7`, `priscilla-simple-caps-7`, `priscilla-block-caps-8`, `priscilla-eleven-mesh-11`)**: Cross-stitch charts sourced from pages 30–32 of [*Priscilla Juniors' Cross Stitch Book*](https://archive.org/details/PriscillaJuniorsCrossStitchBook) (The Priscilla Publishing Company, Boston, 1914), archived on the Internet Archive.
- **License**: The original 1914 printed cross-stitch charts are in the **Public Domain** (published prior to 1929 in the United States; no known copyright restrictions). The digitized 1-bit bitmap font data, specimen previews, and added Polish diacritic composites are dedicated to the public domain under [**CC0 1.0 Universal**](https://creativecommons.org/publicdomain/zero/1.0/).

## Local Testing
```bash
python3 -m http.server 8000
python3 tests/test_alphabet.py
```
