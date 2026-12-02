// My Scores: full scores the user imports for personal practice.
// They live only in this browser's localStorage on this device. They are never
// part of the app's files, so they are never published or shared.

const KEY = 'pocket.myScores.v1';

export function readMyScores() {
  try {
    const list = JSON.parse(localStorage.getItem(KEY) || '[]');
    return Array.isArray(list) ? list.filter((j) => j && typeof j === 'object' && j.id) : [];
  } catch {
    return [];
  }
}

function write(list) {
  localStorage.setItem(KEY, JSON.stringify(list)); // throws when storage is full or blocked
}

/** Adds or replaces a score (matched by id). Returns the stored id. */
export function saveMyScore(json) {
  const id = String(json.id).startsWith('my-') ? String(json.id) : `my-${json.id}`;
  const score = { ...json, id };
  write([...readMyScores().filter((j) => j.id !== id), score]);
  return id;
}

export function removeMyScore(id) {
  write(readMyScores().filter((j) => j.id !== id));
}
