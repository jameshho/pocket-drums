// A little snow (Settings, "Snow"): a few slow flakes behind the page, and a low drift
// that settles along the top of the practice controls. It never takes a tap, stays behind
// the notes, and rests while the page is hidden or the snow is off.

const FPS = 30;
const STEP = 4; // px between the drift's columns
const START = 0.6; // how much of its full height the drift has at first

/** The drift's shape, 0..1: low mounds of different widths, so the line looks settled, not drawn. */
const mound = (x) => 0.6 + 0.2 * Math.sin(x * 0.011 + 1) + 0.13 * Math.sin(x * 0.029 + 2.4) + 0.07 * Math.sin(x * 0.071);

const fit = (canvas, w, h) => {
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) {
    canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr);
  }
  const ctx = canvas.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  ctx.clearRect(0, 0, w, h);
  return ctx;
};

export class Snow {
  /** flakes: the canvas they fall in. drift: the canvas along the bottom (optional). quiet(): no falling flakes just now. */
  constructor({ flakes, drift = null, quiet = () => false }) {
    Object.assign(this, { flakes, drift, quiet });
    this.list = [];
    this.pile = null; // px of snow per column
    this.on = false;
    this.last = 0;
    this.still = matchMedia('(prefers-reduced-motion: reduce)');
    this._tick = this._tick.bind(this);
  }

  set(on) {
    this.flakes.hidden = !on;
    if (this.drift) this.drift.hidden = !on;
    if (on === this.on) return;
    this.on = on;
    if (on) requestAnimationFrame(this._tick);
  }

  _tick(now) {
    if (!this.on) return;
    requestAnimationFrame(this._tick);
    if (now - this.last < 1000 / FPS - 2) return;
    const dt = Math.min(0.1, (now - this.last) / 1000);
    this.last = now;
    const w = this.flakes.clientWidth, h = this.flakes.clientHeight;
    if (!w || !h) return; // its screen isn't showing
    this.color = document.documentElement.classList.contains('light') ? '#9fb4cc' : '#ffffff';
    if (this.drift) this._pile(w);
    this._fall(w, h, dt);
  }

  _new(w, h, anywhere) {
    const near = Math.random(); // nearer flakes are bigger, brighter and quicker
    return { x: Math.random() * w, y: anywhere ? Math.random() * h : -4, r: 0.8 + near * 1.3, v: 14 + near * 16, a: 0.16 + near * 0.26, p: Math.random() * 6.3, s: 4 + Math.random() * 8 };
  }

  _fall(w, h, dt) {
    const quiet = this.quiet() || this.still.matches;
    if (quiet && !this.list.length) { if (!this.clear) { fit(this.flakes, w, h); this.clear = true; } return; }
    this.clear = false;
    if (quiet) this.list = [];
    const want = quiet ? 0 : Math.max(10, Math.min(26, Math.round(w / 45)));
    const first = !this.list.length;
    while (this.list.length < want) this.list.push(this._new(w, h, first));
    this.list.length = want;
    const ctx = fit(this.flakes, w, h);
    ctx.fillStyle = this.color;
    this.list.forEach((f, i) => {
      f.y += f.v * dt; f.p += dt * 0.7;
      const x = f.x + Math.sin(f.p) * f.s;
      if (f.y > h - (this.pile?.[Math.round(x / STEP)] || 0)) {
        this._land(x, f.r);
        this.list[i] = this._new(w, h, false);
        return;
      }
      if (x > w + 6) return void (this.list[i] = this._new(w, h, false));
      ctx.globalAlpha = f.a;
      ctx.beginPath(); ctx.arc(x, f.y, f.r, 0, Math.PI * 2); ctx.fill();
    });
    ctx.globalAlpha = 1;
  }

  /** A flake settles: a low bump, up to the drift's full height there. */
  _land(x, r) {
    if (!this.pile) return;
    const c = Math.round(x / STEP);
    for (let i = Math.max(0, c - 5); i <= Math.min(this.pile.length - 1, c + 5); i++) {
      this.pile[i] = Math.min(this.full * mound(i * STEP), this.pile[i] + r * 0.5 * Math.cos(((i - c) / 6) * (Math.PI / 2)));
    }
    this.dirty = true;
  }

  _pile(w) {
    const h = this.drift.clientHeight, n = Math.ceil(w / STEP) + 1;
    if (!h) return;
    const full = h - 2;
    if (!this.pile || this.pile.length !== n || this.full !== full) {
      const old = this.pile, k = old ? full / this.full : 0;
      this.full = full;
      this.pile = Array.from({ length: n }, (_, i) => (old && i < old.length ? old[i] * k : full * START * mound(i * STEP)));
      this.dirty = true;
    }
    if (!this.dirty && this.drawn === this.color) return;
    this.dirty = false; this.drawn = this.color;
    const ctx = fit(this.drift, w, h), top = (i) => h - this.pile[Math.min(n - 1, i)];
    ctx.beginPath();
    ctx.moveTo(0, h); ctx.lineTo(0, top(0));
    for (let i = 1; i < n; i++) ctx.quadraticCurveTo((i - 1) * STEP, top(i - 1), (i - 0.5) * STEP, (top(i - 1) + top(i)) / 2);
    ctx.lineTo(w, top(n - 1)); ctx.lineTo(w, h); ctx.closePath();
    const g = ctx.createLinearGradient(0, 0, 0, h);
    const light = this.color !== '#ffffff';
    g.addColorStop(0, light ? '#dbe6f2' : '#f4f8fc'); g.addColorStop(1, light ? '#a9bdd4' : '#b4c3d4');
    ctx.fillStyle = g; ctx.fill();
  }
}
