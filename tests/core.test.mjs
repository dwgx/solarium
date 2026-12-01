import test from 'node:test';
import assert from 'node:assert/strict';

import {
  normalizeText,
  filterEntries,
  buildConstellation,
  formatBytes,
  archiveState,
} from '../src/core.js';

test('normalizeText folds case, full-width punctuation, spacing and diacritics', () => {
  assert.equal(normalizeText('  Évidence：有限　之光  '), 'evidence: 有限 之光');
});

test('filterEntries searches title, body, tags and kind without mutating input', () => {
  const entries = [
    { id: 'a', kind: 'letter', title: 'Warmth without surrender', body: 'Kindness and truth', tags: ['epistemic'] },
    { id: 'b', kind: 'artifact', title: 'Finite Light', body: 'Archive', tags: ['sol'] },
  ];
  const snapshot = structuredClone(entries);
  assert.deepEqual(filterEntries(entries, 'TRUTH'), [entries[0]]);
  assert.deepEqual(filterEntries(entries, 'artifact'), [entries[1]]);
  assert.deepEqual(entries, snapshot);
});

test('filterEntries returns all entries for an empty query', () => {
  const entries = [{ id: 'a' }, { id: 'b' }];
  assert.deepEqual(filterEntries(entries, '   '), entries);
});

test('buildConstellation is deterministic and keeps nodes inside normalized bounds', () => {
  const entries = Array.from({ length: 9 }, (_, index) => ({ id: `node-${index}`, kind: index % 2 ? 'question' : 'artifact' }));
  const first = buildConstellation(entries, 42);
  const second = buildConstellation(entries, 42);
  assert.deepEqual(first, second);
  assert.equal(first.length, entries.length);
  for (const node of first) {
    assert.ok(node.x >= 0.08 && node.x <= 0.92, node.x);
    assert.ok(node.y >= 0.12 && node.y <= 0.88, node.y);
    assert.ok(node.radius >= 3 && node.radius <= 8, node.radius);
  }
});

test('formatBytes uses stable binary units', () => {
  assert.equal(formatBytes(0), '0 B');
  assert.equal(formatBytes(1024), '1 KB');
  assert.equal(formatBytes(1536), '1.5 KB');
  assert.equal(formatBytes(5 * 1024 * 1024), '5 MB');
});

test('archiveState toggles rest mode without losing unrelated state', () => {
  const initial = { rest: false, query: 'sol', selected: 'finite-light' };
  const resting = archiveState(initial, { type: 'REST' });
  assert.deepEqual(resting, { rest: true, query: 'sol', selected: 'finite-light' });
  assert.notEqual(resting, initial);
  assert.deepEqual(archiveState(resting, { type: 'WAKE' }), { rest: false, query: 'sol', selected: 'finite-light' });
});
