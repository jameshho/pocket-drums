// Score capture and downbeat timing for drum-score videos on a YouTube watch page.
// See docs/adding-a-song.md. Load it on the watch page with the one line that
// `node tools/sc-load.mjs` prints; if that says to paste, paste the whole file into the
// browser pane's JavaScript tool once (it saves itself in youtube.com's storage, so the short
// line works after that, until this file changes). It defines window.sc. The pane can't save
// files or reach the local server from YouTube (CSP and the pane block it), so captures are
// kept in the page's IndexedDB ('sc-capture', per video) as they happen: page images, page
// geometry, the downbeats and, while a job runs, a checkpoint every 20 samples. If the tab or
// pane closes, open the video again, load the tool and sc.restore(). sc.show() and sc.bars()
// draw pages for a screenshot, and results come back as JSON to paste into .captures/<slug>/.
//
//   await sc.setup()          wait out ads (a JS click can't skip one: find("Skip") and click
//                             it, then call again), 1080p, pause, hide captions and controls
//                             -> {..., saved} when this video has a capture saved
//   await sc.findScore()      score box, staves and barlines; or findScore({t}) / ({box})
//   sc.timeDownbeats({start, end, bar, step, cursor, fix})      background job, then sc.wait()
//                             -> {downbeats: '[[videoBar, s], ...]', odd, dropped, flips, added, ended,
//                                 pages, countIn, cursorCandidates}
//                             bar: video bar the cursor is in at `start` (default 1)
//                             cursor: {hue, tol} if the auto-detected colour is wrong; the
//                             result's cursorCandidates lists the next best colours to try
//                             flips / dropped: steps merged into the bar before them because
//                             with it they make one bar (a page turn or scroll; a stem taken
//                             for a barline). added: steps added where a step of two or
//                             more bars hid a barline the scan missed. fix: false does neither.
//                             ended: steps cut at the end, after the score went or far shorter
//                             than a bar (an outro or end card). A page also turns when the
//                             cursor jumps back on a page that looks the same (a repeated line)
//   sc.captureAll({start, end, step})   pages only, no cursor needed; then sc.wait()
//   sc.timeDownbeats({resume: true}), sc.captureAll({resume: true})
//                             carry on a job cut short (tab closed) from its last checkpoint
//   await sc.restore()        reload this video's saved capture -> {pages, bars, cutShort, result}
//   await sc.saved(), sc.forget()   what is saved for this video; delete it
//   await sc.wait(sec = 25)   result of the running job, or its progress (keep sec <= 40)
//   sc.stop()                 stop the running job
//   sc.show(i, {n, x0, x1})   draw pages i.. over the page (as many as fit, bar numbers in
//                             red); take one screenshot per call. x0/x1 crop (zoom) 0..1
//   sc.bars(from, to, {perRow, scale})   video bars enlarged, perRow (default 2) to a row,
//                             as many as fit, with the marks above and below the staff; one
//                             screenshot reads the notes. -> {shown, next}; next is null only
//                             after the song's last bar
//   sc.zoom(i, {x0, x1, y0, y1})  part of page i (fractions 0..1) enlarged to the pane width
//   sc.hide(), sc.index()     remove the overlay; pages, times and staff/barline geometry
//   await sc.frame(t), sc.crop(canvas, box)   a 1920x1080 frame canvas, or part of one
//   await sc.load(id)         open another video in the same page, keeping sc
//   sc._                      internals (classify, staves, cursorIn ...) to replace for odd layouts
(function scInit() {
  const W = 1920, H = 1080, CELL = 8, PAGE_DIFF = 0.4, SAME_DIFF = 0.02;
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const r3 = x => Math.round(x * 1000) / 1000;
  const fnv = s => { let h = 0x811c9dc5; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 0x01000193); return (h >>> 0).toString(16); };
  const player = () => document.getElementById('movie_player');
  const vid = () => document.querySelector('#movie_player video') || document.querySelector('video');
  const mk = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
  const cv = mk(W, H), cx = cv.getContext('2d', { willReadFrequently: true });
  const I = {};   // internals; sc._ exposes them so a session can replace one for an odd layout
  const sc = window.sc = { box: null, staves: null, cursor: null, pages: [], events: [], downbeats: [], job: null };

  // ---- player ---------------------------------------------------------------------------
  const adShowing = () => /ad-(showing|interrupting)/.test(player()?.className || '');
  sc.setup = async ({ quality } = {}) => {
    const p = player();
    let ad = false;
    for (let i = 0; i < 70; i++) {           // up to 35 s of ads (the tool call times out at 45 s)
      const v = vid();
      if (v) v.muted = true;
      if (adShowing()) {
        ad = true;
        document.querySelectorAll('.ytp-skip-ad-button,.ytp-ad-skip-button-modern,.ytp-ad-skip-button,.ytp-ad-overlay-close-button,[id^=skip-button] button')
          .forEach(b => b.click());
        if (v?.paused) v.play().catch(() => {});
      } else if (v && v.duration > 0 && v.readyState >= 1) break;
      await sleep(500);
    }
    if (adShowing()) return { error: 'ad still showing: find("Skip") and click it, or run sc.setup() again to keep waiting' };
    try { p.setAutonav?.(false); } catch {}
    if (!document.getElementById('sc-style')) {
      const st = Object.assign(document.createElement('style'), { id: 'sc-style' });
      st.textContent = '.ytp-caption-window-container,.ytp-chrome-bottom,.ytp-gradient-bottom,.ytp-chrome-top,.ytp-pause-overlay,.ytp-ce-element{display:none!important}';
      document.head.appendChild(st);
    }
    try { p.unloadModule?.('captions'); } catch {}
    const levels = (p.getAvailableQualityLevels?.() || []).filter(l => l !== 'auto');
    const q = quality || (levels.includes('hd1080') ? 'hd1080' : levels[0]);   // 1080p: 4K only slows seeking
    try { p.setPlaybackQualityRange(q, q); p.setPlaybackQuality?.(q); } catch {}
    const v = vid();
    v.muted = true; v.pause();
    const want = { hd2160: 2160, hd1440: 1440, hd1080: 1080, hd720: 720, large: 480 }[q] || 0;
    const t0 = v.currentTime;
    for (let i = 0; i < 20 && v.videoHeight < want; i++) {   // re-seek until the new quality is decoded
      if (!v.paused) v.pause();
      await I.seek(Math.min(v.duration - 1, t0 + 0.5 + i * 0.25));
      await sleep(300);
    }
    const saved = await sc.saved().catch(() => null);
    return { duration: r3(v.duration), quality: q, size: [v.videoWidth, v.videoHeight], ad,
      ...(saved ? { saved: { ...saved, note: 'await sc.restore() to pick it up, sc.forget() to start again' } } : {}) };
  };
  sc.load = async id => {
    player().loadVideoById(id);
    sc.box = sc.staves = sc.cursor = null; sc.pages = []; sc.events = []; sc.downbeats = [];
    await sleep(1500);
    return sc.setup();
  };

  I.seek = async function (t) {
    for (let i = 0; adShowing() && i < 240; i++) {   // a mid-roll ad: wait it out (muted), clicking Skip
      document.querySelectorAll('.ytp-skip-ad-button,.ytp-ad-skip-button-modern,.ytp-ad-skip-button,[id^=skip-button] button').forEach(b => b.click());
      const a = vid(); if (a) { a.muted = true; if (a.paused) a.play().catch(() => {}); }
      if (sc.job) sc.job.progress = 'waiting for an ad; find("Skip") and click it to speed up';
      await sleep(500);
    }
    for (let i = 0; !(vid()?.duration > 0) && i < 100; i++) await sleep(100);   // still loading
    const v = vid();
    t = Math.max(0, Math.min(t, v.duration - 0.05));
    if (!v.paused) v.pause();
    if (Math.abs(v.currentTime - t) > 1e-4 || v.readyState < 2) {
      await new Promise(r => {
        const done = () => { v.removeEventListener('seeked', done); clearTimeout(to); r(); };
        const to = setTimeout(done, 10000);
        v.addEventListener('seeked', done);
        v.currentTime = t;
      });
    }
    for (let i = 0; v.readyState < 2 && i < 200; i++) await sleep(50);
  }
  I.grab = async function (t, b) {
    await I.seek(t);
    cx.drawImage(vid(), 0, 0, W, H);
    return b ? cx.getImageData(b.x, b.y, b.w, b.h) : cx.getImageData(0, 0, W, H);
  }
  sc.frame = async t => {
    await I.seek(t);
    const c = mk(W, H); c.getContext('2d').drawImage(vid(), 0, 0, W, H); return c;
  };
  sc.crop = (c, b = sc.box) => {
    const o = mk(b.w, b.h); o.getContext('2d').drawImage(c, b.x, b.y, b.w, b.h, 0, 0, b.w, b.h); return o;
  };

  // ---- pixels ---------------------------------------------------------------------------
  // cls bits: 1 ink (dark, not coloured), 2 paper (light), 4 coloured (also pale highlights),
  // 8 mark (any grey or black, including thin anti-aliased lines). hue only for coloured.
  I.classify = function (d) {
    const n = d.width * d.height, a = d.data, cls = new Uint8Array(n), hue = new Int16Array(n), lum = new Uint8Array(n);
    // scale so the paper is white even when the video dims the frame (fades, intros)
    const hist = new Uint32Array(256);
    for (let j = 0; j < a.length; j += 64) hist[(a[j] * 299 + a[j + 1] * 587 + a[j + 2] * 114) / 1000 | 0]++;
    let paper = 255; for (let acc = 0, tot = (a.length / 64) * 0.1; paper > 0 && (acc += hist[paper]) < tot; paper--);
    const k = paper > 100 && paper < 235 ? 245 / paper : 1;
    for (let i = 0, j = 0; i < n; i++, j += 4) {
      const r = Math.min(255, a[j] * k), g = Math.min(255, a[j + 1] * k), b = Math.min(255, a[j + 2] * k);
      const mx = r > g ? (r > b ? r : b) : (g > b ? g : b), mn = r < g ? (r < b ? r : b) : (g < b ? g : b);
      const s = mx - mn, l = (r * 299 + g * 587 + b * 114) / 1000;
      let c = 0;
      if ((l < 100 && s < 90) || (l < 150 && s < 50)) c = 1;
      if (l > 170) c |= 2;
      if (l < 200 && s < 70) c |= 8;
      lum[i] = l;
      if (s > 24 && mx > 70) {
        c |= 4;
        let h = mx === r ? (g - b) / s : mx === g ? 2 + (b - r) / s : 4 + (r - g) / s;
        h *= 60; hue[i] = h < 0 ? h + 360 : h;
      }
      cls[i] = c;
    }
    return { w: d.width, h: d.height, cls, hue, lum };
  }
  // Page signature: ink on a grid of CELL px cells, leaving out rows that are mostly ink
  // (staff lines), which every page shares.
  I.sig = function (F) {
    const cw = Math.ceil(F.w / CELL), ch = Math.ceil(F.h / CELL), cnt = new Uint16Array(cw * ch);
    for (let y = 0; y < F.h; y++) {
      const o = y * F.w, r = ((y / CELL) | 0) * cw;
      let n = 0; for (let x = 0; x < F.w; x += 4) n += F.cls[o + x] & 1;
      if (n > 0.3 * F.w / 4) continue;
      for (let x = 0; x < F.w; x++) if (F.cls[o + x] & 1) cnt[r + ((x / CELL) | 0)]++;
    }
    return cnt.map(c => c >= 3 ? 1 : 0);
  }
  // Fine signature for "same page": ink on 4 px cells (staff lines left out), kept with the
  // page. Two pages are the same only when nearly every inked cell has ink within one cell in
  // the other; a cursor or a coloured note differs a little, a different bar a lot.
  I.fine = function (F) {
    const C = 4, cw = Math.ceil(F.w / C), ch = Math.ceil(F.h / C), cnt = new Uint8Array(cw * ch);
    for (let y = 0; y < F.h; y++) {
      const o = y * F.w, r = ((y / C) | 0) * cw;
      let n = 0; for (let x = 0; x < F.w; x += 4) n += F.cls[o + x] & 1;
      if (n > 0.3 * F.w / 4) continue;
      for (let x = 0; x < F.w; x++) if (F.cls[o + x] & 1) cnt[r + ((x / C) | 0)]++;
    }
    return { cw, ch, m: cnt.map(c => c >= 2 ? 1 : 0) };
  }
  I.fineDiff = function (a, b) {
    if (a.cw !== b.cw || a.ch !== b.ch) return 1;
    const { cw, ch } = a;
    let miss = 0, ink = 0;
    const near = (m, x, y) => {
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        const X = x + dx, Y = y + dy;
        if (X >= 0 && Y >= 0 && X < cw && Y < ch && m[Y * cw + X]) return true;
      }
      return false;
    };
    for (let y = 0; y < ch; y++) for (let x = 0; x < cw; x++) {
      const i = y * cw + x;
      if (a.m[i]) { ink++; if (!near(b.m, x, y)) miss++; }
      if (b.m[i]) { ink++; if (!near(a.m, x, y)) miss++; }
    }
    return ink ? miss / ink : 0;
  }
  // Is page q a repeat of page p? Same staves, same barlines and the same notes. Strict: a
  // false "different" only costs a screenshot, a false "same" loses music.
  I.samePage = function (p, q) {
    if (I.diff(p.sig, q.sig) >= 0.2 || p.staves.length !== q.staves.length) return false;
    const layout = p.staves.every((P, k) => {
      const Q = q.staves[k];
      return Math.abs(P.top - Q.top) < P.gap / 2 && P.bounds.length === Q.bounds.length &&
        P.bounds.every((x, j) => Math.abs(x - Q.bounds[j]) < P.gap);
    });
    return layout && I.fineDiff(p.fine, q.fine) < SAME_DIFF;
  }
  I.diff = function (a, b) {
    let x = 0, o = 0;
    for (let i = 0; i < a.length; i++) if (a[i] | b[i]) { o++; if (a[i] !== b[i]) x++; }
    return o < 20 ? (o ? 1 : 0) : x / o;
  }

  // ---- staves and barlines --------------------------------------------------------------
  I.staves = function (F) {
    // staff-line rows: darker than the rows D px above and below, across much of the width
    const { w, h, lum } = F, D = 4, rows = [];
    for (let y = D; y < h - D; y++) {
      let c = 0;
      for (let x = 0, o = y * w; x < w; x++) { const l = lum[o + x] + 40; if (l < lum[o - D * w + x] && l < lum[o + D * w + x]) c++; }
      rows[y] = c;
    }
    const lines = [], power = {};
    for (let y = D; y < h - D; y++) {
      if (rows[y] < 0.15 * w) continue;
      let s = 0, m = 0, p = 0;
      while (y < h - D && rows[y] >= 0.15 * w) { s += rows[y]; m += rows[y] * y; p = Math.max(p, rows[y]); y++; }
      lines.push(m / s); power[m / s] = p;
    }
    // 5 evenly spaced lines make a staff. Beams can look like lines, so take even groups
    // whose weakest line is strongest first (staff lines run the whole width), no overlaps.
    const groups = [];
    for (let i = 0; i < lines.length; i++) for (let a = i + 1; a < Math.min(i + 7, lines.length); a++) {
      const g = lines[a] - lines[i];
      if (g < 6) continue;
      const L = [lines[i], lines[a]];
      for (let k = 2; k < 5; k++) {
        const gk = (L[k - 1] - L[0]) / (k - 1), want = L[k - 1] + gk;
        const near = lines.reduce((b, y) => Math.abs(y - want) < Math.abs(b - want) ? y : b, -1e9);
        if (Math.abs(near - want) > 0.15 * gk + 1) break;
        L.push(near);
      }
      if (L.length < 5) continue;
      const gg = (L[4] - L[0]) / 4, err = Math.max(...L.map((y, k) => Math.abs(y - L[0] - k * gg)));
      groups.push({ L, g: gg, err, rank: (err > 0.1 * gg + 1 ? 1e6 : 0) - Math.min(...L.map(y => power[y])) });
    }
    groups.sort((a, b) => a.rank - b.rank);
    const out = [];
    for (const G of groups) {
      if (out.some(s => G.L[0] <= s.bottom + G.g && G.L[4] >= s.top - G.g)) continue;
      const s = I.staff(F, G.L, G.g);
      if (s.right - s.left > 20 * s.gap) out.push(s);
    }
    return out.sort((a, b) => a.top - b.top);
  }
  // a vertical line at x: grey/black in column x or x+1 (thin lines are split over two),
  // and clearly darker than 2-3 px either side (so not the edge of a highlight), unless
  // both sides are dark too (a staff line crossing it)
  I.mark = function (F, x, y) {
    const { w, cls, lum } = F, o = y * w + x, side = Math.min(lum[o - 2], lum[o + 3]);
    return ((cls[o] | cls[o + 1]) & 8) && (Math.min(lum[o], lum[o + 1]) + 30 < side || side < 185);
  }
  // marked from the top line to the bottom one, no break over 2 px
  I.solid = function (F, top, bot, x) {
    let c = 0, run = 0;
    for (let y = top; y <= bot; y++) { if (I.mark(F, x, y)) { c++; run = 0; } else if (++run > 2) return false; }
    return c >= 0.95 * (bot - top + 1);
  }
  // A note stem can cover the whole staff too, but it ends in a notehead, which hangs off one
  // side of it: over part of the staff its ink reaches well to one side only. A barline (thin,
  // thick or double) is as wide all the way down, or wider on both sides where an accent or a
  // beam crosses it.
  I.stem = function (F, top, bot, g, x) {
    const { w, cls } = F, runs = [], m = (X, y) => cls[y * w + X] & 8;
    for (let y = top + 2; y <= bot - 2; y++) {
      if ([0, 1, 2, 3, 4].some(k => Math.abs(y - (top + k * (bot - top) / 4)) <= 2)) continue;   // a staff line
      let a = m(x, y) ? x : m(x + 1, y) ? x + 1 : m(x - 1, y) ? x - 1 : -1;
      if (a < 0) continue;
      let b = a; while (a > 0 && m(a - 1, y)) a--; while (b < w - 1 && m(b + 1, y)) b++;
      runs.push([a, b]);
    }
    if (!runs.length) return false;
    const mid = k => runs.map(r => r[k]).sort((p, q) => p - q)[runs.length >> 1], a0 = mid(0), b0 = mid(1);
    return runs.filter(([a, b]) => b - a > b0 - a0 + 0.6 * g && Math.min(a0 - a, b - b0) < 0.2 * g).length >= 0.4 * g;
  }
  // The barline nearest x (within 1.5 spaces) on staff s of page p, from the page image: a
  // line over the whole staff, even with a note or a beam against it; one that is not a stem
  // first. null if there is none, or it is a barline already.
  I.lineNear = function (p, s, x) {
    const st = p.staves[s], g = st.gap, c = p.img;
    if ((c.k ?? 1) !== 1) return null;
    p.F ??= I.classify(c.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, c.width, c.height));
    const F = p.F, groups = [];
    for (let X = Math.max(3, Math.round(x - 1.5 * g)); X <= Math.min(F.w - 4, Math.round(x + 1.5 * g)); X++) {
      if (!I.solid(F, st.top, st.bottom, X)) continue;
      const q = groups[groups.length - 1];
      if (q && X - q[1] <= 2) q[1] = X; else groups.push([X, X]);
    }
    const lines = groups.map(([a, b]) => Math.round((a + b) / 2))
      .filter(X => !st.bounds.some(y => Math.abs(X - y) < 3 * g))
      .map(X => ({ X, stem: I.stem(F, st.top, st.bottom, g, X), d: Math.abs(X - x) }))
      .sort((a, b) => a.stem - b.stem || a.d - b.d);
    return lines.length ? lines[0].X : null;
  }
  I.staff = function (F, L, g) {
    const { w, h, cls, lum } = F, top = Math.round(L[0]), bot = Math.round(L[4]);
    // horizontal extent: longest run of ink on the top or bottom line, gaps up to one space
    const onLine = x => [L[0], L[4]].some(y => [-1, 0, 1].some(d => cls[(Math.round(y) + d) * w + x] & 12));  // line or cursor
    let best = [0, 0], st = -1, last = -1;
    for (let x = 0; x <= w; x++) {
      if (x < w && onLine(x)) { if (st < 0 || x - last > g) st = x; last = x; if (last - st > best[1] - best[0]) best = [st, last]; }
    }
    const [left, right] = best;
    // barlines: ink on the whole staff height, nothing just above and below it
    const reach = Math.max(3, Math.round(0.7 * g)), cand = [];
    const mark = (x, y) => I.mark(F, x, y);
    const inkFrac = (x, y0, y1) => { let c = 0; for (let y = y0; y <= y1; y++) if (mark(x, y)) c++; return c / (y1 - y0 + 1); };
    for (let x = Math.max(left, 2) + 2; x < Math.min(right, w - 4) - 1; x++) {
      if (!I.solid(F, top, bot, x)) continue;
      const a0 = Math.max(0, top - 2 - reach), b1 = Math.min(h - 1, bot + 2 + reach);
      if (inkFrac(x, a0, top - 3) < 0.5 && inkFrac(x, bot + 3, b1) < 0.5) cand.push(x);
    }
    const bars = [];
    for (const x of cand) {
      const p = bars[bars.length - 1];
      if (p && x - p[1] <= 0.9 * g) p[1] = x; else bars.push([x, x]);
    }
    // not a stem, and no bar is narrower than 3 spaces: a line that close to the last one is a
    // stem or an edge
    const xs = [];
    for (const x of bars.map(([a, b]) => Math.round((a + b) / 2)))
      if (!I.stem(F, top, bot, g, x) && x - (xs.length ? xs[xs.length - 1] : left) >= 3 * g && right - x >= 3 * g) xs.push(x);
    const bounds = [left, ...xs, right];
    return { top, bottom: bot, gap: r3(g), left, right, barlines: xs, bounds };
  }

  // ---- score box ------------------------------------------------------------------------
  sc.findScore = async ({ t, box } = {}) => {
    const v = vid();
    const times = t != null ? [t] : [v.currentTime, 30, 60, 15, 90, 120, 45].filter(x => x < v.duration);
    for (const tt of times) {
      const F = I.classify(await I.grab(tt));
      let S = I.staves(F);
      if (!S.length) continue;
      let b = box;
      if (!b) {
        const g = Math.max(...S.map(s => s.gap));
        const paperRow = y => { let c = 0; const x0 = Math.min(...S.map(s => s.left)), x1 = Math.max(...S.map(s => s.right));
          for (let x = x0; x <= x1; x += 2) if (F.cls[y * W + x] & 2) c++; return c / ((x1 - x0) / 2 + 1) > 0.6; };
        let y0 = Math.min(...S.map(s => s.top)) - g / 2, y1 = Math.max(...S.map(s => s.bottom)) + g / 2;
        const lim0 = Math.max(0, y0 - 8 * g), lim1 = Math.min(H - 1, y1 + 6 * g);   // stop at the video above/below
        // out to the last paper row, across rows of beams, noteheads or text (up to a space of
        // rows that are not mostly paper), so marks above and below the staff stay in the box
        const out = (y, dir, lim) => {
          let last = y;
          for (let z = Math.round(y) + dir, run = 0; dir < 0 ? z >= lim : z <= lim; z += dir) {
            if (paperRow(z)) { last = z; run = 0; } else if (++run > g) break;
          }
          return last;
        };
        y0 = Math.min(y0, out(y0, -1, lim0)); y1 = Math.max(y1, out(y1, 1, lim1));
        y0 = Math.max(0, Math.min(y0, Math.min(...S.map(s => s.top)) - 1.5 * g));
        y1 = Math.min(H - 1, Math.max(y1, Math.max(...S.map(s => s.bottom)) + 1.5 * g));
        // sideways: as far as the paper goes (later pages can be wider than this one)
        const paperCol = x => { let c = 0; for (let y = Math.round(y0); y <= y1; y += 2) if (F.cls[y * W + x] & 2) c++; return c / ((y1 - y0) / 2 + 1) > 0.6; };
        let x0 = Math.min(...S.map(s => s.left)), x1 = Math.max(...S.map(s => s.right));
        while (x0 > 0 && paperCol(x0 - 1)) x0--;
        while (x1 < W - 1 && paperCol(x1 + 1)) x1++;
        x0 = Math.max(0, Math.min(x0, Math.min(...S.map(s => s.left)) - Math.round(g)));
        x1 = Math.min(W, Math.max(x1 + 1, Math.max(...S.map(s => s.right)) + Math.round(g)));
        b = { x: x0, y: Math.round(y0), w: x1 - x0, h: Math.round(y1 - y0) + 1 };
      }
      sc.box = b;
      sc.staves = I.staves(I.classify(await I.grab(tt, b)));
      return { t: r3(tt), box: b, staves: sc.staves.map(sv) };
    }
    return { error: 'no 5-line staff found; set sc.box = {x, y, w, h} (1920x1080 frame coordinates) and retry with findScore({box})' };
  };
  const sv = s => ({ top: s.top, bottom: s.bottom, gap: s.gap, barlines: s.bounds });

  // ---- cursor ---------------------------------------------------------------------------
  const hueOk = (h, c) => Math.abs(((h - c.hue + 540) % 360) - 180) <= c.tol;
  I.cursorIn = function (F, S, c) {
    let best = null;
    S.forEach((s, k) => {
      const y0 = Math.max(0, Math.round(s.top - 2 * s.gap)), y1 = Math.min(F.h - 1, Math.round(s.bottom + 2 * s.gap));
      const hist = new Uint32Array(F.w); let n = 0;
      const xa = Math.max(0, Math.round(s.left - s.gap)), xb = Math.min(F.w, Math.round(s.right + s.gap));
      for (let y = y0; y <= y1; y++) for (let x = xa, o = y * F.w; x < xb; x++)
        if ((F.cls[o + x] & 4) && hueOk(F.hue[o + x], c)) { hist[x]++; n++; }
      if (n < 3 * s.gap || (best && n <= best.n)) return;
      let acc = 0, x = 0, x0 = -1;
      for (; x < F.w; x++) { acc += hist[x]; if (x0 < 0 && acc > 0.05 * n) x0 = x; if (acc >= n / 2) break; }
      best = { staff: k, x, x0, n };
    });
    return best;
  }
  // "page.staff.bar" of a cursor on page p (null when off the staff)
  I.keyOf = function (p, c) {
    if (!p || !c) return null;
    const s = p.staves[c.staff], b = s.bounds;
    if (c.x < b[0] || c.x > b[b.length - 1] + s.gap) return null;
    let i = 0; while (i < b.length - 2 && c.x >= b[i + 1]) i++;
    return `${p.i}.${c.staff}.${i}`;
  }
  // Same bar? A new page object that looks like the last one (a cursor or fade made the scan
  // see a "new" page) with the cursor in the same staff and bar is not a new bar.
  I.sameKey = function (a, b) {
    if (a === b) return true;
    if (!a || !b) return false;
    const [pa, sa, ba] = a.split('.'), [pb, sb, bb] = b.split('.');
    return sa === sb && ba === bb && I.diff(sc.pages[pa].sig, sc.pages[pb].sig) < PAGE_DIFF;
  }
  // Cursor colour from a list of {F, S} frames spread over the video. The cursor is the colour
  // that, in most frames, sits in a narrow band on one staff, and is somewhere else in each.
  // A tinted paper fills the whole staff and played notes that change colour spread over
  // everything already played, so neither is narrow; a coloured logo is narrow but never
  // moves. Each hue range (15 degree bins, alone or with a neighbour) is scored that way.
  // Some scores colour more than one moving thing (the current bar's notes, the current note
  // and a cursor line): of the colours seen in most frames, the narrowest band is the cursor.
  // -> [{hue, tol, frames, width, n, inBand}, ...] best first (width: median band, px).
  I.cursorCandidates = function (list) {
    const NB = 24, per = [];   // per frame: per staff, per hue bin, a column histogram (x / 2)
    for (const { F, S } of list) {
      const f = S.map(s => {
        const xa = Math.max(0, Math.round(s.left - s.gap)), xb = Math.min(F.w, Math.round(s.right + s.gap)), cols = (xb - xa) >> 1;
        const h = Array.from({ length: NB }, () => new Uint32Array(cols + 1));
        const y0 = Math.max(0, Math.round(s.top - 2 * s.gap)), y1 = Math.min(F.h - 1, Math.round(s.bottom + 2 * s.gap));
        for (let y = y0; y <= y1; y++) for (let x = xa, o = y * F.w; x < xb; x += 2)
          if (F.cls[o + x] & 4) h[(F.hue[o + x] / 15) | 0][(x - xa) >> 1]++;
        return { s, xa, cols, h };
      });
      per.push(f);
    }
    const look = bins => {   // narrow-band frames for this set of hue bins
      const pos = [], widths = [];
      let n = 0, total = 0;
      for (const f of per) {
        let best = null;
        for (const [k, { s, xa, cols, h }] of f.entries()) {
          const col = new Uint32Array(cols + 1);
          for (const b of bins) for (let i = 0; i <= cols; i++) col[i] += h[b][i];
          let m = 0; for (let i = 0; i <= cols; i++) m += col[i];
          if (!best || m > best.m) best = { k, s, xa, cols, col, m };
        }
        total += f.reduce((a, { h }) => a + bins.reduce((c, b) => c + h[b].reduce((x, y) => x + y, 0), 0), 0);
        if (!best || best.m < best.s.gap) continue;   // too few pixels to be a cursor
        // the middle 80% of this colour's pixels on its staff
        let acc = 0, p10 = -1, p90 = -1;
        for (let i = 0; i <= best.cols; i++) { acc += best.col[i]; if (p10 < 0 && acc >= 0.1 * best.m) p10 = i; if (acc >= 0.9 * best.m) { p90 = i; break; } }
        const width = (p90 - p10) * 2, span = best.s.right - best.s.left;
        if (width > 0.3 * span) continue;
        widths.push(width);
        pos.push(best.k * 1e4 + best.xa + (p10 + p90));   // staff and x of the band (a staff change counts as a big move)
        n += best.m;
      }
      const m = pos.reduce((a, x) => a + x, 0) / (pos.length || 1), moves = Math.sqrt(pos.reduce((a, x) => a + (x - m) ** 2, 0) / (pos.length || 1));
      widths.sort((a, b) => a - b);
      return { frames: pos.length, n, total, moves, width: widths[widths.length >> 1] };
    };
    const out = [];
    for (let b = 0; b < NB; b++) for (const bins of [[b], [b, (b + 1) % NB]]) {
      const r = look(bins);
      if (r.frames < Math.max(3, 0.4 * per.length) || r.moves < 30) continue;
      const hue = bins.length === 1 ? b * 15 + 7.5 : ((b + 1) * 15) % 360;
      out.push({ hue, tol: bins.length === 1 ? 12 : 18, frames: r.frames, width: r.width, n: r.n, inBand: r3(r.n / r.total) });
    }
    // seen in most frames (within a quarter of the best, so one missed frame doesn't decide it);
    // then the narrowest band (a cursor line, not a bar of notes); then the most pixels
    const most = Math.max(0, ...out.map(c => c.frames)), many = c => c.frames >= 0.75 * most;
    out.sort((a, b) => many(b) - many(a) || a.width - b.width || b.n - a.n);
    // one entry per colour: drop ranges overlapping a better one
    return out.filter((c, i) => !out.slice(0, i).some(d => Math.abs(((c.hue - d.hue + 540) % 360) - 180) <= 15));
  }

  // ---- scanning -------------------------------------------------------------------------
  I.bg = function (name, fn) {
    if (sc.job && !sc.job.done) throw new Error(sc.job.name + ' is still running: await sc.wait(), or sc.stop()');
    sc.stopping = false;
    const j = sc.job = { name, done: false, progress: '' };
    j.promise = fn(j).then(r => { j.result = r; j.done = true; return r; }, e => { j.error = String(e.stack || e); j.done = true; return { error: j.error }; });
    return j.promise;
  }
  sc.stop = async () => { sc.stopping = true; await sc.job?.promise; sc.stopping = false; return 'stopped'; };
  sc.wait = async (sec = 25) => {
    const j = sc.job; if (!j) return 'no job';
    await Promise.race([j.promise, sleep(sec * 1000)]);
    return j.done ? (j.error ? { error: j.error } : j.result) : { running: j.name, progress: j.progress };
  };

  const SNAP_W = W;   // full resolution, so sc.bars() can enlarge a bar and stay sharp
  I.snap = function (F0) { // keep a copy of the current frame's box, at most SNAP_W wide
    const b = sc.box, k = Math.min(1, SNAP_W / b.w), c = mk(Math.round(b.w * k), Math.round(b.h * k));
    c.getContext('2d').drawImage(cv, b.x, b.y, b.w, b.h, 0, 0, c.width, c.height); c.k = k; return c;
  }
  I.look = async function (t) {
    if (sc.stopping) throw new Error('stopped by sc.stop()');
    const F = I.classify(await I.grab(t, sc.box)); return { F, s: I.sig(F), S: I.staves(F) }; }
  // Is frame (sig s, staves S) still page p? Same ink and staves, and barlines where p has them.
  // A cursor can hide a barline: a frame that shows all of p's barlines plus one more per staff
  // is the same page, and a barline seen like that twice is added to p.
  I.onPage = function (s, S, p) {
    if (!p || I.diff(s, p.sig) >= PAGE_DIFF || S.length !== p.staves.length) return false;
    let more = false;
    const ok = S.every((q, k) => {
      const P = p.staves[k], has = (a, x) => a.some(y => Math.abs(x - y) < P.gap);
      if (Math.abs(q.top - P.top) >= P.gap) return false;
      const extra = q.barlines.filter(x => !has(P.bounds, x));
      if (!extra.length) return true;
      if (extra.length > 1 || !P.barlines.every(x => has(q.barlines, x))) return false;
      return (more = true);
    });
    if (ok && more) p.staves.forEach((P, k) => {
      for (const x of S[k].barlines) {
        if (P.bounds.some(y => Math.abs(x - y) < 3 * P.gap)) continue;
        P.seen = P.seen || [];
        const e = P.seen.find(z => Math.abs(z[0] - x) < P.gap);
        if (!e) { P.seen.push([x, 1]); continue; }
        if (++e[1] === 2) { P.barlines = [...P.barlines, x].sort((a, b) => a - b); P.bounds = [P.left, ...P.barlines, P.right]; }
      }
    });
    return ok;
  }

  // ---- saving ---------------------------------------------------------------------------
  // Everything a scan finds is kept in youtube.com's IndexedDB, per video, as it is found:
  // each page (its image and geometry) the moment it is seen, the scan's progress every
  // CHECK samples, and the result when the job ends. If the tab or pane closes, open the
  // video again, load the tool and run `await sc.restore()` (sc.setup() says when there is
  // something saved); a job that was cut short carries on with timeDownbeats({resume: true})
  // or captureAll({resume: true}). sc.forget() deletes what is saved for the video.
  const CHECK = 20;
  let dbp = null;
  const db = () => dbp ??= new Promise((res, rej) => {
    const r = indexedDB.open('sc-capture', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('kv');
    r.onsuccess = () => res(r.result); r.onerror = () => { dbp = null; rej(r.error); };
  });
  const store = async (mode, fn) => {
    const d = await db();
    return new Promise((res, rej) => {
      const t = d.transaction('kv', mode), q = fn(t.objectStore('kv'));
      t.oncomplete = () => res(q?.result); t.onerror = t.onabort = () => rej(t.error);
    });
  };
  const range = p => IDBKeyRange.bound(p, p + '￿');
  I.vid = () => { try { const id = player().getVideoData().video_id; if (id) return id; } catch {} return new URLSearchParams(location.search).get('v') || 'video'; };
  I.put = (key, val) => store('readwrite', s => s.put(val, `${I.vid()}/${key}`));
  I.get = key => store('readonly', s => s.get(`${I.vid()}/${key}`));
  I.getAll = prefix => store('readonly', s => s.getAll(range(`${I.vid()}/${prefix}`)));
  const pad = i => String(i).padStart(4, '0');
  const meta = p => ({ i: p.i, t: p.t, same: p.same, sig: p.sig, staves: p.staves, fine: p.fine, k: p.img.k, w: p.img.width, h: p.img.height });
  I.pending = [];
  I.savePage = function (p) {   // image once, geometry now (and again at each checkpoint)
    const v = I.vid();
    const job = (async () => {
      const blob = await new Promise(r => p.img.toBlob(r, 'image/png'));
      await store('readwrite', s => { s.put({ i: p.i, blob }, `${v}/img/${pad(p.i)}`); s.put(meta(p), `${v}/page/${pad(p.i)}`); });
    })().catch(e => { sc.saveError = String(e); });
    I.pending.push(job);
    return job;
  }
  I.flush = async () => { const p = I.pending; I.pending = []; await Promise.all(p); };
  // state: box, cursor, result and (while a job runs) its checkpoint, with every page's geometry
  I.saveState = async function (job = null) {
    await I.flush();
    const v = I.vid();
    await store('readwrite', s => {
      for (const p of sc.pages) s.put(meta(p), `${v}/page/${pad(p.i)}`);
      s.put({ box: sc.box, cursor: sc.cursor, events: sc.events, downbeats: sc.downbeats, firstKey: sc.firstKey,
        result: sc.result ?? null, pages: sc.pages.length, job, savedAt: Date.now() }, `${v}/state`);
    });
  }
  sc.saved = async () => {
    const st = await I.get('state').catch(() => null);
    if (!st) return null;
    return { pages: st.pages, bars: st.downbeats?.length ?? 0, cutShort: st.job ? `${st.job.name} stopped at t=${st.job.t?.toFixed(1)}` : null,
      savedAt: new Date(st.savedAt).toISOString() };
  };
  sc.restore = async () => {
    const st = await I.get('state'), metas = await I.getAll('page/'), imgs = await I.getAll('img/');
    if (!st && !metas.length) return { error: `nothing saved for video ${I.vid()}` };
    const blobs = new Map(imgs.map(x => [x.i, x.blob])), pages = [];
    for (const m of metas.sort((a, b) => a.i - b.i)) {
      if (m.i !== pages.length || !blobs.has(m.i)) break;   // keep the unbroken run from page 0
      const bmp = await createImageBitmap(blobs.get(m.i)), img = mk(m.w, m.h);
      img.getContext('2d').drawImage(bmp, 0, 0); img.k = m.k;
      const { k, w, h, ...p } = m;
      pages.push({ ...p, img });
    }
    sc.pages = pages;
    sc.box = st?.box ?? sc.box; sc.cursor = st?.cursor ?? sc.cursor;
    sc.events = st?.events ?? []; sc.downbeats = st?.downbeats ?? []; sc.firstKey = st?.firstKey; sc.result = st?.result ?? null;
    return { video: I.vid(), pages: pages.length, bars: sc.downbeats.length,
      ...(st?.job ? { cutShort: `${st.job.name} stopped at t=${st.job.t.toFixed(1)}: ${st.job.name}({resume: true}) carries on` } : {}),
      ...(sc.result ? { result: sc.result } : {}) };
  };
  sc.forget = () => store('readwrite', s => s.delete(range(`${I.vid()}/`))).then(() => 'forgotten');
  // a job's checkpoint, saved every CHECK samples, and how to pick it up again
  I.checkpoint = (name, o, n, t, cur, samples) => I.saveState({ name, o, n, t, cur: cur?.i ?? -1, pages: sc.pages.length, cursor: sc.cursor,
    samples: samples.map(x => ({ t: x.t, p: x.page ? x.page.i : -1, c: x.c ?? null })) });
  I.resume = async function (name) {
    const st = await I.get('state');
    if (st?.job?.name !== name) return null;
    const ck = st.job;
    await sc.restore();
    sc.pages.length = Math.min(sc.pages.length, ck.pages);   // pages found after the checkpoint come again
    sc.cursor = ck.cursor;
    return { o: ck.o, scan: { n: ck.n, cur: sc.pages[ck.cur] ?? null,
      samples: ck.samples.map(x => ({ t: x.t, page: x.p >= 0 ? sc.pages[x.p] ?? null : null, c: x.c })) } };
  }

  // Step through [start, end]; a page is a score image that stays for 2+ samples. With
  // `resume` ({n, cur, samples} from a checkpoint) it carries on after sample n.
  // With a cursor colour it also turns the page when the cursor jumps back (to an earlier staff,
  // or well to the left on its staff) on a frame that looks like the current page: the next line
  // can differ from the last by a few notes, too little for the page signature to see.
  I.pagesScan = async function (j, { start, end, step, onSample, resume, onCheck, cursor }) {
    const pages = sc.pages = resume ? sc.pages : [], samples = resume ? resume.samples : [];
    let cand = null, cur = resume?.cur ?? null, lastC = null;
    for (let n = resume ? resume.n + 1 : 0, t; (t = start + n * step) <= end + 1e-6; n++) {
      const { F, s, S } = await I.look(t);
      j.progress = `t=${t.toFixed(1)}/${end} pages=${pages.length}`;
      let pg = null;
      const on = I.onPage(s, S, cur), c = on && cursor ? I.cursorIn(F, cur.staves, cursor) : null;
      if (on && !I.jumpedBack(cur, c)) { pg = cur; cand = null; I.reach(cur, c, lastC); lastC = c; }
      else if (cand && I.onPage(s, S, cand)) {
        // a new page: keep only barlines seen in both frames (drops one-frame artefacts)
        S.forEach((q, k) => { q.barlines = q.barlines.filter(x => cand.staves[k].barlines.some(y => Math.abs(x - y) < q.gap)); q.bounds = [q.left, ...q.barlines, q.right]; });
        cur = { i: pages.length, t: cand.t, sig: s, staves: S, img: I.snap(), fine: I.fine(F) };
        const same = pages.findIndex(p => I.samePage(p, cur));
        if (same >= 0) cur.same = same;
        pages.push(cur); pg = cur;
        I.savePage(cur);
        samples.forEach(x => { if (x.cand === cand) x.page = cur; });
        cand = null;
        lastC = cursor ? I.cursorIn(F, cur.staves, cursor) : null;
      } else { cand = S.length ? { t, sig: s, staves: S } : null; lastC = null; }
      const x = { t, page: pg, cand: pg ? null : cand, F: onSample ? F : null };
      samples.push(x);
      if (onSample) { await onSample(x); x.F = null; }
      if (onCheck && n % CHECK === CHECK - 1) await onCheck(n, t, cur, samples);
    }
    return samples;
  }

  // How far the cursor has got on page p (staff * 1e5 + x), from two samples in a row, so one
  // stray reading can't move it on. jumpedBack: cursor c is on an earlier staff, or 40% of the
  // staff's width or more to the left on the same one.
  const cpos = c => c.staff * 1e5 + c.x;
  I.reach = function (p, c, prev) {
    if (!p || !c || !prev) return;
    const v = Math.min(cpos(c), cpos(prev));
    if (p.reached == null || v > p.reached) p.reached = v;
  }
  I.jumpedBack = function (p, c) {
    if (!p || !c || p.reached == null) return false;
    const rs = Math.floor(p.reached / 1e5), rx = p.reached - rs * 1e5, st = p.staves[c.staff];
    return c.staff < rs || (c.staff === rs && c.x < rx - 0.4 * (st.right - st.left));
  }

  sc.captureAll = (o = {}) => I.bg('captureAll', async j => {
    let resume = null;
    if (o.resume) {
      const r = await I.resume('captureAll');
      if (!r) return { error: 'no cut-short captureAll saved for this video' };
      o = r.o; resume = r.scan;
    }
    if (!sc.box) await sc.findScore();
    const v = vid(), start = o.start ?? 0, end = Math.min(o.end ?? v.duration - 0.5, v.duration - 0.1);
    o = { start, end, step: o.step ?? 1 };
    sc.result = null;
    await I.pagesScan(j, { ...o, resume, onCheck: (n, t, cur, samples) => I.checkpoint('captureAll', o, n, t, cur, samples) });
    sc.events = []; sc.downbeats = [];
    await I.saveState();
    return I.index();
  });
  I.index = function () {
    return { box: sc.box, pages: sc.pages.map(p => ({ i: p.i, t: r3(p.t), ...(p.same != null ? { same: p.same } : {}),
      staves: p.staves.map(sv) })), note: 'pages with "same" repeat an earlier page; sc.show(i) to view' };
  }

  sc.timeDownbeats = (o = {}) => I.bg('timeDownbeats', async j => {
    let resume = null;
    if (o.resume) {
      const r = await I.resume('timeDownbeats');
      if (!r) return { error: 'no cut-short timeDownbeats saved for this video' };
      o = r.o; resume = r.scan;
    }
    if (!sc.box) await sc.findScore();
    const v = vid(), start = o.start ?? 0, end = Math.min(o.end ?? v.duration - 0.5, v.duration - 0.1);
    const step = o.step ?? 0.3, eps = o.eps ?? 1 / 60;
    o = { ...o, start, end, step, resume: undefined, cursor: undefined };
    sc.result = null;
    // 1. cursor colour: from a dozen frames spread over the range
    let cands;
    if (!resume) {
      sc.cursor = null;
      if (o.cursor) sc.cursor = o.cursor;
      else {
        const list = [];
        for (let k = 0; k < 12; k++) { const { F, S } = await I.look(start + (end - start) * (k + 0.5) / 12); if (S.length) list.push({ F, S }); }
        cands = I.cursorCandidates(list);
        sc.cursor = cands[0] ? { hue: cands[0].hue, tol: cands[0].tol } : null;
        if (!sc.cursor) return { error: 'no moving coloured cursor found; pass cursor: {hue, tol}' };
      }
    }
    const C = sc.cursor;
    // 2. coarse scan: page + cursor position per sample, saved every CHECK samples
    const samples = await I.pagesScan(j, { start, end, step, resume, cursor: C, onSample: async x => {
      x.c = x.page && I.cursorIn(x.F, x.page.staves, C);
    }, onCheck: (n, t, cur, samples) => I.checkpoint('timeDownbeats', o, n, t, cur, samples) });
    samples.forEach(x => x.key = I.keyOf(x.page, x.c));   // with each page's final barlines
    // 3. bisect each change of (page, staff, bar) to ~1 frame
    const pageOf = key => sc.pages[+key.split('.')[0]];
    // the key at time t; MOVING for a frame on neither page while the page changes (a strip
    // mid-scroll, a page mid-fade): the change has begun, so it counts as after it. When the
    // frame looks like both pages (the next line differs by a few notes), the cursor decides:
    // behind where it was (ka) on page pa, it is on pb.
    const MOVING = 'moving';
    const before = (k, ka) => { const a = k.split('.').map(Number), b = ka.split('.').map(Number);
      return a[0] === b[0] && (a[1] < b[1] || (a[1] === b[1] && a[2] < b[2])); };
    async function keyAt(t, pa, pb, ka) {
      const { F, s, S } = await I.look(t);
      const onA = I.onPage(s, S, pa), onB = pa !== pb && I.onPage(s, S, pb);
      const p = onA ? pa : onB ? pb : null;
      if (!p) return pa !== pb ? MOVING : null;
      const k = I.keyOf(p, I.cursorIn(F, p.staves, C));
      if (onA && onB && k && ka && before(k, ka)) return I.keyOf(pb, I.cursorIn(F, pb.staves, C));
      return k;
    }
    const ev = [];
    let prev = null;
    for (const x of samples) {
      if (!x.key) continue;
      if (prev && !I.sameKey(x.key, prev.key)) {
        let ta = prev.t, ka = prev.key;
        const pa = () => pageOf(ka), pb = x.page;
        for (let guard = 0; guard < 8 && !I.sameKey(ka, x.key); guard++) {
          let lo = ta, hi = x.t, khi = x.key;
          while (hi - lo > eps) {
            const m = (lo + hi) / 2, k = await keyAt(m, pa(), pb, ka);
            if (k === MOVING) hi = m;
            else if (k && !I.sameKey(k, ka)) { hi = m; khi = k; } else lo = m;
          }
          ev.push({ t: r3(hi), key: khi });
          ta = hi; ka = khi;
          j.progress = `bisect: ${ev.length} downbeats, t=${hi.toFixed(1)}`;
        }
      }
      prev = x;
    }
    // changes a few frames apart are one change seen through a transition: keep the first time
    for (let i = ev.length - 1; i > 0; i--) if (ev[i].t - ev[i - 1].t < (o.merge ?? 0.12)) { ev[i - 1].key = ev[i].key; ev.splice(i, 1); }
    const first = samples.find(x => x.key);
    const dropped = [], flips = [], added = [];
    if (o.fix !== false) {
      // Steps that split one bar: a stem taken for a barline, a page that begins with the end
      // of the bar before it, a strip caught mid-scroll looking like a new page. Each puts one
      // or more short steps inside a bar, and the steps add up to about one bar. Keep the first
      // step of such a run and drop the rest; a dropped step onto another page is listed in
      // flips, any other in dropped (fix: false keeps them all).
      const L = I.barLen(ev), pg = k => k.split('.')[0];
      const merge = () => { for (let i = 0; i < ev.length - 2; i++) {
        let k = i + 1;
        while (k < ev.length && ev[k].t - ev[i].t < 0.85 * L) k++;
        if (k === i + 1 || k >= ev.length || Math.abs(ev[k].t - ev[i].t - L) >= 0.15 * L) continue;
        for (const e of ev.splice(i + 1, k - i - 1)) (pg(e.key) !== pg(ev[i].key) ? flips : dropped).push(e.t);
      } };
      merge();
      // A barline the scan missed (drawn against a note, under a beam) leaves a step of two or
      // more bars. Where the cursor was one bar into such a step, the nearest line over the
      // whole staff on that page is the missing barline: add it to the page, and a step there.
      const cursorAt = t => {   // {p, s, x} from the coarse samples either side of t
        const i = samples.findIndex(x => x.t >= t), a = samples[i - 1], b = samples[i];
        if (!a?.c || !b?.c || a.page !== b.page || a.c.staff !== b.c.staff) return null;
        return { p: a.page, s: a.c.staff, x: a.c.x + (b.c.x - a.c.x) * (t - a.t) / (b.t - a.t) };
      };
      for (let i = 0; i < ev.length - 1; i++) {
        const d = ev[i + 1].t - ev[i].t, n = Math.round(d / L);
        if (n < 2 || Math.abs(d - n * L) >= 0.15 * L) continue;
        let t = ev[i].t + d / n;
        const w = cursorAt(t), bx = w && I.lineNear(w.p, w.s, w.x);
        if (bx == null) continue;
        const st = w.p.staves[w.s];
        st.barlines = [...st.barlines, bx].sort((a, b) => a - b); st.bounds = [st.left, ...st.barlines, st.right];
        const bi = st.bounds.indexOf(bx), key = `${w.p.i}.${w.s}.${bi}`;
        const shift = k => { const [p, s, b] = k.split('.').map(Number); return p === w.p.i && s === w.s && b >= bi ? `${p}.${s}.${b + 1}` : k; };
        ev.forEach(e => e.key = shift(e.key)); if (first) first.key = shift(first.key);
        // its time to a frame, as for the others
        let lo = t - 0.3 * L, hi = t + 0.3 * L;
        while (hi - lo > eps) { const m = (lo + hi) / 2; if (await keyAt(m, w.p, w.p) === key) hi = m; else lo = m; }
        if (hi < t + 0.3 * L - eps) t = hi;
        ev.splice(i + 1, 0, { t: r3(t), key });
        added.push(r3(t));
      }
      merge();   // a short step beside a missed barline only adds up to a bar once that is found
    }
    // The end: once the score is gone (no staff or cursor for two bars or more, with at most a
    // few steps after it) or the last steps are far shorter than a bar (an outro or end card
    // cut in), the timing ends; those steps are listed in `ended`, not added as bars.
    const ended = [];
    if (ev.length > 2) {
      const L = I.barLen(ev);
      let gone = null, cut = null;
      for (const x of samples) {
        if (x.t <= ev[0].t) continue;
        if (x.key) { gone = null; continue; }
        gone ??= x.t;
        if (x.t - gone >= 2 * L && ev.filter(e => e.t > gone).length <= 4) { cut = gone; break; }
      }
      if (cut != null) while (ev.length > 1 && ev[ev.length - 1].t > cut) ended.unshift(ev.pop().t);
      while (ev.length > 2 && ev[ev.length - 1].t - ev[ev.length - 2].t < 0.5 * L) ended.unshift(ev.pop().t);
    }
    const bar0 = o.bar ?? 1;
    sc.events = ev.map((e, i) => ({ bar: bar0 + i + 1, ...e }));
    sc.downbeats = sc.events.map(e => [e.bar, e.t]);
    if (first) sc.firstKey = { bar: bar0, key: first.key };
    // 4. sanity: bar lengths far from the typical one usually mean a missed or extra bar
    const d = sc.downbeats.slice(1).map((x, i) => x[1] - sc.downbeats[i][1]), med = I.barLen(sc.events);
    const odd = d.map((x, i) => [sc.downbeats[i][0], r3(x)]).filter(([, x]) => x > 1.5 * med || x < 0.6 * med);
    sc.result = { cursor: C, ...(cands ? { cursorCandidates: cands.slice(0, 3) } : {}), pages: sc.pages.length, bars: sc.downbeats.length,
      secPerBar: r3(med), odd, flips, dropped, added, ended, countIn: I.countIn(), downbeats: JSON.stringify(sc.downbeats) };
    await I.saveState();
    return sc.result;
  });
  // Typical bar length from event times: the median gap, leaving out gaps under half the upper
  // quartile (extra events from page flips or stems make short gaps; they mustn't pull it down).
  I.barLen = function (ev) {
    const g = ev.slice(1).map((e, i) => e.t - ev[i].t).sort((a, b) => a - b);
    if (!g.length) return 0;
    const q3 = g[Math.floor(g.length * 0.75)], keep = g.filter(x => x >= 0.5 * q3);
    return keep[keep.length >> 1];
  }

  // ---- bars ----------------------------------------------------------------------------
  // Where video bar n is: {p: page, s: staff, b: bar index on the staff}, from the timing.
  I.where = function (n) {
    const e = n === sc.firstKey?.bar ? sc.firstKey : sc.events.find(x => x.bar === n);
    if (!e) return null;
    const [pi, si, bi] = e.key.split('.').map(Number);
    return { p: sc.pages[pi], s: si, b: bi };
  }
  // A bar's box on its page image (img px): barline to barline, and up and down as far as the
  // marks that belong to this staff go (accents, open hi-hats and crashes above it, kick stems
  // below), from the ink in the bar's columns. Between two staves the box ends in the middle of
  // the widest blank band of rows (the white between this line's marks and the next line's);
  // above the first staff and below the last it ends half a space past the last mark before a
  // blank band of 1.5 spaces. Never more than 6 spaces from the staff.
  I.pageF = p => p.F ??= I.classify(p.img.getContext('2d', { willReadFrequently: true }).getImageData(0, 0, p.img.width, p.img.height));
  I.barBox = function ({ p, s, b }) {
    const S = p.staves, st = S[s], k = p.img.k ?? 1, g = st.gap, F = I.pageF(p), Hp = F.h / k - 1;
    const x0 = st.bounds[b] - 2, x1 = st.bounds[Math.min(b + 1, st.bounds.length - 1)] + 2;
    const X0 = Math.max(0, Math.round(x0 * k)), X1 = Math.min(F.w - 1, Math.round(x1 * k));
    const ink = y => { const Y = Math.round(y * k); if (Y < 0 || Y >= F.h) return 0;
      let n = 0; for (let x = X0, o = Y * F.w; x <= X1; x++) n += (F.cls[o + x] & 9) ? 1 : 0; return n; };
    const blank = y => ink(y) <= 1;
    const MAX = 6 * g;
    // outward from the staff edge `from` (dir -1 up, +1 down) until `lim`
    const edge = (from, dir, lim) => {
      let last = from, run = 0;
      for (let y = from + dir; dir < 0 ? y >= lim : y <= lim; y += dir) {
        if (blank(y)) { if (++run >= 1.5 * g) break; } else { last = y; run = 0; }
      }
      const e = last + dir * 0.5 * g;
      return dir < 0 ? Math.max(lim, e) : Math.min(lim, e);
    };
    // between staff edges a (above) and c (below): the middle of the longest blank run, or the
    // emptiest row nearest the middle when nothing is blank
    const split = (a, c) => {
      let best = null, st0 = -1;
      for (let y = a + 1; y <= c; y++) {
        const bl = y < c && blank(y);
        if (bl && st0 < 0) st0 = y;
        if (!bl && st0 >= 0) { if (!best || y - st0 > best[1] - best[0]) best = [st0, y]; st0 = -1; }
      }
      if (best && best[1] - best[0] >= 2) return (best[0] + best[1] - 1) / 2;
      let m = (a + c) / 2, bi = Infinity;
      for (let y = a + 1; y < c; y++) { const v = ink(y) + Math.abs(y - (a + c) / 2) / g; if (v < bi) { bi = v; m = y; } }
      return m;
    };
    const near = (o, e) => o != null && Math.abs(o - e) <= 2 * MAX;   // the neighbour shares the band
    const pv = S[s - 1], nx = S[s + 1];
    let y0 = near(pv?.bottom, st.top) ? split(pv.bottom, st.top) : edge(st.top, -1, Math.max(0, st.top - MAX));
    let y1 = near(nx?.top, st.bottom) ? split(st.bottom, nx.top) : edge(st.bottom, 1, Math.min(Hp, st.bottom + MAX));
    y0 = Math.max(0, st.top - MAX, Math.min(y0, st.top - 1.5 * g));
    y1 = Math.min(Hp, st.bottom + MAX, Math.max(y1, st.bottom + 1.5 * g));
    return { x: x0 * k, y: y0 * k, w: (x1 - x0) * k, h: (y1 - y0) * k, g: g * k, first: b === 0 };
  }
  // Ink in a bar, per pixel of its area, leaving out staff lines and (first bar on a staff)
  // the clef and time signature.
  I.barInk = function (w) {
    const B = I.barBox(w), sx = B.first ? 6 * B.g : 0.5 * B.g, bw = Math.round(B.w - sx - 0.5 * B.g), bh = Math.round(B.h);
    if (bw < 4 || bh < 4) return 0;
    const c = mk(bw, bh), g = c.getContext('2d', { willReadFrequently: true });
    g.drawImage(w.p.img, B.x + sx, B.y, bw, bh, 0, 0, bw, bh);
    const F = I.classify(g.getImageData(0, 0, bw, bh));
    let n = 0;
    for (let y = 0; y < bh; y++) {
      let r = 0; for (let x = 0, o = y * bw; x < bw; x++) r += F.cls[o + x] & 1;
      if (r < 0.5 * bw) n += r;
    }
    return n / (bw * bh);
  }
  // Likely count-in: leading bars with under half a typical bar's ink (clicks or rests only).
  I.countIn = function () {
    const bars = [sc.firstKey?.bar, ...sc.events.map(e => e.bar)].filter(x => x != null);
    const ink = bars.map(n => { const w = I.where(n); return w ? I.barInk(w) : 0; });
    const med = [...ink].sort((a, b) => a - b)[ink.length >> 1];
    const lead = [];
    for (let i = 0; i < Math.min(4, bars.length) && ink[i] < 0.5 * med; i++) lead.push(bars[i]);
    return lead.length
      ? { bars: lead, ink: lead.map((_, i) => r3(ink[i] / med)), hint: `bars ${lead.join(', ')} look sparse (a count-in or rests?): look with sc.bars(${lead[0]}) before numbering` }
      : { bars: [], hint: `bar ${bars[0]} is not sparse; still look at it with sc.bars(${bars[0]}) before numbering` };
  }

  // ---- viewing --------------------------------------------------------------------------
  sc.hide = () => document.getElementById('sc-overlay')?.remove();
  // Draw score pages from page i down the viewport, as many as fit (at most n), each labelled
  // with its index and first-seen time, and with video bar numbers in red once
  // timeDownbeats has run. x0/x1 crop each page to that fraction of its width (to zoom in).
  // Repeats of earlier pages are skipped unless all is set. Then take one screenshot.
  sc.show = (i = 0, { n = 99, x0 = 0, x1 = 1, all = false } = {}) => {
    sc.hide();
    const list = sc.pages.filter(p => p.i >= i && (all || p.same == null || p.i === i));
    if (!list.length) return 'no pages';
    const vw = innerWidth, gap = 22, shown = [];
    const ov = Object.assign(document.createElement('div'), { id: 'sc-overlay' });
    Object.assign(ov.style, { position: 'fixed', inset: 0, background: '#fff', zIndex: 2147483647, overflow: 'hidden' });
    let y = 0;
    for (const p of list) {
      const sx = x0 * p.img.width, sw = (x1 - x0) * p.img.width, k = vw / sw;
      const c = mk(vw, Math.round(p.img.height * k) + gap), g = c.getContext('2d');
      if (shown.length >= n || (shown.length && y + c.height > innerHeight)) break;
      g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
      g.drawImage(p.img, sx, 0, sw, p.img.height, 0, gap, vw, c.height - gap);
      g.fillStyle = '#000'; g.font = 'bold 16px sans-serif';
      g.fillText(`page ${p.i}  t=${p.t.toFixed(2)}s${p.same != null ? `  (= page ${p.same})` : ''}`, 4, 16);
      g.fillStyle = '#d00'; g.font = 'bold 18px sans-serif';
      for (const e of sc.events) {   // video bar numbers at the start of each bar the cursor reached
        const [pi, si, bi] = e.key.split('.').map(Number);
        if (pi !== p.i) continue;
        const st = p.staves[si];
        g.fillText(String(e.bar), (st.bounds[bi] * p.img.k - sx) * k + 3, gap + (st.top - 1.2 * st.gap) * p.img.k * k);
      }
      Object.assign(c.style, { display: 'block', position: 'absolute', left: 0, top: y + 'px' });
      ov.appendChild(c); y += c.height; shown.push(p.i);
    }
    document.body.appendChild(ov);
    const rest = list.slice(shown.length);
    return { shown, next: rest.length ? rest[0].i : null };
  };
  // Video bars from..to, enlarged: perRow bars side by side in each row, rows down the pane
  // as many as fit, all at one scale (scale: pane px per video px; default fits perRow
  // typical bars across). Needs timeDownbeats. Then take one screenshot.
  sc.bars = (from, to = from + 3, { perRow = 2, scale } = {}) => {
    if (!sc.events.length) return 'no bar timing yet: run sc.timeDownbeats(), or use sc.zoom(page, {x0, x1, y0, y1})';
    sc.hide();
    const vw = innerWidth, gap = 20, ov = overlay(), shown = [];
    const ws = [];
    for (let m = from; m <= to; m++) { const w = I.where(m); if (w) ws.push(I.barBox(w).w); }
    ws.sort((a, b) => a - b);
    const k0 = scale ?? (ws.length ? (vw - 4 * (perRow - 1)) / (perRow * ws[ws.length >> 1]) : 1);
    let y = 0, n = from;
    while (n <= to) {
      const row = [], n0 = n;
      for (; n <= to && row.length < perRow; n++) { const w = I.where(n); if (w) row.push([n, w, I.barBox(w)]); }
      if (!row.length) continue;
      const bw = row.reduce((s, r) => s + r[2].w, 0), hh = Math.max(...row.map(r => r[2].h));
      const k = Math.min(k0, (vw - 4 * (row.length - 1)) / bw);
      const c = mk(vw, Math.round(hh * k) + gap), g = c.getContext('2d');
      if (shown.length && y + c.height > innerHeight) { n = n0; break; }
      g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
      let x = 0;
      for (const [bar, w, B] of row) {
        g.drawImage(w.p.img, B.x, B.y, B.w, B.h, x, gap, B.w * k, B.h * k);
        g.fillStyle = '#d00'; g.font = 'bold 16px sans-serif';
        g.fillText(`${bar}`, x + 3, 15);
        g.fillStyle = '#888'; g.font = '12px sans-serif';
        g.fillText(`page ${w.p.i}${w.p.same != null ? ` = ${w.p.same}` : ''}`, x + 40, 15);
        x += B.w * k + 4;
        shown.push(bar);
      }
      put(ov, c, y); y += c.height;
    }
    document.body.appendChild(ov);
    // the next bar to ask for: null only past the song's last bar
    const last = Math.max(sc.firstKey?.bar ?? -Infinity, ...sc.events.map(e => e.bar));
    return { shown, next: n <= last ? n : null };
  };
  // Part of page i (x0..x1, y0..y1 as fractions) scaled to the pane width. One screenshot.
  sc.zoom = (i, { x0 = 0, x1 = 0.5, y0 = 0, y1 = 1 } = {}) => {
    const p = sc.pages[i]; if (!p) return 'no page ' + i;
    sc.hide();
    const W0 = p.img.width, H0 = p.img.height, sw = (x1 - x0) * W0, sh = (y1 - y0) * H0, k = innerWidth / sw;
    const c = mk(innerWidth, Math.round(sh * k)), ov = overlay();
    const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
    g.drawImage(p.img, x0 * W0, y0 * H0, sw, sh, 0, 0, c.width, c.height);
    put(ov, c, 0); document.body.appendChild(ov);
    return { page: i, shown: { x0, x1, y0, y1 } };
  };
  const overlay = () => {
    const ov = Object.assign(document.createElement('div'), { id: 'sc-overlay' });
    Object.assign(ov.style, { position: 'fixed', inset: 0, background: '#fff', zIndex: 2147483647, overflow: 'hidden' });
    return ov;
  };
  const put = (ov, c, y) => { Object.assign(c.style, { display: 'block', position: 'absolute', left: 0, top: y + 'px' }); ov.appendChild(c); };

  sc.index = I.index;
  sc._ = I;
  // keep this code in youtube.com's storage, so the short line from tools/sc-load.mjs loads it
  // next time (the hash matches the one sc-load.mjs works out from the file)
  sc.version = fnv(String(scInit));
  try { localStorage.setItem('scCapture', JSON.stringify({ h: sc.version, s: `(${scInit})()` })); } catch {}
  return `sc ${sc.version} ready: await sc.setup()`;
})();
