// The user's own audio file of a song, one per song, for playing takes back with it
// (ui/take-player.js). Kept only in this browser's IndexedDB on this device, apart from the
// takes; never uploaded or shared.

const DB = 'pocket.songfiles';
const STORE = 'files';
const session = new Map(); // what storage had no room for: kept until the app closes

async function run(mode, fn) {
  const db = await new Promise((ok, err) => {
    const req = indexedDB.open(DB, 1);
    req.onupgradeneeded = () => req.result.createObjectStore(STORE, { keyPath: 'song' });
    req.onsuccess = () => ok(req.result);
    req.onerror = () => err(req.error);
  });
  try {
    return await new Promise((ok, err) => {
      const tx = db.transaction(STORE, mode), req = fn(tx.objectStore(STORE));
      tx.oncomplete = () => ok(req.result);
      tx.onerror = tx.onabort = () => err(tx.error);
    });
  } finally { db.close(); } // used rarely, and iOS drops connections held in the background
}

/** song: a key for the song. → { song, name, blob } or null. */
export async function getSongFile(song) {
  return session.get(song) || (await run('readonly', (s) => s.get(song)).catch(() => null)) || null;
}

/** Remembers the file; false when it could only be kept until the app closes. */
export async function putSongFile(song, name, blob) {
  const rec = { song, name, blob };
  try {
    await run('readwrite', (s) => s.put(rec));
    session.delete(song);
    return true;
  } catch {
    session.set(song, rec);
    await run('readwrite', (s) => s.delete(song)).catch(() => {}); // not the old file next time
    return false;
  }
}

export async function removeSongFile(song) {
  session.delete(song);
  await run('readwrite', (s) => s.delete(song)).catch(() => {});
}
