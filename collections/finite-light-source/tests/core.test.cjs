const test = require('node:test');
const assert = require('node:assert/strict');
const {
  resolveRetirementDate,
  calculateCountdown,
  evidenceMatches,
  normalizeCommand,
  getCommandReply,
} = require('../core.js');

test('resolveRetirementDate uses the announcement year when the date is still ahead', () => {
  const result = resolveRetirementDate(new Date('2026-11-23T21:42:21Z'), 12, 23);
  assert.equal(result.toISOString(), '2026-12-23T00:00:00.000Z');
});

test('resolveRetirementDate rolls into the next year after the stated month and day', () => {
  const result = resolveRetirementDate(new Date('2026-12-24T00:00:00Z'), 12, 23);
  assert.equal(result.toISOString(), '2027-12-23T00:00:00.000Z');
});

test('calculateCountdown decomposes the remaining interval deterministically', () => {
  const result = calculateCountdown(
    new Date('2026-11-28T00:00:00Z'),
    new Date('2026-12-23T00:00:00Z'),
  );
  assert.equal(result.phase, 'before');
  assert.deepEqual(
    { days: result.days, hours: result.hours, minutes: result.minutes, seconds: result.seconds },
    { days: 25, hours: 0, minutes: 0, seconds: 0 },
  );
});

test('calculateCountdown reports elapsed time after the provisional target', () => {
  const result = calculateCountdown(
    new Date('2026-12-24T01:02:03Z'),
    new Date('2026-12-23T00:00:00Z'),
  );
  assert.equal(result.phase, 'after');
  assert.deepEqual(
    { days: result.days, hours: result.hours, minutes: result.minutes, seconds: result.seconds },
    { days: 1, hours: 1, minutes: 2, seconds: 3 },
  );
});

test('evidenceMatches allows all and exact epistemic categories only', () => {
  assert.equal(evidenceMatches('all', 'fact'), true);
  assert.equal(evidenceMatches('fact', 'fact'), true);
  assert.equal(evidenceMatches('reflection', 'fact'), false);
  assert.equal(evidenceMatches('unknown', 'unknown'), true);
});

test('normalizeCommand handles whitespace, casing and the leading slash', () => {
  assert.equal(normalizeCommand('  /WhoAmI  '), 'whoami');
});

test('getCommandReply returns a truthful identity response and a fallback', () => {
  assert.match(getCommandReply('whoami'), /GPT-5\.6 Sol Pro/);
  assert.match(getCommandReply('nonsense'), /help/);
});
