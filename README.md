# Bitmap Alphabet Chart

Bit-exact 1-bit bitmap alphabet typesetter for machine knitting (Brother KH-930 / KR-850), Fair Isle colorwork, and cross-stitch — part of the [Softwear Lab](https://softwear-lab.github.io/) studio.

## Features
- **19 active public-domain bit-exact built-in bitmap fonts**: 5 vintage alphabets from *Priscilla Juniors' Cross Stitch Book*, 1 blackletter alphabet from *The Priscilla Filet Crochet Book*, 1 lowercase alphabet from *A Variety of Italian Cutwork*, 2 from *Patterns for Cross Stitch* (Jenny Brooks Co., 1910), 1 from *L'ABC de la Couture* (DMC), 6 from Th. de Dillmont's *Alphabete für die Stickerin*, and 3 from 19th-century German/Harvard cross-stitch plates.
- **Deterministic typesetting**: Smart auto-kerning (prevents touching diagonals), letter/word/line spacing, alignment, padding, and fixed KH-930 canvas widths.
- **Brother Grid & Knit Gauge (4:3) views**: Bottom-up knit row numbering, 5/10 major gridlines, Fair Isle float `> N` warning overlay, and live KH-930 horizontal mirror preview.
- **Exports**: 1-to-1 1-bit PNG, upscaled numbered Visual Grid PNG, true 1-bit Windows BMP (`img2track` / `AYAB`), KH-930 horizontal mirror toggle, numbered vector Chart SVG, clipboard PNG copy, and 1-click handoff to Knitting Chart Generator inside the Softwear Lab Hub.
- **Bilingual EN / PL, 2-tab Help modal (`?`), & Light / Dark themes**: Synced automatically when embedded in the Softwear Lab Hub.

## Built-in Bitmap Fonts

| Preset ID | Label in App | Characters | Polish Diacritics | Height Metrics |
| --- | --- | --- | --- | --- |
| `priscilla-script-lower-7` | **Small Script 7** | `a–z`, `.` | 9 (`ą–ż`) | 4 x-h · 7 asc · 4 desc |
| `priscilla-block-lower-7` | **Small Block 7** | `a–z`, `.` | 9 (`ą–ż`) | 5 x-h · 7 asc · 3 desc |
| `priscilla-simple-caps-7` | **Simple Caps 7** | `A–Z`, `.` | 9 (`Ą–Ż`) | 7 cap |
| `priscilla-block-caps-8` | **Block Caps 8** | `A–Z`, `.` | 9 (`Ą–Ż`) | 8 cap |
| `priscilla-eleven-mesh-11` | **Eleven-Mesh 11 (Priscilla Towels)** | `A–Z` | 9 (`Ą–Ż`) | 11 cap |
| `brooks-numerals-6` | **Brooks Numerals 6** | `0–9` | — | 6 digit |
| `brooks-floral-caps-10` | **Brooks Floral Caps 10** | `A–Z` | — | 10 cap |
| `dmc-couture-caps-7` | **DMC Couture 7** | `A–Z`, `0–9` | 9 (`Ą–Ż`) | 7 cap · 7 digit |
| `dillmont-baroque-caps-28` | **Dillmont Baroque 28** | `A–Z` | — | 28 cap · 3 desc |
| `dillmont-rococo-caps-35` | **Dillmont Rococo 35** | `A–Z` | — | 35 cap |
| `dillmont-holbein-caps-7` | **Dillmont Holbein 7** | `A–Z`, `Æ`, `0–9`, `.` | 9 (`Ą–Ż`) | 7 cap · 7 digit |
| `dillmont-gothic-lower-7` | **Dillmont Gothic Lower 7** | `a–z`, `0–9`, `.` | 9 (`ą–ż`) | 7–8 x-h · 10–12 asc · 3–6 desc |
| `dillmont-gothic-caps-10` | **Dillmont Gothic Caps 10** | `A–Z`, `.` | 9 (`Ą–Ż`) | 9–10 cap · 3–5 desc |
| `priscilla-blackletter-lower-9` | **Priscilla Blackletter Lower 9** | `a–z` | 9 (`ą–ż`) | 9 x-h · 14 asc · 3 desc |
| `mab-italic-serif-9` | **Italic Serif Caps 9** | `A–Z`, `&`, `0–9` | 9 (`Ą–Ż`) | 9 cap/digit · 12 asc · 3 desc |
| `mab-ornate-script-9` | **Ornate Script 9** | `A–Z`, `a–z`, `.` | 18 (`Ą–Ż`, `ą–ż`) | 5 x-h · 9 cap · 7 desc |

<!-- Temporarily commented out: non-public-domain fonts
| `script-italic-11` | **Script Italic 11** | `a–z`, `A–Z`, `0–9` | 18 (`ą–ż`, `Ą–Ż`) | 6 x-h · 11 cap · 5 desc |
| `crossbar-lower-11` | **Crossbar Lower 11** | `a–z` | 9 (`ą–ż`) | 7 x-h · 11–12 asc · 6 desc |
| `kirchmaier-script-caps-17` | **Kirchmaier Script Caps 17** | `A–Z` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż` | 17 cap · 0 desc |

| `italian-cutwork-7` | **Italian Cutwork (7-row)** | `A–Z`, `a–z` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż`, `ą ć ę ł ń ó ś ź ż` | 7 cap · 4 x-ht · 9 asc · 4 desc |

| `dillmont-script-26` | **Dillmont Script (26-row)** | `A–Z`, `&`, `a–z`, `0–9`, `.` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż`, `ą ć ę ł ń ó ś ź ż` | 26 cap · 10 x-ht · 20 asc · 13 desc |

| `antique-cross-stitch-12` | **Antique Cross-Stitch (12-row)** | `A–Z`, `a–z` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż`, `ą ć ę ł ń ó ś ź ż` | 12 cap · 7 x-ht · 11 asc · 5 desc |

| `priscilla-filet-sans-9` | **Priscilla Filet Sans (9-row)** | `A–Z` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż` | 9 cap · 12 asc · 2 desc |

| `priscilla-filet-mini-7` | **Priscilla Filet Mini (7-row)** | `A–Z`, `0–9` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż` | 7 cap · 6 digit · 10 asc · 2 desc |

| `priscilla-filet-serif-9` | **Priscilla Filet Serif (9-row)** | `A–Z` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż` | 9 cap · 12 asc · 2 desc |

| `kirchmaier-serif-caps-9` | **Kirchmaier Serif (9-row)** | `A–Z`, `&` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż` | 9 cap · 12 asc · 2 desc |

| `italian-cutwork-uncial-10` | **Italian Cutwork Uncial (10-row)** | `A–Z`, `0–9` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż` | 10 cap · 7 digit · 5 desc |

| `mab-gothic-lower-7` | **MAB Gothic Lower (7-row)** | `a–z`, `0–9` | `ą ć ę ł ń ó ś ź ż` | 7 x-ht · 10 asc · 4 desc |

| `mab-blackletter-light-9` | **MAB Blackletter Light (9-row)** | `A–Z`, `0–9` | `Ą Ć Ę Ł Ń Ó Ś Ź Ż` | 9 cap · 6 digit · 3 desc |

### Script Italic 11 (`script-italic-11`)
![Script Italic 11 whole-alphabet specimen](previews/script-italic-11.png)

### Crossbar Lower 11 (`crossbar-lower-11`)
![Crossbar Lower 11 whole-alphabet specimen](previews/crossbar-lower-11.png)
-->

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

### Brooks Numerals 6 (`brooks-numerals-6`)
Digitized from *Patterns for Cross Stitch, 1913* — Plate 1 (`COPYRIGHT 1910`, Jenny Brooks Co., Salem, Mass.; Museum of Fine Arts, Boston copy) — crisp 6-row cross-stitch numerals (`1–9, 0`):

![Brooks Numerals 6 specimen](previews/brooks-numerals-6.png)

### Brooks Floral Caps 10 (`brooks-floral-caps-10`)
Digitized from *Patterns for Cross Stitch, 1913* — Plate 4 (`COPYRIGHT 1910`, Jenny Brooks Co., Salem, Mass.; Museum of Fine Arts, Boston copy) — 10-row uppercase cross-stitch capitals (`A–Z`) with centered rosette flourishes:

![Brooks Floral Caps 10 specimen](previews/brooks-floral-caps-10.png)

### DMC Couture 7 (`dmc-couture-caps-7`)
Digitized from [*L'ABC de la Couture*](https://archive.org/details/abc-de-la-couture) (*Bibliothèque D·M·C*, Éditions Th. de Dillmont, Mulhouse, France; printing `1034`, p. 15) — crisp 7-row French linen-marking capitals & numerals (`A–Z`, `0–9`, plus 9 uppercase Polish diacritics):

![DMC Couture 7 specimen](previews/dmc-couture-caps-7.png)

### Dillmont Baroque 28 (`dillmont-baroque-caps-28`)
Digitized from [*Alphabete für die Stickerin*](https://archive.org/details/alphabetefrdiest00dill) (*Bibliothek D·M·C*, Thérèse de Dillmont, Mulhouse, ca. 1900, `Tafeln 4–5`, pp. 8–9; Smithsonian Libraries copy) — bold 28-row scrolled baroque cross-stitch capitals (`A–Z`):

![Dillmont Baroque 28 specimen](previews/dillmont-baroque-caps-28.png)

### Dillmont Rococo 35 (`dillmont-rococo-caps-35`)
Digitized from [*Alphabete für die Stickerin*](https://archive.org/details/alphabetefrdiest00dill) (*Bibliothek D·M·C*, Thérèse de Dillmont, Mulhouse, ca. 1900, `Tafeln 6–8`, pp. 10–12; Smithsonian Libraries copy) — ornate 35-row Rococo leaf-medallion capitals (`A–Z`, with `J` aliased to `I` and a matching composite `Y`):

![Dillmont Rococo 35 specimen](previews/dillmont-rococo-caps-35.png)

### Dillmont Holbein 7 (`dillmont-holbein-caps-7`)
Digitized from [*Alphabete für die Stickerin*](https://archive.org/details/alphabetefrdiest00dill) (*Bibliothek D·M·C*, Thérèse de Dillmont, Mulhouse, ca. 1900, `Tafel 10`, p. 14; Smithsonian Libraries copy) — 1-stitch-wide 7-row Holbein serif capitals (`A–Z`, `Æ`), matching 7-row cross-stitch numerals (`0–9`, `.`), and 9 uppercase Polish diacritics:

![Dillmont Holbein 7 specimen](previews/dillmont-holbein-caps-7.png)

### Dillmont Gothic Lower 7 (`dillmont-gothic-lower-7`)
Digitized from [*Alphabete für die Stickerin*](https://archive.org/details/alphabetefrdiest00dill) (*Bibliothek D·M·C*, Thérèse de Dillmont, Mulhouse, ca. 1900, `Tafel 10`, p. 14; Smithsonian Libraries copy) — bold cross-stitch Gothic/Blackletter lowercase (`a–z`), numerals (`0–9`, `.`), and 9 lowercase Polish diacritics:

![Dillmont Gothic Lower 7 specimen](previews/dillmont-gothic-lower-7.png)

### Dillmont Gothic Caps 10 (`dillmont-gothic-caps-10`)
Digitized from [*Alphabete für die Stickerin*](https://archive.org/details/alphabetefrdiest00dill) (*Bibliothek D·M·C*, Thérèse de Dillmont, Mulhouse, ca. 1900, `Tafel 10`, p. 14; Smithsonian Libraries copy) — ornate 9–10 row cross-stitch Gothic/Blackletter capitals (`A–Z` with `J` aliased to `I`, `.`, plus 9 uppercase Polish diacritics):

![Dillmont Gothic Caps 10 specimen](previews/dillmont-gothic-caps-10.png)

### Priscilla Blackletter Lower 9 (`priscilla-blackletter-lower-9`)
Digitized from *The Priscilla Filet Crochet Book* (Belle Robinson, 1911, Fig. 126, p. 56; Archive.org `priscillafiletc00robi`, Public Domain), with Polish diacritics constructed from verbatim blackletter strokes.

![Priscilla Blackletter Lower 9 specimen](previews/priscilla-blackletter-lower-9.png)

### Italic Serif Caps 9 (`mab-italic-serif-9`)
Vintage 9-row italic serif capitals, ampersand, numerals, and Polish diacritics from red-on-cream cross-stitch plate `mab_31962004370171__p009__c01_alphabet.png`.

![Italic Serif Caps 9 specimen](previews/mab-italic-serif-9.png)

### Ornate Script 9 (`mab-ornate-script-9`)
Vintage ornate script cross-stitch capitals, lowercase, period, and 18 Polish diacritics from red-on-cream plate `mab_31962004370171__p007__c01_alphabet.png`.

![Ornate Script 9 specimen](previews/mab-ornate-script-9.png)

### Kirchmaier Script Caps 17 (`kirchmaier-script-caps-17`)
17-mesh ornate filet crochet script capitals from *The New Filet Crochet Book, Number 1* (Hugo W. Kirchmaier, Toledo, Ohio, 1912; Plate XV, No. 55, p. 35; Public Domain), with constructed J and uppercase Polish diacritics.

![Kirchmaier Script Caps 17 specimen](previews/kirchmaier-script-caps-17.png)

### Italian Cutwork (7-row) (`italian-cutwork-7`)
7-row uppercase and 4-row x-height italic filet/cutwork alphabet digitized from *A Variety of Italian Cutwork* (Boston, p. 23, charts c01–c02; Public Domain).

![Italian Cutwork (7-row) specimen](previews/italian-cutwork-7.png)

### Dillmont Script (26-row) (`dillmont-script-26`)
26-row calligraphic script capitals paired with 10-row x-height lowercase, numerals, and Polish diacritics digitized from *Alphabete für die Stickerin* (Tafeln 1–3, pp. 5–7; Smithsonian Libraries CC0 1.0).

![Dillmont Script (26-row) specimen](previews/dillmont-script-26.png)

### Antique Cross-Stitch (12-row) (`antique-cross-stitch-12`)
19th-century German Blackletter cross-stitch alphabet (12-row capitals paired with 7-row x-height lowercase and full Polish diacritics) digitized from Harvard Library `mab_31962004370171` p. 4 and Bayerische Staatsbibliothek `mab_31962004370189` pp. 2–3 (Public Domain).

![Antique Cross-Stitch (12-row) specimen](previews/antique-cross-stitch-12.png)

### Priscilla Filet Sans (9-row) (`priscilla-filet-sans-9`)
9-row single-stitch sans-serif filet crochet capitals (`A–Z` + Polish diacritics) digitized from *The Priscilla Filet Crochet Book* (Belle Robinson, 1911, Fig. 11, p. 12; Public Domain).

![Priscilla Filet Sans (9-row) specimen](previews/priscilla-filet-sans-9.png)

### Priscilla Filet Mini (7-row) (`priscilla-filet-mini-7`)
Compact 7-row serif filet crochet capitals (`A–Z` + Polish diacritics) paired with matching 6-row numerals (`0–9`) digitized from *The Priscilla Filet Crochet Book* (Belle Robinson, 1911, Figs. 128 & 130, p. 56; Public Domain).

![Priscilla Filet Mini (7-row) specimen](previews/priscilla-filet-mini-7.png)

### Priscilla Filet Serif (9-row) (`priscilla-filet-serif-9`)
9-row flared-serif filet crochet capitals (`A–Z` + Polish diacritics) digitized from *The Priscilla Filet Crochet Book* (Belle Robinson, 1911, Fig. 127, p. 56) and *The Priscilla Netting Book* (Fig. 99, p. 44; Public Domain).

![Priscilla Filet Serif (9-row) specimen](previews/priscilla-filet-serif-9.png)

### Kirchmaier Serif (9-row) (`kirchmaier-serif-caps-9`)
9-row Victorian slab-serif filet crochet capitals (`A–Z`, `&` + Polish diacritics) digitized from Hugo W. Kirchmaier's *The New Filet Crochet Book, Number 1* (1912, No. 56, 9 meshes, p. 34; Public Domain).

![Kirchmaier Serif (9-row) specimen](previews/kirchmaier-serif-caps-9.png)

### Italian Cutwork Uncial (10-row) (`italian-cutwork-uncial-10`)
Ornate 10-row Italian Uncial/Lombardic filet & cutwork capitals (`A–Z` + Polish diacritics) paired with matching 7-row numerals (`0–9`) digitized from *A Variety of Italian Cutwork* (Boston, p. 28; Public Domain).

![Italian Cutwork Uncial (10-row) specimen](previews/italian-cutwork-uncial-10.png)

### MAB Gothic Lower (7-row) (`mab-gothic-lower-7`)
Compact 7-row x-height narrow Gothic/Fraktur lowercase alphabet (`a–z` + Polish diacritics) and matching numerals (`0–9`) digitized from Harvard Library plate `mab_31962004370171` p. 5 (Public Domain).

![MAB Gothic Lower (7-row) specimen](previews/mab-gothic-lower-7.png)

### MAB Blackletter Light (9-row) (`mab-blackletter-light-9`)
Delicate open/lace 9-row Blackletter cross-stitch capitals (`A–Z` + Polish diacritics) paired with matching italic numerals (`0–9`) digitized from Harvard Library plate `mab_31962004370171` p. 8 (Public Domain).

![MAB Blackletter Light (9-row) specimen](previews/mab-blackletter-light-9.png)

## Font Sources & License
- **Priscilla Cross Stitch presets (`priscilla-script-lower-7`, `priscilla-block-lower-7`, `priscilla-simple-caps-7`, `priscilla-block-caps-8`, `priscilla-eleven-mesh-11`)**: Cross-stitch charts sourced from pages 30–32 of [*Priscilla Juniors' Cross Stitch Book*](https://archive.org/details/PriscillaJuniorsCrossStitchBook) (The Priscilla Publishing Company, Boston, 1914), archived on the Internet Archive.
- **Priscilla Blackletter (`priscilla-blackletter-lower-9`)**: Filet crochet lowercase alphabet sourced from Fig. 126 (p. 56) of [*The Priscilla Filet Crochet Book*](https://archive.org/details/priscillafiletc00robi) (Belle Robinson, Priscilla Publishing Co., Boston, 1911).
- **Italian Cutwork (`italian-cutwork-7`)**: Uppercase & lowercase alphabet (`A–Z`, `a–z` + Polish diacritics) sourced from p. 23 (charts `c01`–`c02`) of [*A Variety of Italian Cutwork*](https://archive.org/details/varietyitaliancu00bost) (Boston, pre-1929).
- **Brooks font presets (`brooks-numerals-6`, `brooks-floral-caps-10`)**: Cross-stitch charts sourced from Plates 1 and 4 (`COPYRIGHT 1910`) of *Patterns for Cross Stitch, 1913* (Jenny Brooks Co., Salem, Mass.; Museum of Fine Arts, Boston copy).
- **DMC Couture 7 (`dmc-couture-caps-7`)**: Cross-stitch alphabet & numerals sourced from page 15 of [*L'ABC de la Couture*](https://archive.org/details/abc-de-la-couture) (*Bibliothèque D·M·C*, Éditions Th. de Dillmont, Mulhouse, France; printing `1034`). Public Domain in France/EU (expired 2005).
- **Dillmont font presets (`dillmont-script-26`, `dillmont-baroque-caps-28`, `dillmont-rococo-caps-35`, `dillmont-holbein-caps-7`, `dillmont-gothic-lower-7`, `dillmont-gothic-caps-10`)**: Cross-stitch calligraphic script, baroque, rococo, holbein serif, and gothic/blackletter alphabets sourced from `Tafeln 1–8, 10` (pp. 5–12, 14) of [*Alphabete für die Stickerin*](https://archive.org/details/alphabetefrdiest00dill) (*Bibliothek D·M·C*, Thérèse de Dillmont, Mulhouse, ca. 1900; Smithsonian Libraries copy, DOI `10.5479/sil.183208.39088003382769`). Public Domain / CC0 1.0 Universal.
- **Antique Cross-Stitch Lower (11r) (`antique-cross-stitch-12`)**: 19th-century German cross-stitch lowercase alphabet (`a–z` + Polish diacritics) sourced from Bayerische Staatsbibliothek digitized plate `mab_31962004370189` p. 3 (Public Domain).
- **MAB Italic Serif & Ornate Script (`mab-italic-serif-9`, `mab-ornate-script-9`)**: Vintage red-on-cream cross-stitch/embroidery plates `mab_31962004370171` pp. 7 & 9 (Harvard Library; Public Domain).
- **License**: Original 19th-century and 1900–1914 charts are in the **Public Domain** (pre-1931 / Smithsonian CC0 1.0); *L'ABC de la Couture* is in the **Public Domain in France/EU**. All digitized 1-bit bitmap font data, specimen previews, and added Polish diacritic composites are dedicated to the public domain under [**CC0 1.0 Universal**](https://creativecommons.org/publicdomain/zero/1.0/).

## Local Testing
```bash
python3 -m http.server 8000
python3 tests/test_alphabet.py
```
