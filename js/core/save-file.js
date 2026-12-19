// Gives the user a file: a download, or on an iOS home-screen app the share sheet.

const EXT = [[/mp4|m4a|aac/, 'm4a'], [/ogg/, 'ogg'], [/wav/, 'wav'], [/webm/, 'webm']];

/**
 * A readable name like "Title 2026-12-17 14.05.32.m4a", without the characters a phone or
 * computer refuses. `type`: the blob's type, which picks the extension.
 */
export function fileName(title, ms, type = '') {
  const d = new Date(ms), p = (n) => String(n).padStart(2, '0');
  const name = String(title || '').replace(/[\\/:*?"<>|#%\p{C}]+/gu, ' ').replace(/\s+/g, ' ').replace(/^[. ]+/, '').slice(0, 80).trim() || 'Take';
  const ext = EXT.find(([re]) => re.test(type))?.[1] || 'webm';
  return `${name} ${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}.${p(d.getMinutes())}.${p(d.getSeconds())}.${ext}`;
}

/**
 * saveFile(blob, filename) → Promise of 'link' (the browser is downloading it), 'shared', or
 * 'cancelled' (the share sheet was closed). Never rejects. Call it straight from a tap,
 * before any await, or iOS refuses.
 */
export function saveFile(blob, filename) {
  const link = () => {
    const url = URL.createObjectURL(blob);
    const a = Object.assign(document.createElement('a'), { href: url, download: filename });
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 300000); // iOS asks first, so it may be read much later
    return 'link';
  };
  // An iOS home-screen app has no reliable downloads: its share sheet has Save to Files.
  if (navigator.standalone === true && navigator.canShare) {
    try {
      const files = [new File([blob], filename, { type: blob.type.split(';')[0] })];
      if (navigator.canShare({ files })) {
        return navigator.share({ files }).then(() => 'shared',
          (e) => (e?.name === 'AbortError' || e?.name === 'InvalidStateError' ? 'cancelled' : link()));
      }
    } catch {}
  }
  return Promise.resolve(link());
}
