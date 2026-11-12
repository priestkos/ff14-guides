// Run with: node --test tests/  (no dependencies, no browser).
// Runs the real aircraft-count block of sites/404.html (from `const PARKED` to the
// launch-cycle section) in a vm with a stub localStorage and counter elements.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const page = fs.readFileSync(path.resolve(__dirname, '../sites/404.html'), 'utf8');
const block = page.slice(page.indexOf('const PARKED = ['), page.indexOf('/* ---------- launch cycle'));

function counts(deck, launch) {
  const store = { 'carrier404-deck': deck, 'carrier404-launch': launch };
  const n = () => ({ textContent: '' });
  const els = { deckN: n(), launchN: n() };
  const ctx = vm.createContext({
    localStorage: { getItem: k => (k in store ? store[k] : null), setItem() {} },
    document: { getElementById: id => els[id], querySelectorAll: () => [] }
  });
  const r = vm.runInContext(block + ';({ deck: deckCount, launch: launchCount, maxDeck: MAX_DECK, deckText: deckN.textContent })', ctx);
  return { ...r };
}

test('saved counts are clamped to the valid range', () => {
  const max = counts(null, null).maxDeck;
  assert.deepEqual(counts('-3', '99'), { deck: 0, launch: 4, maxDeck: max, deckText: 0 });
  assert.equal(counts('5', '2').deck, 5);
});

test('non-numeric saved counts fall back to the defaults (FF-2)', () => {
  const max = counts(null, null).maxDeck;
  const r = counts('abc', 'NaN');
  assert.equal(r.deck, max);
  assert.equal(r.launch, 1);
  assert.equal(String(r.deckText), String(max));
});
