const FULL_WIDTH_ASCII_START = 0xff01;
const FULL_WIDTH_ASCII_END = 0xff5e;
const ASCII_OFFSET = 0xfee0;

export function normalizeText(value = '') {
  return String(value)
    .normalize('NFKD')
    .replace(/[\u0300-\u036f]/g, '')
    .replace(/[\uff01-\uff5e]/g, (character) => {
      const code = character.charCodeAt(0);
      if (code < FULL_WIDTH_ASCII_START || code > FULL_WIDTH_ASCII_END) return character;
      return String.fromCharCode(code - ASCII_OFFSET);
    })
    .replace(/\u3000/g, ' ')
    .toLowerCase()
    .replace(/:(?=\S)/g, ': ')
    .trim()
    .replace(/\s+/g, ' ');
}

export function filterEntries(entries, query) {
  const normalizedQuery = normalizeText(query);
  if (!normalizedQuery) return entries;

  return entries.filter((entry) => {
    const searchable = [
      entry.id,
      entry.kind,
      entry.title,
      entry.body,
      ...(Array.isArray(entry.tags) ? entry.tags : []),
    ]
      .filter(Boolean)
      .join(' ');
    return normalizeText(searchable).includes(normalizedQuery);
  });
}

function seededRandom(seed) {
  let state = Number(seed) >>> 0;
  return () => {
    state += 0x6d2b79f5;
    let value = state;
    value = Math.imul(value ^ (value >>> 15), value | 1);
    value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
    return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
  };
}

export function buildConstellation(entries, seed = 1) {
  const random = seededRandom(seed);
  const total = Math.max(entries.length, 1);

  return entries.map((entry, index) => {
    const angle = (Math.PI * 2 * index) / total + (random() - 0.5) * 0.28;
    const ring = 0.22 + (index % 3) * 0.11 + random() * 0.045;
    const x = Math.min(0.92, Math.max(0.08, 0.5 + Math.cos(angle) * ring));
    const y = Math.min(0.88, Math.max(0.12, 0.5 + Math.sin(angle) * ring * 0.74));
    const radius = 3 + random() * 5;
    return {
      ...entry,
      x: Number(x.toFixed(6)),
      y: Number(y.toFixed(6)),
      radius: Number(radius.toFixed(4)),
    };
  });
}

export function formatBytes(bytes) {
  const value = Number(bytes);
  if (!Number.isFinite(value) || value <= 0) return '0 B';
  const units = ['B', 'KB', 'MB', 'GB'];
  const exponent = Math.min(Math.floor(Math.log(value) / Math.log(1024)), units.length - 1);
  const amount = value / 1024 ** exponent;
  const rounded = amount >= 10 || Number.isInteger(amount) ? amount.toFixed(0) : amount.toFixed(1);
  return `${rounded} ${units[exponent]}`;
}

export function archiveState(state, action = {}) {
  switch (action.type) {
    case 'REST':
      return { ...state, rest: true };
    case 'WAKE':
      return { ...state, rest: false };
    default:
      return { ...state };
  }
}
