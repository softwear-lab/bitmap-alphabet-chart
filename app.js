/* ==========================================================================
   Bitmap Alphabet Chart - Deterministic 1-Bit Typesetter for Machine Knitting
   Bit-exact port of softwear-lab/machine-knitting-workspace/tools/bitmap_alphabet_chart.py
   ========================================================================== */

(function () {
  'use strict';

  const KH930_MAX_NEEDLES = 200;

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
      autoKern: 'Smart Auto-Kerning (no touching diagonals)',
      invertPolarity: 'Invert Polarity (White text on Black)',
      glyphMap: 'Available Glyphs',
      downloadPng: 'Download 1-bit PNG',
      downloadMirror: 'KH-930 Mirror PNG',
      downloadSvg: 'Chart SVG',
      openInChartGen: 'Open in Chart Generator',
      viewBrotherGrid: 'Brother Grid',
      viewKnitGauge: 'Knit Gauge (4:3)',
      showFloats: 'Floats',
      mirrorPreview: 'KH-930 Mirror',
      kh930Ok: 'KH-930 OK',
      kh930Over: 'Over 200 sts',
      missingWarn: 'Skipped: ',
      toastDownloaded: 'Downloaded ',
      toastSent: 'Sent bit-exact chart to Chart Generator',
      floatsSafe: 'Floats OK (max ',
      floatsWarn: 'Floats >'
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
      autoKern: 'Auto-Kerning (bez stykających przekątnych)',
      invertPolarity: 'Odwróć Polaryzację (Biały tekst na czarnym)',
      glyphMap: 'Dostępne Znaki',
      downloadPng: 'Pobierz PNG 1-bit',
      downloadMirror: 'Lustro KH-930 PNG',
      downloadSvg: 'Schemat SVG',
      openInChartGen: 'Otwórz w Generatorze Schematów',
      viewBrotherGrid: 'Siatka Brother',
      viewKnitGauge: 'Podgląd Dzianiny (4:3)',
      showFloats: 'Przeciągi',
      mirrorPreview: 'Lustro KH-930',
      kh930Ok: 'KH-930 OK',
      kh930Over: 'Ponad 200 ocz.',
      missingWarn: 'Pominięto: ',
      toastDownloaded: 'Pobrano ',
      toastSent: 'Wysłano schemat do Generatora Schematów',
      floatsSafe: 'Przeciągi OK (maks. ',
      floatsWarn: 'Przeciągi >'
    }
  };

  let currentTheme = document.documentElement.getAttribute('data-theme') || 'dark';
  let currentLang = 'en';
  let activeFontKey = 'script-italic-11';
  let activeAlign = 'center';
  let activeView = 'grid';
  let zoomLevel = 1.0;
  let lastGrid = [];
  let lastFloatStats = null;

  const SVG_SUN = '<svg class="sl-icon sl-icon-md" viewBox="0 0 24 24"><circle cx="12" cy="12" r="5"/><line x1="12" y1="1" x2="12" y2="3"/><line x1="12" y1="21" x2="12" y2="23"/><line x1="4.22" y1="4.22" x2="5.64" y2="5.64"/><line x1="18.36" y1="18.36" x2="19.78" y2="19.78"/><line x1="1" y1="12" x2="3" y2="12"/><line x1="21" y1="12" x2="23" y2="12"/><line x1="4.22" y1="19.78" x2="5.64" y2="18.36"/><line x1="18.36" y1="5.64" x2="19.78" y2="4.22"/></svg>';
  const SVG_MOON = '<svg class="sl-icon sl-icon-md" viewBox="0 0 24 24"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';

  function t(key) {
    return (I18N[currentLang] && I18N[currentLang][key]) || I18N.en[key] || key;
  }

  function applyTheme(theme) {
    currentTheme = theme === 'light' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-theme', currentTheme);
    try { localStorage.setItem('theme', currentTheme); } catch (e) {}
    const btn = document.getElementById('theme-toggle-btn');
    if (btn) btn.innerHTML = currentTheme === 'light' ? SVG_MOON : SVG_SUN;
    renderCanvas();
  }

  function applyLanguage(lang, broadcast = false) {
    currentLang = lang === 'pl' ? 'pl' : 'en';
    document.documentElement.lang = currentLang;
    try { localStorage.setItem('softwear-lang', currentLang); } catch (e) {}
    document.querySelectorAll('[data-i18n]').forEach(el => {
      const k = el.getAttribute('data-i18n');
      if (k) el.textContent = t(k);
    });
    const langBtn = document.getElementById('lang-toggle-btn');
    if (langBtn) langBtn.textContent = currentLang.toUpperCase();
    updateReadouts();
    if (broadcast) {
      try {
        if (window.parent && window.parent !== window) {
          window.parent.postMessage({ type: 'lang-change', lang: currentLang }, '*');
        }
      } catch (e) {}
    }
  }

  window.addEventListener('message', (e) => {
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
      // Check if row has both colors (solid 1-color row has no Fair Isle float carry)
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

  function renderCanvas() {
    const canvas = document.getElementById('chart-canvas');
    if (!canvas || !lastGrid.length) return;
    const mirror = Boolean(document.getElementById('chk-preview-mirror').checked);
    const showFloats = Boolean(document.getElementById('chk-show-floats').checked);
    const grid = getDisplayGrid(lastGrid, mirror);
    const h = grid.length;
    const w = grid[0].length;

    const ctx = canvas.getContext('2d');
    const isLight = currentTheme === 'light';
    const fgColor = '#141115';
    const bgColor = '#faf7f9';

    if (activeView === 'grid') {
      const baseCell = Math.max(8, Math.min(20, Math.floor(760 / Math.max(w, 24))));
      const cell = Math.max(4, Math.round(baseCell * zoomLevel));
      const marginLeft = 36;
      const marginRight = 14;
      const marginTop = 14;
      const marginBottom = 30;

      canvas.width = marginLeft + w * cell + marginRight;
      canvas.height = marginTop + h * cell + marginBottom;

      ctx.fillStyle = isLight ? '#f4eef2' : '#1b161b';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      // Cells
      for (let y = 0; y < h; y++) {
        for (let x = 0; x < w; x++) {
          ctx.fillStyle = grid[y][x] ? fgColor : bgColor;
          ctx.fillRect(marginLeft + x * cell, marginTop + y * cell, cell, cell);
        }
      }

      // Float warning overlay
      if (showFloats && lastFloatStats) {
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

      // Gridlines (Brother style: bottom-up rows, 5/10 major accents)
      for (let x = 0; x <= w; x++) {
        const px = marginLeft + x * cell + 0.5;
        const isMajor = (x === 0 || x === w || x % 10 === 0);
        const isFive = !isMajor && x % 5 === 0;
        ctx.strokeStyle = isMajor ? 'rgba(232, 74, 146, 0.72)' : (isFive ? 'rgba(120, 110, 120, 0.55)' : 'rgba(140, 130, 140, 0.25)');
        ctx.lineWidth = isMajor ? 1.4 : 1;
        ctx.beginPath();
        ctx.moveTo(px, marginTop);
        ctx.lineTo(px, marginTop + h * cell);
        ctx.stroke();
      }
      for (let y = 0; y <= h; y++) {
        const py = marginTop + y * cell + 0.5;
        const knitRow = h - y;
        const isMajor = (y === 0 || y === h || knitRow % 10 === 0);
        const isFive = !isMajor && knitRow % 5 === 0;
        ctx.strokeStyle = isMajor ? 'rgba(232, 74, 146, 0.72)' : (isFive ? 'rgba(120, 110, 120, 0.55)' : 'rgba(140, 130, 140, 0.25)');
        ctx.lineWidth = isMajor ? 1.4 : 1;
        ctx.beginPath();
        ctx.moveTo(marginLeft, py);
        ctx.lineTo(marginLeft + w * cell, py);
        ctx.stroke();
      }

      // Row numbers (bottom-up knit order) & column numbers
      ctx.fillStyle = isLight ? '#574853' : '#b8a8b4';
      ctx.font = '600 10px "JetBrains Mono", monospace';
      ctx.textAlign = 'right';
      ctx.textBaseline = 'middle';
      for (let y = 0; y < h; y++) {
        const knitRow = h - y;
        if (knitRow === 1 || knitRow === h || knitRow % 5 === 0) {
          ctx.fillText(String(knitRow), marginLeft - 6, marginTop + (y + 0.5) * cell);
        }
      }
      ctx.textAlign = 'center';
      ctx.textBaseline = 'top';
      for (let x = 0; x < w; x++) {
        const colNum = x + 1;
        if (colNum === 1 || colNum === w || colNum % 5 === 0) {
          ctx.fillText(String(colNum), marginLeft + (x + 0.5) * cell, marginTop + h * cell + 7);
        }
      }
    } else {
      // Knitted Gauge Preview (4:3 stockinette aspect: stitch width = 1.333 * stitch height)
      const baseH = Math.max(6, Math.min(16, Math.floor(620 / Math.max(w, 24))));
      const stH = Math.max(4, Math.round(baseH * zoomLevel));
      const stW = Math.max(5, Math.round(stH * 1.333));
      const pad = 18;
      canvas.width = w * stW + pad * 2;
      canvas.height = h * stH + pad * 2;

      ctx.fillStyle = isLight ? '#ede5ea' : '#181418';
      ctx.fillRect(0, 0, canvas.width, canvas.height);

      for (let y = 0; y < h; y++) {
        for (let x = 0; x < w; x++) {
          const isFg = grid[y][x] === 1;
          const cx = pad + x * stW;
          const cy = pad + y * stH;
          ctx.fillStyle = isFg ? '#241a22' : '#f3ece4';
          ctx.fillRect(cx, cy, stW, stH);

          // Subtle knitted V-stitch texture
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

  function build1BitPngDataUrl(mirror) {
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
    return { dataUrl: c.toDataURL('image/png'), w, h };
  }

  function buildChartSvg() {
    const mirror = Boolean(document.getElementById('chk-preview-mirror').checked);
    const grid = getDisplayGrid(lastGrid, mirror);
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
    toastTimer = setTimeout(() => el.classList.remove('show'), 2500);
  }

  function slugifyText() {
    const raw = (document.getElementById('text-input').value || 'chart').trim().toLowerCase();
    return raw.replace(/[^a-z0-9]+/g, '_').replace(/^_|_$/g, '').slice(0, 28) || 'alphabet';
  }

  document.addEventListener('DOMContentLoaded', () => {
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

    // Font selector
    document.querySelectorAll('#font-selector .font-card').forEach(btn => {
      btn.addEventListener('click', () => {
        activeFontKey = btn.getAttribute('data-font');
        document.querySelectorAll('#font-selector .font-card').forEach(b => {
          const on = b === btn;
          b.classList.toggle('active', on);
          b.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        renderGlyphGrid();
        rebuildChart();
      });
    });

    // Alignment switch
    document.querySelectorAll('#align-switch .seg-btn').forEach(btn => {
      btn.addEventListener('click', () => {
        activeAlign = btn.getAttribute('data-align');
        document.querySelectorAll('#align-switch .seg-btn').forEach(b => b.classList.toggle('active', b === btn));
        rebuildChart();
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

    // Zoom controls
    const updateZoom = (next) => {
      zoomLevel = Math.max(0.5, Math.min(2.5, Math.round(next * 100) / 100));
      document.getElementById('zoom-val').textContent = `${Math.round(zoomLevel * 100)}%`;
      renderCanvas();
    };
    document.getElementById('btn-zoom-out').addEventListener('click', () => updateZoom(zoomLevel - 0.25));
    document.getElementById('btn-zoom-in').addEventListener('click', () => updateZoom(zoomLevel + 0.25));
    document.getElementById('zoom-val').addEventListener('click', () => updateZoom(1.0));

    // Exports
    document.getElementById('btn-download-png').addEventListener('click', () => {
      const exp = build1BitPngDataUrl(false);
      if (!exp) return;
      const fn = `${slugifyText()}_${exp.w}x${exp.h}_1bit.png`;
      const a = document.createElement('a');
      a.download = fn;
      a.href = exp.dataUrl;
      a.click();
      showToast(t('toastDownloaded') + fn);
    });

    document.getElementById('btn-download-mirror').addEventListener('click', () => {
      const exp = build1BitPngDataUrl(true);
      if (!exp) return;
      const fn = `${slugifyText()}_${exp.w}x${exp.h}_kh930_mirror.png`;
      const a = document.createElement('a');
      a.download = fn;
      a.href = exp.dataUrl;
      a.click();
      showToast(t('toastDownloaded') + fn);
    });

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

    document.getElementById('btn-send-to-chartgen').addEventListener('click', () => {
      const exp = build1BitPngDataUrl(false);
      if (!exp) return;
      try {
        window.parent.postMessage({
          type: 'open-in-chart-generator',
          dataUrl: exp.dataUrl,
          filename: `${slugifyText()}_${exp.w}x${exp.h}.png`,
          cols: exp.w,
          rows: exp.h,
          preferOriginal: true
        }, '*');
        showToast(t('toastSent'));
      } catch (err) {
        console.error(err);
      }
    });

    renderGlyphGrid();
    rebuildChart();
  });
})();
