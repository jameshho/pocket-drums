// Bonbon, the coach: a round pink pig (she/her). One traced picture (images/coach/bonbon.svg:
// #body, everything but the eyes, and #eyes) and the moods drawn on top of it in code: a
// face (eyes, brows, mouth), arms raised in place of the traced ones, drumsticks, and a
// little sign beside her (Zz, a note, a sweat drop). Same brown line and pinks as the trace.
//
//   bonbonSVG(mood, { full })  → an inline <svg> string; CSS in app.css ("Bonbon") animates it.
//
// Moods: hello, cheer, lets-try, tough, sleepy, listening, think. The coach's older names
// (smile, encourage) still work. The art uses the body's own coordinates: 1009 × 1296.

import { store } from './store.js';

export const COACH_NAME = 'Bonbon';

/** The first words Bonbon ever says (onboarding or the song coach) start with who she is: once per device. */
export function hello(text) {
  if (store.get('coachMet')) return text;
  store.set('coachMet', true);
  return `Hi, I’m ${COACH_NAME}, your drum coach! ${text}`;
}

const SRC = 'images/coach/bonbon.svg';
const LINE = '#873D22', BODY = '#FCD6D2', MID = '#FDB4B0', CHEEK = '#FA918F', WOOD = '#FBE2B6', DROP = '#BFE3F5';
const W = 1009;

export const MOODS = ['hello', 'cheer', 'lets-try', 'tough', 'sleepy', 'listening', 'think'];
const ALIAS = { smile: 'hello', encourage: 'lets-try', worried: 'tough', park: 'sleepy', listen: 'listening' };
export const moodOf = (m) => (MOODS.includes(m) ? m : ALIAS[m] || 'hello');

// ---------- Geometry ----------

const add = (a, b) => [a[0] + b[0], a[1] + b[1]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1]];
const mul = (a, k) => [a[0] * k, a[1] * k];
const norm = (a) => { const l = Math.hypot(a[0], a[1]) || 1; return [a[0] / l, a[1] / l]; };
const pt = (p) => `${Math.round(p[0])} ${Math.round(p[1])}`;

// The right side of the body where the traced arm sits: the end of the head's line (T) to the
// body's outline below the arm (U). Arms are drawn on the right and mirrored for the left.
const T = [870, 566], C1 = [896, 612], C2 = [913, 700], U = [914, 766];
const bez = (t) => {
  const s = 1 - t;
  return [0, 1].map((k) => s * s * s * T[k] + 3 * s * s * t * C1[k] + 3 * s * t * t * C2[k] + t * t * t * U[k]);
};
/** The edge from t0 to t1 as a path (sampled: short and smooth enough at this size). */
const edge = (t0, t1) => {
  let d = `M${pt(bez(t0))}`;
  for (let i = 1; i <= 8; i++) d += ` L${pt(bez(t0 + ((t1 - t0) * i) / 8))}`;
  return d;
};
const A0 = 0.16, B0 = 0.66; // where a raised arm meets the body
const MIRROR = `translate(${W} 0) scale(-1 1)`;

/** A raised arm on the right side, its hand at H (radius r), maybe holding a stick. */
function arm(H, { stick = null, r = 54 } = {}) {
  const A = bez(A0), B = bez(B0), M = mul(add(A, B), 0.5);
  const d = norm(sub(H, M)), n = [d[1], -d[0]]; // n points towards A's side
  const P1 = add(H, mul(n, r)), P2 = sub(H, mul(n, r));
  const q1 = add(mul(add(A, P1), 0.5), mul(n, 10)), q2 = add(mul(add(B, P2), 0.5), mul(n, -6));
  const outline = `M${pt(A)} Q${pt(q1)} ${pt(P1)} A${r} ${r} 0 0 1 ${pt(P2)} Q${pt(q2)} ${pt(B)}`;
  const fill = `${outline} L${pt(add(B, [-60, 0]))} L${pt(add(A, [-60, 0]))} Z`;
  let s = '';
  if (stick) {
    const u = norm(stick), tail = sub(H, mul(u, 70)), tip = add(H, mul(u, 260));
    s = `<g class="bb-stick"><path d="M${pt(tail)} L${pt(tip)}" stroke="${LINE}" stroke-width="40" stroke-linecap="round"/>
      <path d="M${pt(tail)} L${pt(tip)}" stroke="${WOOD}" stroke-width="20" stroke-linecap="round"/>
      <circle cx="${Math.round(tip[0])}" cy="${Math.round(tip[1])}" r="27" fill="${LINE}"/><circle cx="${Math.round(tip[0])}" cy="${Math.round(tip[1])}" r="16" fill="${WOOD}"/></g>`;
  }
  return `${s}<path d="${fill}" fill="${BODY}"/>
    <path d="${edge(0, A0)}" class="bb-ln"/><path d="${edge(B0, 1)}" class="bb-ln"/>
    <path d="${outline}" class="bb-ln" fill="none"/>`;
}

/** Hides the traced arm on the right (white shows, black hides), then patches the body inside. */
const MASK_R = `M${pt(bez(0))} ${[1, 2, 3, 4, 5, 6, 7, 8].map((i) => `L${pt(bez(i / 8))}`).join(' ')} L${U[0]} 772 L1040 772 L1040 540 L860 540 Z`;
const PATCH_R = `M${pt(bez(0.04))} ${[2, 3, 4, 5, 6, 7].map((i) => `L${pt(bez(i / 8))}`).join(' ')} L${pt(add(bez(0.9), [-70, 0]))} L${pt(add(bez(0.04), [-50, 0]))} Z`;
const masks = () => `<defs>
  <mask id="bb-m-r" maskUnits="userSpaceOnUse" x="-200" y="-200" width="1400" height="1700"><rect x="-200" y="-200" width="1400" height="1700" fill="#fff"/><path d="${MASK_R}" fill="#000"/></mask>
  <mask id="bb-m-l" maskUnits="userSpaceOnUse" x="-200" y="-200" width="1400" height="1700"><rect x="-200" y="-200" width="1400" height="1700" fill="#fff"/><path d="${MASK_R}" fill="#000" transform="${MIRROR}"/></mask>
  <mask id="bb-m-lr" maskUnits="userSpaceOnUse" x="-200" y="-200" width="1400" height="1700"><rect x="-200" y="-200" width="1400" height="1700" fill="#fff"/><path d="${MASK_R}" fill="#000"/><path d="${MASK_R}" fill="#000" transform="${MIRROR}"/></mask>
</defs>`;

// ---------- The face ----------

const EYE_L = [366, 322], EYE_R = [642, 322];
const eyes = (dy = 0, dx = 0) => `<g class="bb-eyes"><use href="${SRC}#eyes" transform="translate(${dx} ${dy})"/></g>`;
const happyEyes = () => [EYE_L, EYE_R].map(([x, y]) => `<path d="M${x - 30} ${y + 12} Q${x} ${y - 30} ${x + 30} ${y + 12}" class="bb-ln" fill="none"/>`).join('');
const shutEyes = () => [EYE_L, EYE_R].map(([x, y]) => `<path d="M${x - 30} ${y - 4} Q${x} ${y + 26} ${x + 30} ${y - 4}" class="bb-ln" fill="none"/>`).join('');
const worriedBrows = () => `<path d="M${EYE_L[0] - 34} ${EYE_L[1] - 34} L${EYE_L[0] + 26} ${EYE_L[1] - 58}" class="bb-ln"/>
  <path d="M${EYE_R[0] + 34} ${EYE_R[1] - 34} L${EYE_R[0] - 26} ${EYE_R[1] - 58}" class="bb-ln"/>`;
// Bonbon has no mouth: her eyes, brows and the signs beside her carry the mood.

// ---------- Signs beside her ----------

const zz = () => `<g class="bb-zz" fill="none" stroke="${LINE}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round">
  <path d="M900 352 h50 l-50 54 h50"/><path d="M960 238 h66 l-66 74 h66"/></g>`;
const note = () => `<g class="bb-note" fill="${LINE}"><ellipse cx="944" cy="404" rx="34" ry="26" transform="rotate(-22 944 404)"/>
  <path d="M966 398 V250 q38 18 46 62" stroke="${LINE}" stroke-width="16" stroke-linecap="round" stroke-linejoin="round" fill="none"/></g>`;
const sweat = () => `<g class="bb-sweat"><path transform="translate(-34 14)" d="M846 196 C818 238 812 262 828 280 C842 296 868 292 876 272 C884 252 870 228 846 196 Z" fill="${DROP}" stroke="${LINE}" stroke-width="12" stroke-linejoin="round"/></g>`;
const dots = () => `<g class="bb-dots" fill="${LINE}"><circle cx="912" cy="380" r="16"/><circle cx="952" cy="320" r="21"/><circle cx="986" cy="246" r="26"/></g>`;
const sparkle = (x, y, s = 1) => `<path d="M${x} ${y - 40 * s} Q${x + 6 * s} ${y - 6 * s} ${x + 40 * s} ${y} Q${x + 6 * s} ${y + 6 * s} ${x} ${y + 40 * s} Q${x - 6 * s} ${y + 6 * s} ${x - 40 * s} ${y} Q${x - 6 * s} ${y - 6 * s} ${x} ${y - 40 * s} Z" fill="#F3C24E" stroke="${LINE}" stroke-width="10" stroke-linejoin="round"/>`;

/** A sign drawn larger around (x, y), so it still reads at avatar size. */
const big = (g, x, y, k = 1.4) => `<g transform="translate(${x} ${y}) scale(${k}) translate(${-x} ${-y})">${g}</g>`;

// ---------- The moods ----------

/** Each mood: which traced arms to hide ('r', 'l', 'lr'), the arms raised instead, the face, the extras. */
function parts(mood) {
  switch (mood) {
    case 'cheer': return {
      hide: 'lr',
      arms: `<g class="bb-arm-r">${arm([958, 468], { stick: [0.1, -1] })}</g><g class="bb-arm-l" transform="${MIRROR}">${arm([958, 468], { stick: [0.1, -1] })}</g>`,
      face: `${happyEyes()}`,
      extra: `<g class="bb-spark">${sparkle(150, 250, 0.9)}${sparkle(880, 190, 0.7)}</g>`,
    };
    case 'lets-try': return {
      hide: 'r',
      arms: `<g class="bb-arm-r">${arm([1000, 520], { stick: [0.08, -1] })}</g>`,
      face: `${eyes()}`,
      extra: '',
    };
    case 'tough': return { hide: '', arms: '', face: `${worriedBrows()}${eyes(4)}`, extra: big(sweat(), 812, 250) };
    case 'sleepy': return { hide: '', arms: '', face: `${shutEyes()}`, extra: big(zz(), 960, 330) };
    case 'listening': return { hide: '', arms: '', face: `${eyes(-12, 4)}`, extra: big(note(), 970, 340) };
    case 'think': return { hide: '', arms: '', face: `${eyes(-12, -6)}`, extra: big(dots(), 950, 330) };
    default: return { // hello: a wave
      hide: 'r',
      arms: `<g class="bb-arm-r bb-wave">${arm([1000, 470])}</g>`,
      face: `${eyes()}`,
      extra: '',
    };
  }
}

/** Bonbon in a mood, as an inline SVG. full: her whole body; otherwise head and arms (for an avatar). */
export function bonbonSVG(mood = 'hello', { full = false, cls = '' } = {}) {
  const m = moodOf(mood);
  const p = parts(m);
  const box = full ? '-60 -60 1130 1380' : '-40 -40 1090 1090';
  const body = `<use href="${SRC}#body"${p.hide ? ` mask="url(#bb-m-${p.hide})"` : ''}/>`;
  const patch = (p.hide.includes('r') ? `<path d="${PATCH_R}" fill="${BODY}"/>` : '') + (p.hide.includes('l') ? `<path d="${PATCH_R}" fill="${BODY}" transform="${MIRROR}"/>` : '');
  return `<svg class="bb bb-${m}${cls ? ` ${cls}` : ''}" viewBox="${box}" aria-hidden="true" focusable="false">${p.hide ? masks() : ''}<g class="bb-all">${body}${patch}${p.arms}<g class="bb-face">${p.face}</g>${p.extra}</g></svg>`;
}
