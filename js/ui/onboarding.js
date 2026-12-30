// First run (docs/onboarding.md). The coach welcomes the player, shows a quick overview
// of the app (one picture card per feature), then asks what they want to do:
//
//   Try it       a guided Drum Hero demo: the coach calls each drum as it reaches the
//                line, then the basic beat, then a real song at 75 %, then "Want to
//                learn properly?" (yes: the Learn path; not now: Home)
//   Learn drums  level → what you'll play on → where to start (course, songs, Drum Hero)
//   Look around  straight to Home
//
// On a phone the welcome, the tour and the choice are screens of their own (ui/phone.js):
// play a pattern, play a song, take a lesson, or look around.
//
// Stored: onboarded, path (try / pattern / song / learn / skip), level, input (kit / keys / none), goal, toured.
// Settings has Run setup again and Show the tour again.

import { store } from './store.js';
import { coach } from './coach.js';
import { onPhone } from './phone.js';
import { KEY_LANES, LANE_NAME, LANE_SOUND } from '../input/midi-kit.js';

const KEY_OF = Object.fromEntries(Object.entries(KEY_LANES).map(([code, lane]) => [lane, code.replace(/^Key/, '')]));
const NAME = { ...LANE_NAME, hihat: 'hi-hat', kick: 'kick', snare: 'snare' };
const nameOf = (lane) => String(NAME[lane] || lane).toLowerCase();
const esc = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
const hasKeyboard = () => matchMedia('(hover: hover) and (pointer: fine)').matches;

export const LEVEL_NAMES = { beginner: 'Beginner', elementary: 'Elementary', intermediate: 'Intermediate+' };

/** The overview: one card per feature. Pictures live in images/onboarding/<id>.png. */
const CARDS = [
  { id: 'course', title: 'Course', text: 'The course goes from your first beat to full songs, a few minutes a lesson. I’ll keep track of where you are.' },
  { id: 'songs', title: 'Songs', text: 'Real songs, written out bar by bar. Each one is split into 4-bar lessons, then the whole song.' },
  { id: 'drum-hero', title: 'Drum Hero', text: 'Notes fall, you hit them as they land. Perfect, Good or Miss, and a streak to chase.' },
  { id: 'play-with-song', title: 'Play with song', text: 'Play along with the real recording. Slow it down, loop a part, and the score follows.' },
  { id: 'scoring', title: 'Scoring', text: 'With an electronic kit or your computer keyboard, I’ll tell you if you’re early or late on every note. If it ever feels off, nudge it with the ±.' },
];

/** Try it: one drum at a time, kick first, then all three, then the beat with eighth-note hi-hats. */
const DEMO = {
  format: 1, id: 'try-it', title: 'Try it', difficulty: 1, style: 'Rock',
  description: 'The coach calls each drum as it reaches the line.',
  tempo: { bpm: 72, unit: 'q' }, timeSignature: '4/4',
  measures: [
    { hands: ['4 r', '4 r', '4 r', '4 r'], feet: ['4 k', '4 r', '4 k', '4 r'], label: 'Kick' },
    { hands: ['4 r', '4 s', '4 r', '4 s'], feet: ['4 k', '4 r', '4 k', '4 r'], label: 'Snare' },
    { hands: ['4 hh', '4 hh', '4 hh', '4 hh'], label: 'Hi-hat' },
    { hands: ['4 hh', '4 hh s', '4 hh', '4 hh s'], feet: ['4 k', '4 r', '4 k', '4 r'], label: 'All three' },
    { hands: ['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh'], feet: ['4 k', '4 r', '4 k', '4 r'], label: 'Rock beat' },
    { hands: ['8 hh', '8 hh', '8 hh s', '8 hh', '8 hh', '8 hh', '8 hh s', '8 hh'], feet: ['4 k', '4 r', '4 k', '4 r'] },
  ],
};
// The called notes: [bar, lane]. Each is the first note of that drum in its bar.
const CALLS = [[0, 'kick'], [1, 'snare'], [2, 'hihat']];

export class Onboarding {
  /**
   * d: { repo, ekit, engine, transport, sync, kitReady, play, lanes, navigate(hash),
   *      makeEntry(json), redraw(), phone }
   */
  constructor(d) {
    this.d = d;
    this.c = coach();
    this.demo = null;
  }

  get input() {
    const m = this.d.ekit.midi;
    return m?.hasMidi ? 'kit' : m?.keys ? 'keys' : 'none';
  }

  /** Opens the welcome the first time the app opens. Players from before onboarding skip it. */
  maybeStart() {
    if (store.get('onboarded')) return false;
    if (store.get('lastPattern') || Object.keys(store.get('practiced') || {}).length) {
      store.set('onboarded', true);
      return false;
    }
    if (!/^#?\/?$/.test(location.hash.replace(/^#\/(home)?$/, ''))) return false; // a shared link: let it open
    this.start();
    return true;
  }

  async start() {
    if (onPhone()) return this.startPhone();
    const v = await this.c.say({
      place: 'center', mood: 'smile',
      html: '<b>Welcome to Pocket.</b> Learn to play drums along with real songs, one groove at a time. Here’s a quick look at what’s inside.',
      buttons: [{ label: 'Show me', value: 'next', primary: true }],
      skip: 'Skip setup',
    });
    if (v === 'cancel') return;
    if (v === 'skip') return this.finish({ path: 'skip' });
    const t = await this.tour({ then: true });
    if (t === 'cancel') return;
    return this.choose();
  }

  // ---------------- On a phone ----------------

  async startPhone() {
    const { phone } = this.d;
    const v = await phone.welcome();
    if (v === 'cancel') return;
    if (v === 'go' && (await this.tour({ then: true })) === 'cancel') return;
    return this.choosePhone();
  }

  async choosePhone() {
    const { phone, navigate } = this.d;
    const v = await phone.choose();
    if (v === 'cancel') return;
    if (v === 'pattern' || v === 'song') {
      this.finish({ path: v });
      phone.close();
      return navigate(v === 'song' ? '#/songs' : '#/sets');
    }
    if (v === 'lesson') {
      const level = await phone.level();
      if (level === 'cancel') return;
      if (level === 'back') return this.choosePhone();
      this.finish({ path: 'learn', level, goal: 'course' });
      phone.close();
      return this.goTo('course', level);
    }
    phone.close();
    return this.finish({ path: 'skip' });
  }

  /** The overview cards. Resolves 'done', 'skip' or 'cancel'. */
  async tour({ then = false } = {}) {
    if (onPhone()) {
      const v = await this.d.phone.tour({ then });
      if (v === 'cancel') return v;
      store.set('toured', true);
      if (!then) this.d.phone.close();
      return 'done';
    }
    for (let i = 0; i < CARDS.length; i++) {
      const k = CARDS[i];
      const v = await this.c.say({
        place: 'center', mood: i === 2 ? 'cheer' : 'smile',
        picture: { src: `images/onboarding/${k.id}.png`, alt: `${k.title} in Pocket`, caption: k.title },
        html: `<b>${esc(k.title)}.</b> ${esc(k.text)}`,
        dots: [i, CARDS.length],
        buttons: [...(i ? [{ label: 'Back', value: 'back' }] : []), { label: i === CARDS.length - 1 ? (then ? 'Got it' : 'Done') : 'Next', value: 'next', primary: true }],
        skip: 'Skip tour',
      });
      if (v === 'cancel') return 'cancel';
      if (v === 'back') { i -= 2; continue; }
      if (v === 'skip') break;
    }
    store.set('toured', true);
    if (!then) this.c.hide();
    return 'done';
  }

  /** "What do you want to do?" after the overview. */
  async choose() {
    const v = await this.c.say({
      place: 'center', mood: 'think',
      text: 'That’s Pocket. What do you want to do?',
      extra: choices([
        ['try', 'Try it', 'Two minutes in Drum Hero. I’ll call out each drum.'],
        ['learn', 'Learn drums', 'Find where to start, set up what you play on, and go.'],
        ['skip', 'Look around', 'Straight to Home. You can run this again from Settings.'],
      ]),
      buttons: [],
    });
    if (v === 'cancel') return;
    if (v === 'try') return this.tryIt();
    if (v === 'learn') return this.learn();
    return this.finish({ path: 'skip' });
  }

  // ---------------- Learn drums ----------------

  async learn() {
    store.set('path', 'learn');
    const lv = await this.c.say({
      place: 'center', mood: 'think',
      text: 'How much have you played? This just picks where to start; you can go anywhere.',
      extra: choices([
        ['beginner', 'Never played', 'Start from the first beat.'],
        ['elementary', 'A little', 'I know a basic rock beat.'],
        ['intermediate', 'I play songs', 'In a band, or along with music.'],
        ['unsure', 'Not sure', 'Start at the beginning; it goes quickly if it’s easy.'],
      ]),
      buttons: [], skip: 'Skip setup',
    });
    if (lv === 'cancel') return;
    if (lv === 'skip') return this.finish({ path: 'learn' });
    const level = lv === 'unsure' ? 'beginner' : lv;
    store.set('level', level);

    const input = await this.askInput();
    if (input === 'cancel') return;

    if (!store.get('toured')) {
      const t = await this.tour({ then: true });
      if (t === 'cancel') return;
    }

    const g = await this.c.say({
      place: 'center', mood: 'smile',
      text: 'Where do you want to start?',
      extra: choices([
        ['course', 'Follow the course', level === 'beginner' ? 'Lesson 1: one beat, slow, with a count-in.' : 'At the chapter for your level.'],
        ['song', 'Learn a song I pick', 'I’ll split it into small steps and take you through them.'],
        ['fun', 'Just have fun', 'Drum Hero, easiest songs first.'],
      ]),
      buttons: [],
    });
    if (g === 'cancel') return;
    this.finish({ path: 'learn', level, input, goal: g });
    return this.goTo(g, level);
  }

  /** "What will you play on?" Resolves 'kit', 'keys', 'none' or 'cancel'. */
  async askInput() {
    const { ekit } = this.d;
    for (;;) {
      const v = await this.c.say({
        place: 'center', mood: 'think',
        text: 'What will you play on?',
        extra: choices([
          ...(ekit.supported ? [['kit', 'Electronic kit', 'Plugged in over USB or Bluetooth MIDI.']] : []),
          ...(hasKeyboard() ? [['keys', 'Computer keyboard', 'Your home row becomes the kit.']] : []),
          ['none', 'Acoustic kit, practice pad or nothing yet', 'Play along and tell the app how it went.'],
        ]) + (ekit.supported ? '' : '<p class="cb-note">An electronic kit needs Chrome or Edge.</p>'),
        buttons: [],
      });
      if (v === 'cancel') return 'cancel';
      let r;
      if (v === 'kit') r = await this.setupKit();
      else if (v === 'keys') r = await this.setupKeys();
      else r = await this.setupNone();
      if (r === 'again') continue;
      if (r === 'cancel') return 'cancel';
      store.set('input', r);
      return r;
    }
  }

  async setupKit() {
    const m = this.d.ekit.midi;
    this.c.say({ place: 'center', mood: 'think', text: 'Looking for your kit…', buttons: [] });
    try { await m.connect(); } catch {}
    for (let i = 0; i < 20 && !m.hasMidi; i++) await wait(150);
    if (!m.hasMidi) {
      const v = await this.c.say({
        place: 'center', mood: 'encourage',
        text: 'No kit yet. Check it’s plugged in and switched on, then look again. Or use the keyboard for now.',
        buttons: [{ label: 'Back', value: 'back' }, ...(hasKeyboard() ? [{ label: 'Use the keyboard', value: 'keys' }] : []), { label: 'Look again', value: 'again', primary: true }],
      });
      if (v === 'cancel') return 'cancel';
      if (v === 'again') return this.setupKit();
      if (v === 'keys') return this.setupKeys();
      return 'again';
    }
    // The pad check: each drum lights up when it's heard.
    const lanes = ['crash', 'hihat', 'snare', 'tom1', 'tom2', 'floor', 'ride', 'kick'];
    const heard = new Set();
    const keysHTML = () => `<div class="cb-keys">${lanes.map((l) => `<kbd class="${heard.has(l) ? 'lit' : ''}">${esc(LANE_NAME[l] || l)}</kbd>`).join('')}</div>`;
    const on = (e) => {
      const l = e.detail.lane;
      if (!l || heard.has(l)) return;
      heard.add(l);
      this.c.el.querySelector('.cb-extra').innerHTML = keysHTML();
    };
    m.addEventListener('hit', on);
    const v = await this.c.say({
      place: 'center', mood: 'smile',
      text: `Found your ${m.names.filter((n) => n !== 'Keyboard').join(', ') || 'kit'}. Let’s check the pads: hit each drum once.`,
      extra: keysHTML(),
      buttons: [{ label: 'Done', value: 'next', primary: true }],
    });
    m.removeEventListener('hit', on);
    if (v === 'cancel') return 'cancel';
    return 'kit';
  }

  async setupKeys() {
    const { ekit, kitReady } = this.d;
    const m = ekit.midi;
    if (!m.keys) m.setKeys(true);
    await kitReady;
    m.coachListening = true;
    const order = ['hihat', 'crash', 'snare', 'tom1', 'tom2', 'floor', 'ride', 'kick'];
    const map = `<div class="cb-keys">${order.map((l) => `<kbd data-l="${l}">${KEY_OF[l]} <small>${esc(nameOf(l))}</small></kbd>`).join('')}</div>`;
    let done = false;
    const on = (e) => {
      const l = e.detail.lane;
      if (!l || done) return;
      this.c.el.querySelectorAll('.cb-keys kbd').forEach((k) => k.classList.toggle('lit', k.dataset.l === l));
      if (l === 'snare') {
        done = true;
        this.c.update({ text: 'That’s it! You just played the snare.', mood: 'cheer' });
        setTimeout(() => this.c.pending && this.c._done('next'), 1100);
      } else this.c.update({ text: `That’s the ${nameOf(l)}. The snare is D.`, mood: 'encourage' });
    };
    m.addEventListener('hit', on);
    const v = await this.c.say({
      place: 'center', mood: 'smile',
      text: 'Your home row is the kit. Try it: hit D for the snare.',
      extra: map,
      buttons: [{ label: 'Skip this', value: 'next' }],
      keepFocus: true,
    });
    m.removeEventListener('hit', on);
    m.coachListening = false;
    if (v === 'cancel') return 'cancel';
    return 'keys';
  }

  async setupNone() {
    const v = await this.c.say({
      place: 'center', mood: 'smile',
      text: 'No kit needed. Play along, and tell the app how it went after each run.',
      buttons: [{ label: 'Back', value: 'back' }, { label: 'Next', value: 'next', primary: true }],
    });
    if (v === 'cancel') return 'cancel';
    return v === 'back' ? 'again' : 'none';
  }

  /** The place the answers lead: the course at their level, the songs, or Drum Hero. */
  async goTo(goal, level) {
    const { navigate, repo } = this.d;
    let line;
    if (goal === 'course') {
      const id = level === 'intermediate' ? 'sixteenths' : level === 'elementary' ? 'first-fills' : repo.chapters[0]?.id;
      const ch = repo.chapters.find((c) => c.id === id) || repo.chapters[0];
      navigate(`#/c/${encodeURIComponent(ch.id)}`);
      line = level === 'beginner' ? 'Start with lesson 1: one beat, slow, with a count-in. Five minutes.'
        : `Start here: ${ch.title}. The chapters before it stay open if you want a refresher.`;
    } else if (goal === 'song') {
      navigate('#/play');
      line = `Pick a song${level === 'beginner' ? ' with one or two stars' : ''}, then press “Learn it with the coach”. I’ll take you through it a piece at a time.`;
    } else {
      navigate('#/play');
      line = 'Drum Hero: pick a song, easiest first. Start at 75 % if it’s new.';
    }
    await wait(250);
    await this.c.say({ mood: 'cheer', text: line, buttons: [{ label: 'Got it', value: 'next', primary: true }] });
    this.c.hide();
  }

  finish(o = {}) {
    const keep = { onboarded: true, ...o };
    for (const [k, v] of Object.entries(keep)) if (v != null) store.set(k, v);
    if (o.path === 'skip' || o.path === 'try') this.c.hide();
  }

  // ---------------- Try it: guided Drum Hero ----------------

  async tryIt() {
    const { ekit, kitReady, navigate, makeEntry } = this.d;
    const m = ekit.midi;
    if (!m.hasMidi && !m.keys && hasKeyboard()) m.setKeys(true); // the keyboard always works
    store.set('path', 'try');
    this.c.say({ place: 'center', mood: 'smile', text: 'Getting the drums ready…', buttons: [] });
    await kitReady;
    this.entry ||= makeEntry(DEMO);
    this.demo = new Demo(this, this.entry);
    this.d.play.guide = this.demo;
    this.c.hide();
    navigate(`#/play/${DEMO.id}`);
  }

  /** The demo ended: "Want to learn properly?" */
  async afterDemo() {
    const v = await this.c.say({
      mood: 'cheer', text: 'That’s Drum Hero. Want to learn properly? I’ll find where to start.',
      buttons: [{ label: 'Not now', value: 'no' }, { label: 'Yes, let’s go', value: 'yes', primary: true }],
    });
    if (v === 'cancel') return;
    this.demo?.detach();
    this.d.play.guide = null;
    this.demo = null;
    if (v === 'yes') {
      this.d.navigate('#/');
      await wait(200);
      return this.learn();
    }
    this.finish({ path: 'try' });
    this.d.navigate('#/');
  }
}

/** Choices as stacked buttons, each with a line under it. */
function choices(list) {
  return `<div class="cb-choices">${list.map(([v, t, d]) => `<button data-v="${esc(v)}"><b>${esc(t)}</b>${d ? `<small>${esc(d)}</small>` : ''}</button>`).join('')}</div>`;
}

/**
 * The guided run Drum Hero hands its hooks to (play.guide). Phase 'calls': the demo
 * pattern, freezing at each called note until the right hit (or, with nothing to play
 * on, 3 s and the app plays it). Phase 'song': the easiest song at 75 %, then results.
 */
class Demo {
  constructor(ob, entry) {
    this.ob = ob;
    this.d = ob.d;
    this.entry = entry;
    this.phase = 'calls';
    this.holding = null;
    this.ci = 0;
    this.input = ob.input;
    const m = entry.model;
    this.calls = CALLS.map(([bar, lane]) => {
      const ms = m.measures[bar];
      const lanes = this.d.ekit.judge;
      const e = m.events.filter((x) => x.tick >= ms.startTick && x.tick < ms.startTick + ms.ticks && lanes._lane(x.code) === lane).sort((a, b) => a.tick - b.tick)[0];
      return e ? { tick: e.tick, lane } : null;
    }).filter(Boolean);
    this.together = m.measures[CALLS.length].startTick;
    this._hit = (e) => this.hit(e.detail);
    this._mark = (e) => this.mark(e.detail);
  }

  /** Drum Hero's options for this run. */
  opts(p) {
    if (this.phase === 'calls') return { speed: 1, sound: this.input === 'none' ? 'drums' : 'click' };
    return { speed: 0.75, sound: this.input !== 'none' && this.d.sync.available(p) ? 'song' : 'drums' };
  }

  entered(pm) {
    const { ekit } = this.d;
    ekit.midi.addEventListener('hit', this._hit);
    ekit.judge.addEventListener('mark', this._mark);
    if (this.phase === 'calls') {
      this.ci = 0;
      this.spoke = false;
      pm.start();
      this.ob.c.say({ mood: 'smile', text: 'Watch the lanes. When a note reaches the line, I’ll tell you what to hit.', buttons: [], skip: 'End demo', keepFocus: true })
        .then((v) => v === 'skip' && this.quit());
    } else {
      this.ob.c.say({ mood: 'smile', text: `Now a real song: ${this.entry.songRef?.title || this.entry.title}, at 75 % speed. Press Start when you’re ready.`, buttons: [], skip: 'End demo', keepFocus: true })
        .then((v) => v === 'skip' && this.quit());
    }
  }

  started() {
    if (this.phase === 'song') this.ob.c.hide();
  }

  /** Every frame while running. Returns true while holding (Drum Hero skips its own checks). */
  frame(pm) {
    if (this.holding) { this.d.redraw(); return true; }
    if (this.phase !== 'calls' || pm.state !== 'running') return false;
    const t = this.d.transport;
    const pos = t.position();
    if (pos.tick == null) return false;
    const c = this.calls[this.ci];
    if (c && pos.tick >= c.tick - 0.012 / t.secPerTick) { this.pm = pm; this.hold(c); return true; }
    else if (!c && !this.spoke && pos.tick >= this.together - 2 * t.model.unitTicks) {
      this.spoke = true;
      this.ob.c.say({ mood: 'cheer', text: this.input === 'none' ? 'Now all three together: that’s a rock beat.' : 'Now all three together. Keep the streak going!', buttons: [], skip: 'End demo', keepFocus: true })
        .then((v) => v === 'skip' && this.quit());
    }
    return false;
  }

  hold(c) {
    const { transport: t, lanes, ekit } = this.d;
    t.pause();
    t.seek(c.tick); // the note sits right on the line
    this.holding = c;
    const key = this.input === 'keys' ? KEY_OF[c.lane] : null;
    lanes.guide = { lane: c.lane, key, big: false };
    ekit.midi.coachListening = true;
    const name = nameOf(c.lane);
    const Name = name[0].toUpperCase() + name.slice(1);
    const call = this.input === 'keys' ? `${Name}! Press ${key}.` : this.input === 'kit' ? (c.lane === 'kick' ? 'Kick! Hit the kick pedal.' : `${Name}! Hit the ${name}.`) : `${Name}! Here it comes…`;
    this.ob.c.say({ mood: 'smile', text: call, buttons: [], skip: 'End demo', keepFocus: true }).then((v) => v === 'skip' && this.quit());
    clearTimeout(this.timer);
    if (this.input === 'none') {
      this.timer = setTimeout(() => {
        this.d.engine.strike(LANE_SOUND[c.lane], 0.9);
        this.ob.c.update({ text: 'Here’s how it sounds. Your turn when you connect a kit or use the keyboard.' });
        this.timer = setTimeout(() => this.release(), 1500);
      }, 3000);
    } else {
      this.timer = setTimeout(() => {
        if (lanes.guide) lanes.guide.big = true;
        this.ob.c.update({ text: this.input === 'keys' ? `Press ${key}: the key above the glowing lane.` : `Hit the ${name}: the glowing lane.`, mood: 'encourage' });
      }, 8000);
    }
  }

  hit({ lane }) {
    const c = this.holding;
    if (!c || !lane || this.releasing) return;
    if (lane === c.lane) {
      this.releasing = true;
      clearTimeout(this.timer);
      this.ob.c.update({ text: ['Nice!', 'That’s it!', 'Yes!'][this.ci % 3], mood: 'cheer' });
      this.timer = setTimeout(() => this.release(), 650);
    } else {
      const want = nameOf(c.lane);
      this.ob.c.update({ text: `That’s the ${nameOf(lane)}. The ${want} is ${this.input === 'keys' ? KEY_OF[c.lane] : 'the glowing lane'}.`, mood: 'encourage' });
    }
  }

  release() {
    const c = this.holding;
    if (!c) return;
    const { transport: t, lanes, ekit } = this.d;
    this.holding = null;
    this.releasing = false;
    lanes.guide = null;
    ekit.midi.coachListening = false;
    this.ci++;
    // Carry on just past the called note (it was played, or the app played it).
    t.play({ from: c.tick + 1, countIn: 0 });
    if (this.pm) this.pm.startedAt = performance.now(); // not a stall while it starts again
    if (this.ci < this.calls.length) this.ob.c.update({ text: 'Keep watching…', mood: 'smile' });
    this.d.redraw();
  }

  /** After the three calls: a word after a miss, not more often than every 4 s. */
  mark(x) {
    if (this.phase !== 'calls' || this.input === 'none' || !this.spoke || x.kind !== 'miss') return; // from "all three together" on
    const now = performance.now();
    if (now - (this.lastMiss || 0) < 4000) return;
    this.lastMiss = now;
    this.ob.c.update({ text: 'Missed one. Hit as the note touches the line.', mood: 'encourage' });
  }

  key(e) {
    if (!this.holding) return false;
    if (e.key === 'Escape') { e.preventDefault(); this.quit(); }
    else if (e.key === ' ') e.preventDefault();
    return true;
  }

  /** The run ended. Returns true when the demo takes over from the results. */
  finished() {
    if (this.phase === 'calls') {
      this.phase = 'song';
      const song = easiestSong(this.d.repo);
      if (!song) { this.ob.afterDemo(); return true; }
      this.entry = song;
      this.moving = true;
      this.d.navigate(`#/play/${encodeURIComponent(song.id)}`);
      return true;
    }
    return false;
  }

  resultsShown() {
    if (this.phase === 'song') this.ob.afterDemo();
  }

  /** Drum Hero closed (Quit, Back, or moving on to the song). */
  left() {
    this.detach();
    if (this.moving) { this.moving = false; return; }
    if (this.d.play.guide === this) this.d.play.guide = null;
    if (this.ob.demo === this) {
      this.ob.demo = null;
      this.ob.finish({ path: 'try' });
    }
  }

  detach() {
    const { ekit, lanes } = this.d;
    clearTimeout(this.timer);
    this.holding = null;
    lanes.guide = null;
    ekit.midi.coachListening = false;
    ekit.midi.removeEventListener('hit', this._hit);
    ekit.judge.removeEventListener('mark', this._mark);
  }

  quit() {
    this.ob.c.hide();
    this.d.play.quit();
  }
}

/** The easiest full song: fewest stars, then the slowest. */
function easiestSong(repo) {
  return repo.songs.filter((s) => s.full?.model).sort((a, b) => a.difficulty - b.difficulty || a.bpm - b.bpm)[0]?.full || null;
}

/** The first practice screen: the coach points at Play, Tempo and Loop (once, like the old bar help); on a phone, at the three dots too. */
const SPOTS = [
  ['#playBtn', () => (onPhone() ? 'Play starts it, after a bar of counting in.' : 'Play starts the lesson. Space does the same.')],
  ['.t-tempo', 'Too fast? Slow it down here. Speed it up as it gets easy.'],
  ['#loopBtn', 'Loop a few bars to practise just that part. Tap a bar on the score to start from it.'],
  ['#moreBtn', 'The metronome, recording yourself and everything else is in here.'],
];
export async function firstPlaySpots(bar) {
  if (store.get('barHelpSeen') || !bar.getClientRects().length) return false;
  store.set('barHelpSeen', true);
  const list = SPOTS.map(([sel, text]) => [bar.querySelector(sel), typeof text === 'function' ? text() : text]).filter(([e]) => e && e.getClientRects().length);
  const c = coach();
  for (let i = 0; i < list.length; i++) {
    const [spot, text] = list[i];
    const v = await c.say({ spot, text, dots: [i, list.length], buttons: [{ label: i === list.length - 1 ? 'Got it' : 'Next', value: 'next', primary: true }], skip: 'Skip' });
    if (v !== 'next') break;
  }
  c.hide();
  return true;
}
