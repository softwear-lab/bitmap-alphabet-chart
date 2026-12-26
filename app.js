/* ==========================================================================
   Bitmap Alphabet Chart - Deterministic 1-Bit Typesetter for Machine Knitting
   Bit-exact port of softwear-lab/machine-knitting-workspace/tools/bitmap_alphabet_chart.py
   ========================================================================== */

(function () {
  'use strict';

  const KH930_MAX_NEEDLES = 200;

  const PRISCILLA_JUNIORS_1914_PRESETS = new Set([
    'priscilla-script-lower-7',
    'priscilla-block-lower-7',
    'priscilla-simple-caps-7',
    'priscilla-block-caps-8',
    'priscilla-eleven-mesh-11',
  ]);

  const I18N = {
    en: {
      textHeading: 'Text to Knit',
      fontHeading: 'Bitmap Font',
      alignLabel: 'Alignment',
      alignLeft: 'Left',
      alignCenter: 'Center',
      alignRight: 'Right',
      fineTune: 'Spacing & Fine-Tune',
      letterGap: 'Letter Gap',
      wordSpace: 'Word Space',
      lineGap: 'Line Gap',
      maxFloat: 'Max Float (sts)',
      padX: 'Pad X (sts)',
      padY: 'Pad Y (rows)',
      canvasWidth: 'Fixed Width (0 = auto, e.g. 24 or 60)',
      autoKern: 'Smart Auto-Kerning',
      invertPolarity: 'Invert Polarity (White text on Black)',
      glyphMap: 'Available Glyphs',
      exportOptions: 'Export options',
      exportMirrorKh930: 'Mirror PNG/BMP (KH-930)',
      pngModeLabel: 'PNG style',
      pngModeBitmap: '1:1 Bitmap',
      pngModeGrid: 'Visual Grid',
      exportBmp: '1-bit BMP',
      exportSvg: 'Chart SVG',
      copyPng: 'Copy PNG',
      downloadPng: 'Download 1-bit PNG',
      downloadGridPng: 'Download Visual Grid PNG',
      openInChartGen: 'Open in Chart Generator',
      help: 'Help',
      viewBrotherGrid: 'Brother Grid',
      viewKnitGauge: 'Knit Gauge (4:3)',
      showFloats: 'Floats',
      mirrorPreview: 'KH-930 Mirror',
      kh930Ok: 'KH-930 OK',
      kh930Over: 'Over 200 sts',
      missingWarn: 'Skipped: ',
      toastDownloaded: 'Downloaded ',
      toastCopiedPng: 'Copied 1-to-1 PNG to clipboard',
      toastCopyFailed: 'Clipboard copy unsupported in this browser',
      toastSent: 'Sent bit-exact chart to Chart Generator',
      floatsSafe: 'Floats OK (max ',
      floatsWarn: 'Floats >',
      tipMaxFloat: 'Consecutive stitches of one color before Fair Isle float warning highlights.',
      tipCanvasWidth: 'Centers text inside an exact stitch width (e.g. 24 for punchcards or 60–200 for KH-930).',
      tipAutoKern: 'Tightens letter pairs cleanly without allowing foreground pixels to touch diagonally.',
      tipMirror: 'Flips 1-to-1 PNG & 1-bit BMP horizontally so lettering reads correctly on the knit side when worked purl-side facing you on Brother machines.',
      helpTitle: 'Bitmap Alphabet Chart — Help',
      helpTabGuide: 'Guide',
      helpTabTips: 'Shortcuts & Tips',
      helpS1Title: 'Type Text & Polish Diacritics',
      helpS1Body: 'Enter single or multi-line words in <strong>Text to Knit</strong>. Click the quick-insert chips (<code>ą ć ę ł ń ó ś ź ż</code>) or expand <strong>Available Glyphs</strong> to insert any supported character.',
      helpS2Title: 'Pick Font & Spacing',
      helpS2Body: 'Switch between 7 built-in bit-exact fonts (including 5 vintage 1914 <em>Priscilla</em> cross-stitch alphabets — click the <strong>Source</strong> info icon next to <strong>Bitmap Font</strong> for attribution &amp; license). Open <strong>Spacing &amp; Fine-Tune</strong> to adjust kerning, padding, or fixed KH-930 / 24-stitch width.',
      helpS3Title: 'Check Floats & Knit Proportions',
      helpS3Body: 'Toggle <strong>Knit Gauge (4:3)</strong> to preview real stockinette proportions and enable <strong>Floats</strong> to spot long Fair Isle carries (&gt;5 stitches).',
      helpS4Title: 'Export for Brother KH-930 or Chart Generator',
      helpS4Body: 'Expand <strong>Export options</strong> to mirror 1-to-1 PNG/BMP for Brother KH-930, download true <strong>1-bit BMP</strong> (img2track / AYAB), export numbered <strong>Chart SVG</strong> or <strong>Visual Grid PNG</strong>, copy to clipboard, or hand off directly to <strong>Chart Generator</strong>.',
      helpShortcutsHeading: 'Keyboard Shortcuts',
      scHelp: 'Open or close this Help modal (outside text box)',
      scEsc: 'Close Help modal',
      scZoom: 'Zoom preview in / out (outside text box)',
      scZoomReset: 'Reset preview zoom to 100%',
      scFontNav: 'Previous / next font (or swipe preview)',
      catAll: 'All',
      catCompact: '≤9r',
      catMedium: '10–16r',
      catDisplay: '17+r',
      catScript: 'Script',
      catGothic: 'Gothic',
      catSerif: 'Serif',
      catBlock: 'Block',
      catLower: 'a–z',
      catDigits: '0–9',
      fontSearchPlaceholder: 'Search fonts...',
      fontEmpty: 'No fonts match this filter.',
      prevFont: 'Previous font (←)',
      nextFont: 'Next font (→)',
      helpMachineHeading: 'Brother KH-930 / KR-850 & AYAB Tips',
      tipMachine1: '<strong>Mirroring text:</strong> On single-bed Brother machines the purl side faces you while knitting, so always enable <strong>Mirror PNG/BMP (KH-930)</strong> for legible right-side lettering.',
      tipMachine2: '<strong>True 1-bit BMP:</strong> Exports an uncompressed 1bpp Windows BMP accepted natively by <code>img2track</code> and <code>AYAB</code> without color-depth warnings.',
      tipMachine3: '<strong>200-needle limit:</strong> Watch the <code>KH-930 OK</code> badge in the footer; wrap long phrases onto 2 lines if width exceeds 200 stitches.',
      helpFaqHeading: 'Troubleshooting',
      faq1: '<strong>Skipped characters warning:</strong> <code>Crossbar Lower 11</code> has lowercase letters &amp; Polish diacritics only — switch to <code>Script Italic 11</code> for digits or uppercase letters.',
      faq2: '<strong>Long Fair Isle floats between words:</strong> Reduce <strong>Word Space</strong> or knit lettering in Double-Bed Jacquard (KR-850) / Birdseye backing.',
      fontInfoBtn: 'Source',
      fontInfoTitle: 'Font Source & License',
      fontInfoSourceLabel: 'Chart Source',
      fontInfoLicenseLabel: 'License',
      fontInfoGlyphsLabel: 'Characters & Metrics',
      fontInfoDefaultSource: 'Digitized 1-bit needlework alphabet specimen included with Softwear Lab.',
      fontInfoDefaultLicense: 'Digitized bitmap font data & Polish diacritic composites: CC0 1.0 Universal (Public Domain Dedication).',
      fontInfoPriscillaLicensePrefix: 'Original 1914 printed cross-stitch charts: Public Domain (pre-1929 US publication). Digitized 1-bit font data & Polish diacritics: '
    },
    pl: {
      textHeading: 'Tekst do Dziania',
      fontHeading: 'Font Pikselowy',
      alignLabel: 'Wyrównanie',
      alignLeft: 'Lewo',
      alignCenter: 'Środek',
      alignRight: 'Prawo',
      fineTune: 'Odstępy i Dostrajanie',
      letterGap: 'Odstęp Liter',
      wordSpace: 'Spacja',
      lineGap: 'Odstęp Linii',
      maxFloat: 'Maks. Przeciąg (ocz.)',
      padX: 'Margines X (ocz.)',
      padY: 'Margines Y (rz.)',
      canvasWidth: 'Stała Szerokość (0 = auto, np. 24 lub 60)',
      autoKern: 'Auto-Kerning',
      invertPolarity: 'Odwróć Polaryzację (Biały tekst na czarnym)',
      glyphMap: 'Dostępne Znaki',
      exportOptions: 'Opcje eksportu',
      exportMirrorKh930: 'Lustro PNG/BMP (KH-930)',
      pngModeLabel: 'Styl PNG',
      pngModeBitmap: 'Bitmapa 1:1',
      pngModeGrid: 'Siatka z Nr',
      exportBmp: 'BMP 1-bit',
      exportSvg: 'Schemat SVG',
      copyPng: 'Kopiuj PNG',
      downloadPng: 'Pobierz PNG 1-bit',
      downloadGridPng: 'Pobierz Siatkę PNG',
      openInChartGen: 'Otwórz w Generatorze Schematów',
      help: 'Pomoc',
      viewBrotherGrid: 'Siatka Brother',
      viewKnitGauge: 'Podgląd Dzianiny (4:3)',
      showFloats: 'Przeciągi',
      mirrorPreview: 'Lustro KH-930',
      kh930Ok: 'KH-930 OK',
      kh930Over: 'Ponad 200 ocz.',
      missingWarn: 'Pominięto: ',
      toastDownloaded: 'Pobrano ',
      toastCopiedPng: 'Skopiowano PNG 1:1 do schowka',
      toastCopyFailed: 'Kopiowanie obrazu nie jest wspierane w tej przeglądarce',
      toastSent: 'Wysłano schemat do Generatora Schematów',
      floatsSafe: 'Przeciągi OK (maks. ',
      floatsWarn: 'Przeciągi >',
      tipMaxFloat: 'Liczba kolejnych oczek jednego koloru, powyżej której pojawi się ostrzeżenie o długim przeciągu Fair Isle.',
      tipCanvasWidth: 'Wyśrodkowuje napis w dokładnej liczbie oczek (np. 24 dla karty perforowanej lub 60–200 dla KH-930).',
      tipAutoKern: 'Zacieśnia pary liter bez dopuszczania do stykania się pikseli po przekątnej.',
      tipMirror: 'Odbija PNG 1:1 i BMP 1-bit w poziomie, aby napis był czytelny na prawej stronie dzianiny na maszynach Brother.',
      helpTitle: 'Składacz Alfabetów — Pomoc',
      helpTabGuide: 'Instrukcja',
      helpTabTips: 'Skróty i Wskazówki',
      helpS1Title: 'Wpisz Tekst i Polskie Znaki',
      helpS1Body: 'Wpisz jedno- lub wieloliniowy napis w polu <strong>Tekst do Dziania</strong>. Kliknij przyciski (<code>ą ć ę ł ń ó ś ź ż</code>) lub rozwiń <strong>Dostępne Znaki</strong>, aby wstawić dowolną literę.',
      helpS2Title: 'Wybierz Font i Odstępy',
      helpS2Body: 'Przełączaj między wbudowanymi historycznymi alfabetami, filtruj je według wysokości rzędów i stylu albo przewijaj strzałkami / gestem przesunięcia na podglądzie. Kliknij ikonę <strong>Źródło</strong>, aby zobaczyć źródło i licencję.',
      helpS3Title: 'Sprawdź Przeciągi i Proporcje Dzianiny',
      helpS3Body: 'Przełącz na <strong>Podgląd Dzianiny (4:3)</strong>, aby zobaczyć rzeczywiste proporcje oczek, oraz włącz <strong>Przeciągi</strong>, aby wyłapać nitki dłuższe niż 5 oczek.',
      helpS4Title: 'Eksport dla Brother KH-930 lub Generatora',
      helpS4Body: 'Rozwiń <strong>Opcje eksportu</strong>, aby włączyć lustrzane odbicie dla KH-930, pobrać <strong>BMP 1-bit</strong> (img2track / AYAB), <strong>Schemat SVG</strong> lub <strong>Siatkę PNG</strong>, skopiować obraz lub wysłać bezpośrednio do <strong>Generatora Schematów</strong>.',
      helpShortcutsHeading: 'Skróty Klawiszowe',
      scHelp: 'Otwórz lub zamknij okno Pomocy (poza polem tekstowym)',
      scEsc: 'Zamknij okno Pomocy',
      scZoom: 'Powiększ / pomniejsz podgląd (poza polem tekstowym)',
      scZoomReset: 'Zresetuj powiększenie do 100%',
      scFontNav: 'Poprzedni / następny font (lub przesuń palcem podgląd)',
      catAll: 'Wszystkie',
      catCompact: '≤9 rz.',
      catMedium: '10–16 rz.',
      catDisplay: '17+ rz.',
      catScript: 'Pisane',
      catGothic: 'Gotyckie',
      catSerif: 'Szeryfowe',
      catBlock: 'Blokowe',
      catLower: 'a–z',
      catDigits: '0–9',
      fontSearchPlaceholder: 'Szukaj fontu...',
      fontEmpty: 'Brak fontów pasujących do filtra.',
      prevFont: 'Poprzedni font (←)',
      nextFont: 'Następny font (→)',
      helpMachineHeading: 'Wskazówki Brother KH-930 / KR-850 i AYAB',
      tipMachine1: '<strong>Odbicie lustrzane napisów:</strong> Na jednołożowej maszynie Brother widzisz lewą stronę dzianiny — zawsze włącz <strong>Lustro PNG/BMP (KH-930)</strong>, aby tekst był czytelny po prawej stronie.',
      tipMachine2: '<strong>Prawdziwe BMP 1-bit:</strong> Zapisuje nieskompresowany 1-bitowy plik Windows BMP akceptowany bezpośrednio przez <code>img2track</code> i <code>AYAB</code>.',
      tipMachine3: '<strong>Limit 200 igieł:</strong> Kontroluj etykietę <code>KH-930 OK</code> w stopce; podziel długi napis na 2 linie, jeśli przekracza 200 oczek.',
      helpFaqHeading: 'Rozwiązywanie Problemów',
      faq1: '<strong>Ostrzeżenie o pominiętych znakach:</strong> <code>Crossbar Lower 11</code> zawiera tylko małe litery i polskie znaki — użyj <code>Script Italic 11</code> dla cyfr i wielkich liter.',
      faq2: '<strong>Długie przeciągi między wyrazami:</strong> Zmniejsz <strong>Spację</strong> lub dziergaj napis jako żakard dwułożowy (KR-850).',
      fontInfoBtn: 'Źródło',
      fontInfoTitle: 'Źródło i Licencja Fontu',
      fontInfoSourceLabel: 'Źródło schematu',
      fontInfoLicenseLabel: 'Licencja',
      fontInfoGlyphsLabel: 'Znaki i wymiary',
      fontInfoDefaultSource: 'Zdigitalizowana 1-bitowa tablica alfabetu dołączona do Softwear Lab.',
      fontInfoDefaultLicense: 'Zdigitalizowane dane bitmapowe i polskie znaki diakrytyczne: CC0 1.0 Universal (domena publiczna).',
      fontInfoPriscillaLicensePrefix: 'Oryginalne drukowane schematy z 1914 r.: Domena publiczna (publikacja sprzed 1929 r. w USA). Zdigitalizowane bitmapy i polskie znaki: '
    }
  };

  const ZOOM_STEPS = [0.15, 0.25, 0.35, 0.5, 0.75, 1.0, 1.25, 1.5, 2.0, 2.5, 3.0, 4.0, 5.0, 6.0];

  let currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
  let currentLang = 'en';
  let activeFontKey = 'priscilla-script-lower-7'; // was 'script-italic-11' (temporarily commented out: non-public-domain)
  let activeCategory = 'all';
  let fontSearchQuery = '';
  let activeAlign = 'center';
  let activeView = 'grid';
  let activePngStyle = 'bitmap';
  let zoomLevel = 1.0;
  let lastGrid = [];
  let lastFloatStats = null;
  const fontMetaIndex = new Map();

  const SVG_SUN = '<svg class="sl-icon sl-icon-md" viewBox="0 0 24 24"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>';
  const SVG_MOON = '<svg class="sl-icon sl-icon-md" viewBox="0 0 24 24"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';

  function t(key) {
    return (I18N[currentLang] && I18N[currentLang][key]) || I18N.en[key] || key;
  }

  function updatePrimaryDownloadLabel() {
    const lbl = document.getElementById('btn-download-png-label');
    if (lbl) {
      lbl.textContent = activePngStyle === 'grid' ? t('downloadGridPng') : t('downloadPng');
    }
  }

  function applyTheme(theme) {
    currentTheme = theme === 'light' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', currentTheme);
    try { localStorage.setItem('theme', currentTheme); } catch (e) {}
    const btn = document.getElementById('theme-toggle-btn');
    if (btn) btn.innerHTML = currentTheme === 'light' ? SVG_MOON : SVG_SUN;
    renderCanvas();
  }

  function isLocalDevHost() {
    return window.location.protocol === 'file:' ||
      window.location.hostname === 'localhost' ||
      window.location.hostname === '127.0.0.1';
  }

  function isTrustedSoftwearOrigin(origin) {
    if (origin === 'https://softwear-lab.github.io') return true;
    if (window.location.origin && window.location.origin !== 'null' && origin === window.location.origin) return true;
    if (window.location.protocol === 'file:' && origin === 'null') return true;
    if (isLocalDevHost() && /^https?:\/\/(127\.0\.0\.1|localhost)(:\d+)?$/.test(origin)) return true;
    return false;
  }

  function getSoftwearParentTargetOrigin() {
    if (window.location.origin && window.location.origin !== 'null') {
      return window.location.origin;
    }
    return window.location.protocol === 'file:' ? '*' : 'https://softwear-lab.github.io';
  }

  function applyLanguage(lang, broadcast = false) {
    currentLang = lang === 'pl' ? 'pl' : 'en';
    document.documentElement.lang = currentLang;
    try { localStorage.setItem('softwear-lang', currentLang); } catch (e) {}
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const k = el.getAttribute('data-i18n');
      if (k) el.textContent = t(k);
    });
    document.querySelectorAll('[data-i18n-html]').forEach(el => {
      const k = el.getAttribute('data-i18n-html');
      if (k) el.innerHTML = t(k);
    });
    document.querySelectorAll('[data-tip-i18n]').forEach(el => {
      const k = el.getAttribute('data-tip-i18n');
      if (k) el.setAttribute('data-tip', t(k));
    });
    const langBtn = document.getElementById('lang-toggle-btn');
    if (langBtn) langBtn.textContent = currentLang.toUpperCase();
    const searchEl = document.getElementById('font-search');
    if (searchEl) searchEl.placeholder = t('fontSearchPlaceholder');
    const prevBtn = document.getElementById('btn-font-prev');
    if (prevBtn) {
      prevBtn.title = t('prevFont');
      prevBtn.setAttribute('aria-label', t('prevFont'));
    }
    const nextBtn = document.getElementById('btn-font-next');
    if (nextBtn) {
      nextBtn.title = t('nextFont');
      nextBtn.setAttribute('aria-label', t('nextFont'));
    }
    const emptyEl = document.getElementById('font-empty-state');
    if (emptyEl) emptyEl.textContent = t('fontEmpty');
    updatePrimaryDownloadLabel();
    updateReadouts();
    if (broadcast) {
      try {
        if (window.parent && window.parent !== window) {
          window.parent.postMessage({ type: 'lang-change', lang: currentLang }, getSoftwearParentTargetOrigin());
        }
      } catch (e) {}
    }
  }

  window.addEventListener('message', (e) => {
    if (!isTrustedSoftwearOrigin(e.origin)) return;
    if (!e.data) return;
    if (e.data.type === 'theme-change' && (e.data.theme === 'light' || e.data.theme === 'dark')) {
      applyTheme(e.data.theme);
    } else if (e.data.type === 'lang-change' && (e.data.lang === 'en' || e.data.lang === 'pl')) {
      applyLanguage(e.data.lang, false);
    }
  });

  window.addEventListener('storage', (e) => {
    if (e.key === 'theme' && (e.newValue === 'light' || e.newValue === 'dark')) {
      applyTheme(e.newValue);
    } else if (e.key === 'softwear-lang' && (e.newValue === 'en' || e.newValue === 'pl')) {
      applyLanguage(e.newValue, false);
    }
  });

  // --- True Uncompressed 1-bit Windows BMP Encoder (img2track / AYAB / Brother KH-930) ---
  function encode1BitBMP(grid) {
    const h = grid.length;
    const w = h ? grid[0].length : 0;
    const rowStride = Math.ceil(w / 32) * 4;
    const pixelBytes = rowStride * h;
    const fileSize = 62 + pixelBytes;
    const buf = new ArrayBuffer(fileSize);
    const view = new DataView(buf);
    const bytes = new Uint8Array(buf);

    // BITMAPFILEHEADER (14 bytes)
    view.setUint8(0, 0x42); // 'B'
    view.setUint8(1, 0x4D); // 'M'
    view.setUint32(2, fileSize, true);
    view.setUint32(6, 0, true);
    view.setUint32(10, 62, true); // pixel data offset

    // BITMAPINFOHEADER (40 bytes)
    view.setUint32(14, 40, true);
    view.setInt32(18, w, true);
    view.setInt32(22, h, true); // bottom-up positive height
    view.setUint16(26, 1, true); // planes
    view.setUint16(28, 1, true); // 1 bit per pixel
    view.setUint32(30, 0, true); // BI_RGB uncompressed
    view.setUint32(34, pixelBytes, true);
    view.setInt32(38, 2835, true); // 72 DPI
    view.setInt32(42, 2835, true);
    view.setUint32(46, 2, true); // colors used
    view.setUint32(50, 2, true); // important colors

    // Palette: index 0 = Black (0,0,0), index 1 = White (255,255,255)
    bytes[54] = 0; bytes[55] = 0; bytes[56] = 0; bytes[57] = 0;
    bytes[58] = 255; bytes[59] = 255; bytes[60] = 255; bytes[61] = 0;

    // Pixel data bottom-up (row 0 in BMP = bottom row h-1 in image)
    for (let y = 0; y < h; y++) {
      const srcRow = grid[h - 1 - y];
      const rowOffset = 62 + y * rowStride;
      for (let x = 0; x < w; x++) {
        // grid[y][x] === 1 is foreground (black = palette index 0), 0 is background (white = index 1)
        if (srcRow[x] === 0) {
          bytes[rowOffset + (x >> 3)] |= (0x80 >> (x & 7));
        }
      }
    }
    return new Blob([buf], { type: 'image/bmp' });
  }

  // --- Deterministic Typesetting Engine ---
  function getActiveFont() {
    const fonts = window.BITMAP_FONTS || {};
    return fonts[activeFontKey] || Object.values(fonts)[0];
  }

  function resolveChar(ch, glyphs) {
    if (glyphs[ch]) return ch;
    const lo = ch.toLowerCase();
    if (glyphs[lo]) return lo;
    const up = ch.toUpperCase();
    if (glyphs[up]) return up;
    return null;
  }

  function glyphCoords(g) {
    if (g._coords) return g._coords;
    const pts = [];
    for (let y = 0; y < g.h; y++) {
      const row = g.rows[y];
      for (let x = 0; x < g.w; x++) {
        if (row[x] === '1') pts.push([x, y + g.topRel]);
      }
    }
    g._coords = pts;
    return pts;
  }

  function canPlaceSafely(g1, g2, dx, minRowGap, avoidDiag) {
    const p1 = glyphCoords(g1);
    const p2 = glyphCoords(g2);
    for (let i = 0; i < p1.length; i++) {
      const x1 = p1[i][0];
      const y1 = p1[i][1];
      for (let j = 0; j < p2.length; j++) {
        const dy = Math.abs(y1 - p2[j][1]);
        if (dy > 1) continue;
        const adx = Math.abs(x1 - (p2[j][0] + dx));
        if (dy === 0 && adx <= minRowGap) return false;
        if (avoidDiag && dy === 1 && adx <= 1) return false;
      }
    }
    return true;
  }

  function computePairGap(g1, g2, defaultGap, autoKern) {
    if (!autoKern) return defaultGap;
    let best = defaultGap;
    for (let cand = defaultGap - 1; cand >= 0; cand--) {
      if (canPlaceSafely(g1, g2, g1.w + cand, Math.max(1, defaultGap), true)) {
        best = cand;
      } else {
        break;
      }
    }
    return best;
  }

  function composeLine(glyphs, text, gap, autoKern, spaceWidth) {
    const tokens = Array.from(text);
    const resolvedTokens = [];
    const missing = [];
    for (const tok of tokens) {
      if (tok === ' ') {
        resolvedTokens.push(' ');
      } else {
        const res = resolveChar(tok, glyphs);
        if (res) resolvedTokens.push(res);
        else missing.push(tok);
      }
    }

    const nonSpace = resolvedTokens.filter(c => c !== ' ');
    if (nonSpace.length === 0) {
      return { grid: [new Uint8Array(Math.max(1, spaceWidth))], w: Math.max(1, spaceWidth), h: 1, missing };
    }

    let minY = Infinity;
    let maxY = -Infinity;
    for (const c of nonSpace) {
      minY = Math.min(minY, glyphs[c].topRel);
      maxY = Math.max(maxY, glyphs[c].botRel);
    }
    const h = maxY - minY + 1;
    let curX = 0;
    let prevCh = null;
    const placements = [];

    for (const tok of resolvedTokens) {
      if (tok === ' ') {
        curX += spaceWidth;
        prevCh = null;
        continue;
      }
      const g = glyphs[tok];
      if (prevCh !== null) {
        curX += computePairGap(glyphs[prevCh], g, gap, autoKern);
      }
      placements.push({ ch: tok, x: curX, y: g.topRel - minY, g });
      curX += g.w;
      prevCh = tok;
    }

    const w = Math.max(1, curX);
    const grid = Array.from({ length: h }, () => new Uint8Array(w));
    for (const p of placements) {
      for (let r = 0; r < p.g.h; r++) {
        const rowStr = p.g.rows[r];
        const dstRow = grid[p.y + r];
        for (let c = 0; c < p.g.w; c++) {
          if (rowStr[c] === '1') dstRow[p.x + c] = 1;
        }
      }
    }
    return { grid, w, h, missing };
  }

  function composeText() {
    const font = getActiveFont();
    if (!font) return { grid: [], missing: [] };
    const glyphs = font.glyphs;

    const rawText = (document.getElementById('text-input').value || '').replace(/\r\n/g, '\n');
    const gap = Math.max(0, parseInt(document.getElementById('input-gap').value, 10) || 0);
    const spaceWidth = Math.max(1, parseInt(document.getElementById('input-space').value, 10) || 4);
    const lineGap = Math.max(1, parseInt(document.getElementById('input-line-gap').value, 10) || 3);
    const padX = Math.max(0, parseInt(document.getElementById('input-pad-x').value, 10) || 0);
    const padY = Math.max(0, parseInt(document.getElementById('input-pad-y').value, 10) || 0);
    const fixedWidth = Math.max(0, parseInt(document.getElementById('input-canvas-width').value, 10) || 0);
    const autoKern = Boolean(document.getElementById('chk-auto-kern').checked);
    const invert = Boolean(document.getElementById('chk-invert').checked);

    const lines = rawText.length ? rawText.split('\n') : [' '];
    const lineResults = lines.map(ln => composeLine(glyphs, ln, gap, autoKern, spaceWidth));
    const missing = Array.from(new Set(lineResults.flatMap(r => r.missing)));

    const maxLineW = Math.max(...lineResults.map(r => r.w));
    const totalH = lineResults.reduce((acc, r) => acc + r.h, 0) + lineGap * (lineResults.length - 1);

    let outW = maxLineW + 2 * padX;
    let leftMargin = padX;
    if (fixedWidth > 0 && fixedWidth >= maxLineW) {
      outW = fixedWidth;
      leftMargin = Math.floor((outW - maxLineW) / 2);
    }
    const outH = Math.max(1, totalH + 2 * padY);

    const canvas = Array.from({ length: outH }, () => new Uint8Array(outW));
    let curY = padY;
    for (const lr of lineResults) {
      let xOff = leftMargin;
      if (activeAlign === 'right') xOff = leftMargin + (maxLineW - lr.w);
      else if (activeAlign === 'center') xOff = leftMargin + Math.floor((maxLineW - lr.w) / 2);

      for (let r = 0; r < lr.h; r++) {
        const srcRow = lr.grid[r];
        const dstRow = canvas[curY + r];
        for (let c = 0; c < lr.w; c++) {
          if (srcRow[c]) dstRow[xOff + c] = 1;
        }
      }
      curY += lr.h + lineGap;
    }

    if (invert) {
      for (let r = 0; r < outH; r++) {
        for (let c = 0; c < outW; c++) {
          canvas[r][c] = canvas[r][c] ? 0 : 1;
        }
      }
    }

    return { grid: canvas, missing };
  }

  function analyzeFloats(grid, maxFloatLimit) {
    const h = grid.length;
    const w = h ? grid[0].length : 0;
    let maxRun = 0;
    const longRuns = [];
    for (let y = 0; y < h; y++) {
      const row = grid[y];
      let has0 = false, has1 = false;
      for (let x = 0; x < w; x++) {
        if (row[x]) has1 = true; else has0 = true;
      }
      if (!has0 || !has1) continue;

      let runStart = 0;
      let runVal = row[0];
      for (let x = 1; x <= w; x++) {
        const v = x < w ? row[x] : -1;
        if (v !== runVal) {
          const len = x - runStart;
          if (len > maxRun) maxRun = len;
          if (len > maxFloatLimit) {
            longRuns.push({ y, x0: runStart, len });
          }
          runStart = x;
          runVal = v;
        }
      }
    }
    return { maxRun, longRuns, limit: maxFloatLimit };
  }

  function getDisplayGrid(grid, mirror) {
    if (!mirror) return grid;
    return grid.map(row => {
      const copy = new Uint8Array(row.length);
      for (let i = 0; i < row.length; i++) copy[i] = row[row.length - 1 - i];
      return copy;
    });
  }

  function drawBrotherGridToCanvas(canvas, grid, opts = {}) {
    const h = grid.length;
    const w = h ? grid[0].length : 0;
    const cell = opts.cell || 14;
    const marginLeft = 36;
    const marginRight = 14;
    const marginTop = 14;
    const marginBottom = 30;
    const isLight = opts.forceLight ? true : (currentTheme === 'light');
    const fgColor = '#141115';
    const bgColor = '#faf7f9';

    canvas.width = marginLeft + w * cell + marginRight;
    canvas.height = marginTop + h * cell + marginBottom;
    const ctx = canvas.getContext('2d');

    ctx.fillStyle = opts.forceLight ? '#ffffff' : (isLight ? '#f4eef2' : '#1b161b');
    ctx.fillRect(0, 0, canvas.width, canvas.height);

    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        ctx.fillStyle = grid[y][x] ? fgColor : bgColor;
        ctx.fillRect(marginLeft + x * cell, marginTop + y * cell, cell, cell);
      }
    }

    if (opts.showFloats && lastFloatStats) {
      const floatCheck = analyzeFloats(grid, lastFloatStats.limit);
      ctx.fillStyle = 'rgba(245, 158, 11, 0.42)';
      ctx.strokeStyle = '#f59e0b';
      ctx.lineWidth = 1.5;
      for (const run of floatCheck.longRuns) {
        const rx = marginLeft + run.x0 * cell;
        const ry = marginTop + run.y * cell;
        ctx.fillRect(rx, ry, run.len * cell, cell);
        ctx.strokeRect(rx + 0.5, ry + 0.5, run.len * cell - 1, cell - 1);
      }
    }

    const drawMinorGrid = cell >= 5;
    const drawFiveGrid = cell >= 4;
    for (let x = 0; x <= w; x++) {
      const isMajor = (x === 0 || x === w || x % 10 === 0);
      const isFive = !isMajor && x % 5 === 0;
      if (!isMajor && (!drawFiveGrid || (!isFive && !drawMinorGrid))) continue;
      const px = marginLeft + x * cell + 0.5;
      ctx.strokeStyle = isMajor ? 'rgba(232, 74, 146, 0.72)' : (isFive ? 'rgba(120, 110, 120, 0.55)' : 'rgba(140, 130, 140, 0.25)');
      ctx.lineWidth = isMajor ? 1.4 : 1;
      ctx.beginPath();
      ctx.moveTo(px, marginTop);
      ctx.lineTo(px, marginTop + h * cell);
      ctx.stroke();
    }
    for (let y = 0; y <= h; y++) {
      const knitRow = h - y;
      const isMajor = (y === 0 || y === h || knitRow % 10 === 0);
      const isFive = !isMajor && knitRow % 5 === 0;
      if (!isMajor && (!drawFiveGrid || (!isFive && !drawMinorGrid))) continue;
      const py = marginTop + y * cell + 0.5;
      ctx.strokeStyle = isMajor ? 'rgba(232, 74, 146, 0.72)' : (isFive ? 'rgba(120, 110, 120, 0.55)' : 'rgba(140, 130, 140, 0.25)');
      ctx.lineWidth = isMajor ? 1.4 : 1;
      ctx.beginPath();
      ctx.moveTo(marginLeft, py);
      ctx.lineTo(marginLeft + w * cell, py);
      ctx.stroke();
    }

    const labelStep = cell < 6 ? 10 : 5;
    ctx.fillStyle = isLight ? '#574853' : '#b8a8b4';
    ctx.font = '600 10px "JetBrains Mono", monospace';
    ctx.textAlign = 'right';
    ctx.textBaseline = 'middle';
    for (let y = 0; y < h; y++) {
      const knitRow = h - y;
      if (knitRow === 1 || knitRow === h || knitRow % labelStep === 0) {
        ctx.fillText(String(knitRow), marginLeft - 6, marginTop + (y + 0.5) * cell);
      }
    }
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    for (let x = 0; x < w; x++) {
      const colNum = x + 1;
      if (colNum === 1 || colNum === w || colNum % labelStep === 0) {
        ctx.fillText(String(colNum), marginLeft + (x + 0.5) * cell, marginTop + h * cell + 7);
      }
    }
  }

  function renderCanvas() {
    const canvas = document.getElementById('chart-canvas');
    if (!canvas || !lastGrid.length) return;
    const mirror = Boolean(document.getElementById('chk-preview-mirror').checked);
    const showFloats = Boolean(document.getElementById('chk-show-floats').checked);
    const grid = getDisplayGrid(lastGrid, mirror);
    const h = grid.length;
    const w = grid[0].length;

    if (activeView === 'grid') {
      const baseCell = Math.max(8, Math.min(20, Math.floor(760 / Math.max(w, 24))));
      const cell = Math.max(2, Math.round(baseCell * zoomLevel));
      drawBrotherGridToCanvas(canvas, grid, { cell, showFloats });
    } else {
      const ctx = canvas.getContext('2d');
      const isLight = currentTheme === 'light';
      const baseH = Math.max(6, Math.min(16, Math.floor(620 / Math.max(w, 24))));
      const stH = Math.max(2, Math.round(baseH * zoomLevel));
      const stW = Math.max(3, Math.round(stH * 1.333));
      const pad = 18;
      canvas.width = w * stW + pad * 2;
      canvas.height = h * stH + pad * 2;

      ctx.fillStyle = isLight ? '#ede5ea' : '#181418';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      const drawStitchV = stH >= 5;
      for (let y = 0; y < h; y++) {
        for (let x = 0; x < w; x++) {
          const isFg = grid[y][x] === 1;
          const cx = pad + x * stW;
          const cy = pad + y * stH;
          ctx.fillStyle = isFg ? '#241a22' : '#f3ece4';
          ctx.fillRect(cx, cy, stW, stH);

          if (drawStitchV) {
            ctx.strokeStyle = isFg ? 'rgba(255,255,255,0.12)' : 'rgba(60,40,55,0.12)';
            ctx.lineWidth = Math.max(1, stH * 0.14);
            ctx.beginPath();
            ctx.moveTo(cx + stW * 0.2, cy + stH * 0.15);
            ctx.lineTo(cx + stW * 0.5, cy + stH * 0.85);
            ctx.lineTo(cx + stW * 0.8, cy + stH * 0.15);
            ctx.stroke();
          }
        }
      }
    }
  }

  function updateReadouts(missingChars = []) {
    const h = lastGrid.length;
    const w = h ? lastGrid[0].length : 0;
    const dimEl = document.getElementById('export-dim-note');
    if (dimEl) dimEl.textContent = `1-bit B&W · ${w}×${h} sts`;

    const khEl = document.getElementById('kh930-pill');
    if (khEl) {
      const ok = w <= KH930_MAX_NEEDLES;
      khEl.classList.toggle('ok', ok);
      khEl.classList.toggle('warn', !ok);
      khEl.textContent = ok ? t('kh930Ok') : `${t('kh930Over')} (${w})`;
    }

    const warnEl = document.getElementById('missing-char-warn');
    if (warnEl) {
      if (missingChars.length) {
        warnEl.textContent = t('missingWarn') + missingChars.join(' ');
        warnEl.classList.remove('hidden');
      } else {
        warnEl.classList.add('hidden');
      }
    }

    const floatPill = document.getElementById('float-warning-pill');
    const showFloats = Boolean(document.getElementById('chk-show-floats').checked);
    if (floatPill && lastFloatStats) {
      if (!showFloats) {
        floatPill.classList.add('hidden');
      } else {
        floatPill.classList.remove('hidden');
        const hasLong = lastFloatStats.longRuns.length > 0;
        floatPill.classList.toggle('safe', !hasLong);
        if (hasLong) {
          floatPill.textContent = `${t('floatsWarn')}${lastFloatStats.limit}: ${lastFloatStats.longRuns.length} (max ${lastFloatStats.maxRun})`;
        } else {
          floatPill.textContent = `${t('floatsSafe')}${lastFloatStats.maxRun})`;
        }
      }
    }
  }

  function rebuildChart() {
    const res = composeText();
    lastGrid = res.grid;
    const limit = Math.max(2, parseInt(document.getElementById('input-max-float').value, 10) || 5);
    lastFloatStats = analyzeFloats(lastGrid, limit);
    updateReadouts(res.missing);
    renderCanvas();
  }

  function renderGlyphGrid() {
    const font = getActiveFont();
    const gridEl = document.getElementById('glyph-grid');
    const badgeEl = document.getElementById('glyph-count-badge');
    if (!font || !gridEl) return;
    const chars = Object.keys(font.glyphs);
    if (badgeEl) badgeEl.textContent = String(chars.length);
    gridEl.innerHTML = '';
    for (const ch of chars) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'glyph-tile';
      btn.textContent = ch;
      btn.title = `${ch} (${font.glyphs[ch].w}×${font.glyphs[ch].h})`;
      btn.addEventListener('click', () => insertAtCursor(ch));
      gridEl.appendChild(btn);
    }
  }

  function insertAtCursor(ch) {
    const ta = document.getElementById('text-input');
    if (!ta) return;
    const start = ta.selectionStart || 0;
    const end = ta.selectionEnd || 0;
    const val = ta.value;
    ta.value = val.slice(0, start) + ch + val.slice(end);
    ta.selectionStart = ta.selectionEnd = start + ch.length;
    ta.focus();
    rebuildChart();
  }

  function build1BitPngCanvas(mirror) {
    const grid = getDisplayGrid(lastGrid, mirror);
    const h = grid.length;
    const w = h ? grid[0].length : 0;
    if (!w || !h) return null;
    const c = document.createElement('canvas');
    c.width = w;
    c.height = h;
    const ctx = c.getContext('2d');
    const imgData = ctx.createImageData(w, h);
    const d = imgData.data;
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        const v = grid[y][x] === 1 ? 0 : 255;
        const idx = (y * w + x) * 4;
        d[idx] = v;
        d[idx + 1] = v;
        d[idx + 2] = v;
        d[idx + 3] = 255;
      }
    }
    ctx.putImageData(imgData, 0, 0);
    return { canvas: c, dataUrl: c.toDataURL('image/png'), w, h };
  }

  function buildVisualGridPngDataUrl() {
    if (!lastGrid.length) return null;
    const h = lastGrid.length;
    const w = lastGrid[0].length;
    const c = document.createElement('canvas');
    drawBrotherGridToCanvas(c, lastGrid, { cell: 16, forceLight: true, showFloats: false });
    return { dataUrl: c.toDataURL('image/png'), w, h };
  }

  function buildChartSvg() {
    // Human-readable numbered SVG always exports right-side-up (un-mirrored)
    const grid = lastGrid;
    const h = grid.length;
    const w = h ? grid[0].length : 0;
    const cell = 14;
    const ml = 34, mt = 14, mr = 14, mb = 28;
    const svgW = ml + w * cell + mr;
    const svgH = mt + h * cell + mb;
    const parts = [
      `<svg xmlns="http://www.w3.org/2000/svg" width="${svgW}" height="${svgH}" viewBox="0 0 ${svgW} ${svgH}">`,
      `<rect width="100%" height="100%" fill="#ffffff"/>`
    ];
    for (let y = 0; y < h; y++) {
      for (let x = 0; x < w; x++) {
        if (grid[y][x]) {
          parts.push(`<rect x="${ml + x * cell}" y="${mt + y * cell}" width="${cell}" height="${cell}" fill="#141115"/>`);
        }
      }
    }
    for (let x = 0; x <= w; x++) {
      const px = ml + x * cell;
      const major = (x === 0 || x === w || x % 10 === 0);
      parts.push(`<line x1="${px}" y1="${mt}" x2="${px}" y2="${mt + h * cell}" stroke="${major ? '#d9487b' : '#c8c2c6'}" stroke-width="${major ? 1.4 : 0.7}"/>`);
    }
    for (let y = 0; y <= h; y++) {
      const py = mt + y * cell;
      const knitRow = h - y;
      const major = (y === 0 || y === h || knitRow % 10 === 0);
      parts.push(`<line x1="${ml}" y1="${py}" x2="${ml + w * cell}" y2="${py}" stroke="${major ? '#d9487b' : '#c8c2c6'}" stroke-width="${major ? 1.4 : 0.7}"/>`);
    }
    for (let y = 0; y < h; y++) {
      const knitRow = h - y;
      if (knitRow === 1 || knitRow === h || knitRow % 5 === 0) {
        parts.push(`<text x="${ml - 6}" y="${mt + (y + 0.5) * cell + 3}" font-family="monospace" font-size="10" text-anchor="end" fill="#574853">${knitRow}</text>`);
      }
    }
    for (let x = 0; x < w; x++) {
      const colNum = x + 1;
      if (colNum === 1 || colNum === w || colNum % 5 === 0) {
        parts.push(`<text x="${ml + (x + 0.5) * cell}" y="${mt + h * cell + 16}" font-family="monospace" font-size="10" text-anchor="middle" fill="#574853">${colNum}</text>`);
      }
    }
    parts.push('</svg>');
    return parts.join('\n');
  }

  let toastTimer = null;
  function showToast(msg) {
    const el = document.getElementById('toast');
    if (!el) return;
    el.querySelector('.toast-message').textContent = msg;
    el.classList.add('show');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 2600);
  }

  function slugifyText() {
    const raw = (document.getElementById('text-input').value || 'chart').trim().toLowerCase();
    return raw.replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '').slice(0, 28) || 'alphabet';
  }

  // Expose encoder for automated verification
  window.__encode1BitBMP = () => {
    const mirror = Boolean(document.getElementById('chk-export-mirror')?.checked);
    return encode1BitBMP(getDisplayGrid(lastGrid, mirror));
  };

  // --- 2-Tab Help Modal ---
  function setupHelpModal() {
    const modal = document.getElementById('help-modal');
    if (!modal) return;
    const openModal = () => modal.classList.remove('hidden');
    const closeModal = () => modal.classList.add('hidden');
    const toggleModal = () => modal.classList.toggle('hidden');

    ['btn-help', 'btn-help-header'].forEach(id => {
      const btn = document.getElementById(id);
      if (btn) btn.addEventListener('click', openModal);
    });
    const closeBtn = document.getElementById('btn-close-modal');
    if (closeBtn) closeBtn.addEventListener('click', closeModal);
    modal.addEventListener('click', (e) => { if (e.target === modal) closeModal(); });

    modal.querySelectorAll('.help-tab-btn').forEach(tabBtn => {
      tabBtn.addEventListener('click', () => {
        const target = tabBtn.getAttribute('data-help-tab');
        modal.querySelectorAll('.help-tab-btn').forEach(b => {
          const on = b === tabBtn;
          b.classList.toggle('active', on);
          b.setAttribute('aria-selected', on ? 'true' : 'false');
        });
        modal.querySelectorAll('.help-panel').forEach(panel => {
          panel.classList.toggle('hidden', panel.id !== `help-panel-${target}`);
        });
      });
    });

    return { openModal, closeModal, toggleModal, isOpen: () => !modal.classList.contains('hidden') };
  }

  // --- Font Source & License Info Modal ---
  function setupFontInfoModal() {
    const modal = document.getElementById('font-info-modal');
    const btn = document.getElementById('btn-font-info');
    if (!modal || !btn) return null;

    const renderContent = () => {
      const font = getActiveFont();
      if (!font) return;
      const meta = font.meta || {};
      const activeCard = document.querySelector(`#font-selector .font-card[data-font="${activeFontKey}"]`);
      const displayName = activeCard ? activeCard.querySelector('.font-card-name').textContent.trim() : font.name;
      const glyphMeta = activeCard ? activeCard.querySelector('.font-card-meta').textContent.trim() : '';

      const nameEl = document.getElementById('font-info-name');
      const idEl = document.getElementById('font-info-id');
      const descEl = document.getElementById('font-info-desc');
      const glyphsEl = document.getElementById('font-info-glyphs');
      const sourceEl = document.getElementById('font-info-source');
      const licenseEl = document.getElementById('font-info-license');

      if (nameEl) nameEl.textContent = displayName;
      if (idEl) idEl.textContent = font.name;
      if (descEl) descEl.textContent = meta.description || '';
      if (glyphsEl) {
        const count = Object.keys(font.glyphs || {}).length;
        glyphsEl.textContent = glyphMeta ? `${count} glyphs (${glyphMeta})` : `${count} glyphs`;
      }

      if (sourceEl) {
        sourceEl.innerHTML = '';
        if (meta.source_publication || meta.source_url) {
          if (meta.source_publication) {
            const pub = document.createElement('div');
            pub.textContent = meta.source_publication;
            sourceEl.appendChild(pub);
          }
          if (meta.source_url) {
            const link = document.createElement('a');
            link.href = meta.source_url;
            link.target = '_blank';
            link.rel = 'noopener noreferrer';
            link.className = 'font-info-link';
            link.textContent = meta.source_url;
            sourceEl.appendChild(link);
          }
        } else {
          sourceEl.textContent = t('fontInfoDefaultSource');
        }
      }

      if (licenseEl) {
        licenseEl.innerHTML = '';
        const fontId = font.name || activeFontKey;
        if (PRISCILLA_JUNIORS_1914_PRESETS.has(fontId)) {
          licenseEl.appendChild(document.createTextNode(t('fontInfoPriscillaLicensePrefix')));
          const ccLink = document.createElement('a');
          ccLink.href = 'https://creativecommons.org/publicdomain/zero/1.0/';
          ccLink.target = '_blank';
          ccLink.rel = 'noopener noreferrer';
          ccLink.className = 'font-info-link';
          ccLink.textContent = 'CC0 1.0 Universal';
          licenseEl.appendChild(ccLink);
          licenseEl.appendChild(document.createTextNode('.'));
        } else if (meta.license) {
          const hasCc0 = /CC0/i.test(meta.license);
          licenseEl.appendChild(document.createTextNode(hasCc0 ? meta.license + ' ' : meta.license));
          if (hasCc0) {
            const ccLink = document.createElement('a');
            ccLink.href = 'https://creativecommons.org/publicdomain/zero/1.0/';
            ccLink.target = '_blank';
            ccLink.rel = 'noopener noreferrer';
            ccLink.className = 'font-info-link';
            ccLink.textContent = '(CC0 1.0 Universal)';
            licenseEl.appendChild(ccLink);
          }
        } else {
          licenseEl.textContent = t('fontInfoDefaultLicense');
        }
      }
    };

    const openModal = () => {
      renderContent();
      modal.classList.remove('hidden');
    };
    const closeModal = () => modal.classList.add('hidden');

    btn.addEventListener('click', openModal);
    const closeBtn = document.getElementById('btn-close-font-info');
    if (closeBtn) closeBtn.addEventListener('click', closeModal);
    modal.addEventListener('click', (e) => { if (e.target === modal) closeModal(); });

    return { openModal, closeModal, renderContent, isOpen: () => !modal.classList.contains('hidden') };
  }

  document.addEventListener('DOMContentLoaded', () => {
    const helpCtrl = setupHelpModal();
    const fontInfoCtrl = setupFontInfoModal();
    applyTheme(currentTheme);
    let savedLang = 'en';
    try {
      const stored = localStorage.getItem('softwear-lang');
      if (stored === 'en' || stored === 'pl') savedLang = stored;
    } catch (e) {}
    applyLanguage(savedLang, false);

    const themeBtn = document.getElementById('theme-toggle-btn');
    if (themeBtn) themeBtn.addEventListener('click', () => applyTheme(currentTheme === 'light' ? 'dark' : 'light'));
    const langBtn = document.getElementById('lang-toggle-btn');
    if (langBtn) langBtn.addEventListener('click', () => applyLanguage(currentLang === 'pl' ? 'en' : 'pl', true));

    // Text & quick-insert Polish chars
    document.getElementById('text-input').addEventListener('input', rebuildChart);
    document.querySelectorAll('.char-chip').forEach(btn => {
      btn.addEventListener('click', () => insertAtCursor(btn.getAttribute('data-ch')));
    });

    // Font catalog classification, compact badges, filtering & navigation
    function classifyFont(fontKey, btn) {
      const font = window.BITMAP_FONTS && window.BITMAP_FONTS[fontKey];
      const nameEl = btn.querySelector('.font-card-name');
      const metaEl = btn.querySelector('.font-card-meta');
      const label = nameEl ? nameEl.textContent.trim() : fontKey;
      const meta = metaEl ? metaEl.textContent.trim() : '';

      let height = 0;
      if (font) {
        height = Number(font.cap_height || font.x_height || 0);
        if (!height && font.glyphs) {
          for (const g of Object.values(font.glyphs)) {
            if (g && g.length > height) height = g.length;
          }
        }
      }
      if (!height) {
        const m = fontKey.match(/(\d+)$/);
        if (m) height = Number(m[1]);
      }

      const glyphKeys = font && font.glyphs ? Object.keys(font.glyphs) : [];
      const hasLower = glyphKeys.some(ch => ch >= 'a' && ch <= 'z');
      const hasDigits = glyphKeys.some(ch => ch >= '0' && ch <= '9');

      const hay = `${fontKey} ${label} ${meta} ${(font && font.description) || ''}`.toLowerCase();
      const cats = new Set(['all']);

      if (height <= 9) cats.add('compact');
      else if (height <= 16) cats.add('medium');
      else cats.add('display');

      if (/(script|cursive|italic|chancery|floriated)/.test(hay)) cats.add('script');
      if (/(gothic|blackletter|fraktur|uncial|lombardic|heraldic)/.test(hay)) cats.add('gothic');
      if (/(roman|serif|didone|slab|egyptian|tuscan|antique|holbein)/.test(hay)) cats.add('serif');
      if (/(block|filet|sans|simple|craft|cutwork|openwork|numerals|eleven-mesh|condensed|mini)/.test(hay)) cats.add('block');

      if (hasLower) cats.add('lower');
      if (hasDigits) cats.add('digits');

      return {
        key: fontKey,
        label,
        height,
        cats,
        searchText: `${label} ${meta} ${fontKey}`.toLowerCase()
      };
    }

    const fontSelectorEl = document.getElementById('font-selector');
    const allFontCards = Array.from(fontSelectorEl.querySelectorAll('.font-card'));

    // Enhance each card with a compact top row + row-height badge
    allFontCards.forEach(btn => {
      const key = btn.getAttribute('data-font');
      const info = classifyFont(key, btn);
      fontMetaIndex.set(key, info);

      const nameEl = btn.querySelector('.font-card-name');
      if (nameEl && !btn.querySelector('.font-card-top')) {
        const topRow = document.createElement('div');
        topRow.className = 'font-card-top';
        btn.insertBefore(topRow, nameEl);
        topRow.appendChild(nameEl);
        if (info.height > 0) {
          const badge = document.createElement('span');
          badge.className = 'font-height-badge';
          badge.textContent = `${info.height}r`;
          topRow.appendChild(badge);
        }
      }
    });

    // Empty-state node inside #font-selector
    const fontEmptyEl = document.createElement('div');
    fontEmptyEl.id = 'font-empty-state';
    fontEmptyEl.className = 'font-empty-state hidden';
    fontEmptyEl.textContent = t('fontEmpty');
    fontSelectorEl.appendChild(fontEmptyEl);

    function getVisibleFontCards() {
      return allFontCards.filter(btn => !btn.classList.contains('is-filtered-out'));
    }

    function updatePreviewFontPill() {
      const visible = getVisibleFontCards();
      const idx = visible.findIndex(b => b.getAttribute('data-font') === activeFontKey);
      const info = fontMetaIndex.get(activeFontKey);
      const nameEl = document.getElementById('preview-font-pill-name');
      const idxEl = document.getElementById('preview-font-pill-idx');
      if (nameEl) nameEl.textContent = info ? info.label : activeFontKey;
      if (idxEl) {
        if (idx >= 0) {
          idxEl.textContent = `${idx + 1} / ${visible.length}`;
        } else {
          const allIdx = allFontCards.findIndex(b => b.getAttribute('data-font') === activeFontKey);
          idxEl.textContent = allIdx >= 0 ? `${allIdx + 1} / ${allFontCards.length}` : '';
        }
      }
      const prevBtn = document.getElementById('btn-font-prev');
      const nextBtn = document.getElementById('btn-font-next');
      const navList = visible.length > 0 ? visible : allFontCards;
      const disabled = navList.length <= 1;
      if (prevBtn) prevBtn.disabled = disabled;
      if (nextBtn) nextBtn.disabled = disabled;
    }

    function applyFontFilter() {
      const q = fontSearchQuery.trim().toLowerCase();
      let shown = 0;
      allFontCards.forEach(btn => {
        const key = btn.getAttribute('data-font');
        const info = fontMetaIndex.get(key);
        const matchCat = activeCategory === 'all' || (info && info.cats.has(activeCategory));
        const matchSearch = !q || (info && info.searchText.includes(q));
        const visible = matchCat && matchSearch;
        btn.classList.toggle('is-filtered-out', !visible);
        if (visible) shown++;
      });
      fontEmptyEl.classList.toggle('hidden', shown > 0);
      const countBadge = document.getElementById('font-count-badge');
      if (countBadge) {
        countBadge.textContent = shown === allFontCards.length
          ? `${allFontCards.length}`
          : `${shown}/${allFontCards.length}`;
      }
      updatePreviewFontPill();
    }

    function selectFont(fontKey, opts = {}) {
      const targetBtn = allFontCards.find(b => b.getAttribute('data-font') === fontKey);
      if (!targetBtn) return;
      activeFontKey = fontKey;
      allFontCards.forEach(b => {
        const on = b === targetBtn;
        b.classList.toggle('active', on);
        b.setAttribute('aria-pressed', on ? 'true' : 'false');
      });
      if (opts.scrollIntoView && !targetBtn.classList.contains('is-filtered-out')) {
        targetBtn.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
      }
      updatePreviewFontPill();
      renderGlyphGrid();
      rebuildChart();
    }

    function stepFont(delta) {
      const visible = getVisibleFontCards();
      const list = visible.length > 0 ? visible : allFontCards;
      if (list.length <= 1) return;
      const currentIdx = list.findIndex(b => b.getAttribute('data-font') === activeFontKey);
      let nextIdx;
      if (currentIdx === -1) {
        nextIdx = delta > 0 ? 0 : list.length - 1;
      } else {
        nextIdx = (currentIdx + delta + list.length) % list.length;
      }
      const nextKey = list[nextIdx].getAttribute('data-font');
      selectFont(nextKey, { scrollIntoView: true });
    }

    allFontCards.forEach(btn => {
      btn.addEventListener('click', () => {
        selectFont(btn.getAttribute('data-font'), { scrollIntoView: false });
      });
    });

    // Category filter pills
    document.querySelectorAll('#font-cat-pills .cat-pill').forEach(pill => {
      pill.addEventListener('click', () => {
        activeCategory = pill.getAttribute('data-cat') || 'all';
        document.querySelectorAll('#font-cat-pills .cat-pill').forEach(p => {
          const on = p === pill;
          p.classList.toggle('active', on);
          p.setAttribute('aria-selected', on ? 'true' : 'false');
        });
        applyFontFilter();
      });
    });

    // Quick search filter
    const fontSearchEl = document.getElementById('font-search');
    if (fontSearchEl) {
      fontSearchEl.addEventListener('input', () => {
        fontSearchQuery = fontSearchEl.value || '';
        applyFontFilter();
      });
    }

    // Preview prev/next font arrow buttons
    const prevFontBtn = document.getElementById('btn-font-prev');
    const nextFontBtn = document.getElementById('btn-font-next');
    if (prevFontBtn) prevFontBtn.addEventListener('click', () => stepFont(-1));
    if (nextFontBtn) nextFontBtn.addEventListener('click', () => stepFont(1));

    // Preview swipe left/right gesture to switch fonts
    const canvasViewportEl = document.getElementById('canvas-viewport');
    if (canvasViewportEl) {
      let touchStartX = 0;
      let touchStartY = 0;
      let touchStartTime = 0;
      let touchStartScrollLeft = 0;
      let touchTracking = false;

      canvasViewportEl.addEventListener('touchstart', (e) => {
        if (e.touches.length !== 1) {
          touchTracking = false;
          return;
        }
        const touch = e.touches[0];
        touchStartX = touch.clientX;
        touchStartY = touch.clientY;
        touchStartTime = Date.now();
        touchStartScrollLeft = canvasViewportEl.scrollLeft;
        touchTracking = true;
      }, { passive: true });

      canvasViewportEl.addEventListener('touchend', (e) => {
        if (!touchTracking || e.changedTouches.length !== 1) return;
        touchTracking = false;
        const touch = e.changedTouches[0];
        const dx = touch.clientX - touchStartX;
        const dy = touch.clientY - touchStartY;
        const dt = Date.now() - touchStartTime;
        const scrolledHoriz = Math.abs(canvasViewportEl.scrollLeft - touchStartScrollLeft) > 8;
        if (!scrolledHoriz && dt < 650 && Math.abs(dx) >= 48 && Math.abs(dx) > Math.abs(dy) * 1.4) {
          stepFont(dx < 0 ? 1 : -1);
        }
      }, { passive: true });
    }

    applyFontFilter();

    // Alignment switch
    document.querySelectorAll('#align-switch .seg-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        activeAlign = btn.getAttribute('data-align');
        document.querySelectorAll('#align-switch .seg-btn').forEach(b => b.classList.toggle('active', b === btn));
        rebuildChart();
      });
    });

    // PNG style switch (1:1 Bitmap vs Visual Grid)
    document.querySelectorAll('#png-style-switch .seg-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        activePngStyle = btn.getAttribute('data-png-style') || 'bitmap';
        document.querySelectorAll('#png-style-switch .seg-btn').forEach(b => b.classList.toggle('active', b === btn));
        updatePrimaryDownloadLabel();
      });
    });

    // Fine-tune controls
    ['input-gap', 'input-space', 'input-line-gap', 'input-max-float', 'input-pad-x', 'input-pad-y', 'input-canvas-width'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.addEventListener('input', rebuildChart);
    });
    ['chk-auto-kern', 'chk-invert'].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.addEventListener('change', rebuildChart);
    });

    // View mode & toolbar toggles
    document.querySelectorAll('.view-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        activeView = btn.getAttribute('data-view');
        document.querySelectorAll('.view-btn').forEach(b => {
          const on = b === btn;
          b.classList.toggle('active', on);
          b.setAttribute('aria-selected', on ? 'true' : 'false');
        });
        renderCanvas();
      });
    });
    document.getElementById('chk-show-floats').addEventListener('change', () => {
      updateReadouts();
      renderCanvas();
    });
    document.getElementById('chk-preview-mirror').addEventListener('change', renderCanvas);

    // Expanded Zoom controls (15%–600% stepped + Ctrl/Cmd wheel)
    const minZoom = ZOOM_STEPS[0];
    const maxZoom = ZOOM_STEPS[ZOOM_STEPS.length - 1];
    const updateZoom = (next) => {
      zoomLevel = Math.max(minZoom, Math.min(maxZoom, Math.round(next * 100) / 100));
      document.getElementById('zoom-val').textContent = `${Math.round(zoomLevel * 100)}%`;
      const outBtn = document.getElementById('btn-zoom-out');
      const inBtn = document.getElementById('btn-zoom-in');
      if (outBtn) outBtn.disabled = zoomLevel <= minZoom;
      if (inBtn) inBtn.disabled = zoomLevel >= maxZoom;
      renderCanvas();
    };
    const stepZoom = (dir) => {
      if (dir > 0) {
        const next = ZOOM_STEPS.find(z => z > zoomLevel + 0.001);
        updateZoom(next !== undefined ? next : maxZoom);
      } else {
        let prev = minZoom;
        for (const z of ZOOM_STEPS) {
          if (z < zoomLevel - 0.001) prev = z;
        }
        updateZoom(prev);
      }
    };
    document.getElementById('btn-zoom-out').addEventListener('click', () => stepZoom(-1));
    document.getElementById('btn-zoom-in').addEventListener('click', () => stepZoom(1));
    document.getElementById('zoom-val').addEventListener('click', () => updateZoom(1.0));
    if (canvasViewportEl) {
      canvasViewportEl.addEventListener('wheel', (e) => {
        if (!e.ctrlKey && !e.metaKey) return;
        e.preventDefault();
        stepZoom(e.deltaY < 0 ? 1 : -1);
      }, { passive: false });
    }

    // Global keyboard shortcuts (?, Esc, +, -, 0, ArrowLeft, ArrowRight)
    window.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (fontInfoCtrl && fontInfoCtrl.isOpen()) {
          fontInfoCtrl.closeModal();
          return;
        }
        if (helpCtrl && helpCtrl.isOpen()) {
          helpCtrl.closeModal();
          return;
        }
      }
      const tag = document.activeElement ? document.activeElement.tagName : '';
      if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT') return;
      if (e.key === '?') {
        e.preventDefault();
        if (helpCtrl) helpCtrl.toggleModal();
      } else if (e.key === '+' || e.key === '=') {
        stepZoom(1);
      } else if (e.key === '-') {
        stepZoom(-1);
      } else if (e.key === '0') {
        updateZoom(1.0);
      } else if (e.key === 'ArrowLeft') {
        e.preventDefault();
        stepFont(-1);
      } else if (e.key === 'ArrowRight') {
        e.preventDefault();
        stepFont(1);
      }
    });

    // Primary PNG Download (respects Mirror KH-930 & 1:1 vs Visual Grid)
    document.getElementById('btn-download-png').addEventListener('click', () => {
      const mirror = Boolean(document.getElementById('chk-export-mirror')?.checked);
      if (activePngStyle === 'grid') {
        const exp = buildVisualGridPngDataUrl();
        if (!exp) return;
        const fn = `${slugifyText()}_${exp.w}x${exp.h}_grid.png`;
        const a = document.createElement('a');
        a.download = fn;
        a.href = exp.dataUrl;
        a.click();
        showToast(t('toastDownloaded') + fn);
      } else {
        const exp = build1BitPngCanvas(mirror);
        if (!exp) return;
        const suffix = mirror ? '_kh930_mirror' : '_1bit';
        const fn = `${slugifyText()}_${exp.w}x${exp.h}${suffix}.png`;
        const a = document.createElement('a');
        a.download = fn;
        a.href = exp.dataUrl;
        a.click();
        showToast(t('toastDownloaded') + fn);
      }
    });

    // True 1-bit BMP Download (respects Mirror KH-930)
    document.getElementById('btn-download-bmp').addEventListener('click', () => {
      if (!lastGrid.length) return;
      const mirror = Boolean(document.getElementById('chk-export-mirror')?.checked);
      const grid = getDisplayGrid(lastGrid, mirror);
      const blob = encode1BitBMP(grid);
      const h = grid.length;
      const w = grid[0].length;
      const suffix = mirror ? '_kh930_mirror' : '_1bit';
      const fn = `${slugifyText()}_${w}x${h}${suffix}.bmp`;
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.download = fn;
      a.href = url;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      showToast(t('toastDownloaded') + fn);
    });

    // Numbered SVG Download (always human-readable right-side-up)
    document.getElementById('btn-download-svg').addEventListener('click', () => {
      const svg = buildChartSvg();
      const h = lastGrid.length;
      const w = h ? lastGrid[0].length : 0;
      const fn = `${slugifyText()}_${w}x${h}_chart.svg`;
      const blob = new Blob([svg], { type: 'image/svg+xml' });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.download = fn;
      a.href = url;
      a.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
      showToast(t('toastDownloaded') + fn);
    });

    // Copy 1:1 PNG to Clipboard
    document.getElementById('btn-copy-png').addEventListener('click', () => {
      const mirror = Boolean(document.getElementById('chk-export-mirror')?.checked);
      const exp = build1BitPngCanvas(mirror);
      if (!exp) return;
      if (navigator.clipboard && window.ClipboardItem) {
        exp.canvas.toBlob((blob) => {
          if (!blob) return;
          navigator.clipboard.write([new ClipboardItem({ 'image/png': blob })])
            .then(() => showToast(t('toastCopiedPng')))
            .catch(() => showToast(t('toastCopyFailed')));
        }, 'image/png');
      } else {
        showToast(t('toastCopyFailed'));
      }
    });

    // Hub Handoff -> Knitting Chart Generator
    document.getElementById('btn-send-to-chartgen').addEventListener('click', () => {
      const exp = build1BitPngCanvas(false);
      if (!exp) return;
      try {
        window.parent.postMessage({
          type: 'open-in-chart-generator',
          dataUrl: exp.dataUrl,
          filename: `${slugifyText()}_${exp.w}x${exp.h}.png`,
          cols: exp.w,
          rows: exp.h,
          preferOriginal: true
        }, getSoftwearParentTargetOrigin());
        showToast(t('toastSent'));
      } catch (err) {
        console.error(err);
      }
    });

    renderGlyphGrid();
    rebuildChart();
  });
})();
