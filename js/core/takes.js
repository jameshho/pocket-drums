// Takes: microphone recordings of the user playing their own kit.
// They live only in this browser's IndexedDB on this device (audio is too big for
// localStorage). They are never part of the app's files, so never published or shared.

const DB = 'pocket.takes';
const STORE = 'takes';
let dbp = null;

function open() {
  if (!dbp) {
    dbp = new Promise((resolve, reject) => {
      const req = indexedDB.open(DB, 1);
      req.onupgradeneeded = () => {
        const s = req.result.createObjectStore(STORE, { keyPath: 'id' });
        s.createIndex('piece', 'piece');
      };
      req.onsuccess = () => {
        // iOS drops the connection while the app is in the background: open a new one next time.
        req.result.onclose = () => { dbp = null; };
        resolve(req.result);
      };
      req.onerror = () => { dbp = null; reject(req.error); };
    });
  }
  return dbp;
}

function run(mode, fn, again = true) {
  return open().then((db) => new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, mode);
    const out = fn(tx.objectStore(STORE));
    tx.oncomplete = () => resolve(out && 'result' in out ? out.result : undefined);
    tx.onerror = () => reject(tx.error);
    tx.onabort = () => reject(tx.error);
  })).catch((e) => {
    if (!again || e?.name !== 'InvalidStateError') throw e;
    dbp = null; // the connection was already closed
    return run(mode, fn, false);
  });
}

export const newTakeId = () => `take-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`;

/**
 * take: { piece, title, blob, type, duration, bpm, marks, source, rate, loud, unkept? } → stored
 * take with id and created. source: 'song' when it was played with the recording (at speed
 * `rate`), else 'app'; takes from before 2026-12-17 have neither, nor `loud`. One with an id already stored replaces it. `unkept`: recorded, but Keep not chosen yet.
 */
export async function saveTake(take) {
  const t = { id: newTakeId(), created: Date.now(), ...take };
  try {
    await run('readwrite', (s) => s.put(t));
  } catch {
    // Some iOS browsers refuse a Blob but take its bytes: listTakes() makes the Blob again.
    const { blob, ...rest } = t;
    const bytes = await blob.arrayBuffer();
    await run('readwrite', (s) => s.put({ ...rest, bytes, type: blob.type }));
  }
  return t;
}

const withBlob = ({ bytes, ...t }) => (bytes ? { ...t, blob: new Blob([bytes], { type: t.type }) } : t);

/** Takes for one pattern or song, newest first. */
export async function listTakes(piece) {
  const all = await run('readonly', (s) => s.index('piece').getAll(piece));
  return (all || []).map(withBlob).sort((a, b) => b.created - a.created);
}

export function deleteTake(id) {
  return run('readwrite', (s) => s.delete(id));
}
