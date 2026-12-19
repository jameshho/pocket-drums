// How far into a recording a sound really lies, against the clock its marks are timed by.
//
// A take's marks (ui/recorder.js) count from MediaRecorder's start event, but the file
// begins earlier: the browser already holds some sound by then, and AAC adds a little of
// its own. Everything in the take is then late by the same amount. It differs per browser
// and format, so it is measured here: a click is recorded silently, without the
// microphone, and looked for in the result. What the mic itself adds isn't included.

const LEAD = 0.25; // s from the start event to the click
const MAX = 0.3; // s: more than this is a failed measurement
const known = new Map(); // type → Promise of seconds, for this session

/** Seconds a recording of `type` is late; 0 when it can't be measured. Takes about half a second once. */
export function recordingLag(ctx, type) {
  if (!known.has(type)) {
    const p = measure(ctx, type).catch(() => null).then((s) => {
      if (s == null) known.delete(type); // try again next time
      return s ?? 0;
    });
    known.set(type, p);
  }
  return known.get(type);
}

async function measure(ctx, type) {
  if (!window.MediaRecorder || ctx.state !== 'running' || !MediaRecorder.isTypeSupported(type)) return null;
  const out = ctx.createMediaStreamDestination();
  // A faint tone: the start event only comes once there is sound to record.
  const tone = ctx.createOscillator(), faint = ctx.createGain();
  faint.gain.value = 0.001;
  tone.connect(faint).connect(out);
  tone.start();
  const mr = new MediaRecorder(out.stream, { mimeType: type }), chunks = [];
  const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));
  const within = (p) => Promise.race([p, wait(2000).then(() => { throw new Error('timeout'); })]);
  try {
    mr.ondataavailable = (e) => { if (e.data.size) chunks.push(e.data); };
    await wait(50);
    const started = new Promise((ok) => { mr.onstart = () => ok(performance.now()); });
    mr.start(1000);
    const t0 = await within(started);
    const click = ctx.createBufferSource();
    click.buffer = ctx.createBuffer(1, Math.round(ctx.sampleRate * 0.01), ctx.sampleRate);
    click.buffer.getChannelData(0).fill(0.8);
    click.connect(out);
    const sent = (performance.now() - t0) / 1000 + LEAD;
    click.start(ctx.currentTime + LEAD);
    await wait(LEAD * 1000 + 200);
    const stopped = new Promise((ok) => { mr.onstop = ok; });
    mr.stop();
    await within(stopped);
    const data = await new Blob(chunks, { type }).arrayBuffer();
    const buf = await within(new Promise((ok, err) => ctx.decodeAudioData(data, ok, err)?.catch?.(err)));
    const at = buf.getChannelData(0).findIndex((x) => Math.abs(x) > 0.3);
    const late = at / buf.sampleRate - sent;
    return at > 0 && Math.abs(late) <= MAX ? late : null;
  } finally {
    tone.stop();
    if (mr.state !== 'inactive') mr.stop();
    out.stream.getTracks().forEach((t) => t.stop());
  }
}
