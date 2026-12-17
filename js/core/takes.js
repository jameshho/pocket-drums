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
      req.onsuccess = () => resolve(req.result);
      req.onerror = () => { dbp = null; reject(req.error); };
    });
  }
  return dbp;
}

function run(mode, fn) {
  return open().then((db) => new Promise((resolve, reject) => {
    const tx = db.transaction(STORE, mode);
    const out = fn(tx.objectStore(STORE));
    tx.oncomplete = () => resolve(out && 'result' in out ? out.result : undefined);
    tx.onerror = () => reject(tx.error);
    tx.onabort = () => reject(tx.error);
  }));
}

/** take: { piece, title, blob, type, duration, bpm } → stored take with id and created. */
export async function saveTake(take) {
  const t = { ...take, id: `take-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`, created: Date.now() };
  await run('readwrite', (s) => s.put(t));
  return t;
}

/** Takes for one pattern or song, newest first. */
export async function listTakes(piece) {
  const all = await run('readonly', (s) => s.index('piece').getAll(piece));
  return (all || []).sort((a, b) => b.created - a.created);
}

export function deleteTake(id) {
  return run('readwrite', (s) => s.delete(id));
}
