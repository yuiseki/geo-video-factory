import { test } from 'node:test';
import assert from 'node:assert/strict';
import { overlapPairs, type OverlayBox } from '../src/overlay-position.js';

const box = (kind: string, text: string, left: number, top: number, w = 100, h = 40, opacity = 1): OverlayBox => ({
  kind, text, opacity, rect: { left, top, right: left + w, bottom: top + h },
});

test('a counter over a side panel is reported (the mt-fuji-disappear ch1 case)', () => {
  const pairs = overlapPairs([box('counter', '2013年6月22日', 150, 120, 400, 120), box('panel', '富士山', 90, 230, 820, 480)]);
  assert.deepEqual(pairs, [['counter: 2013年6月22日', 'panel: 富士山']]);
});

test('every text kind is checked against every other text kind', () => {
  for (const [a, b] of [['label', 'quote'], ['chapter', 'note'], ['counter', 'counter'], ['subtitle', 'legend'], ['chart', 'label']]) {
    assert.equal(overlapPairs([box(a!, 'a', 0, 0), box(b!, 'b', 50, 10)]).length, 1, `${a} / ${b}`);
  }
});

test('two pictures without text may overlap, and a fullscreen panel is a backdrop', () => {
  assert.deepEqual(overlapPairs([box('panel', 'p', 0, 0), box('sticker', '', 50, 10)]), []);
  assert.deepEqual(overlapPairs([box('panel-fullscreen', 'p', 0, 0, 1920, 1080), box('label', 'tag', 50, 10)]), []);
});

test('text over a sticker is reported', () => {
  assert.equal(overlapPairs([box('sticker', '', 0, 0, 200, 200), box('label', 'tag', 50, 10)]).length, 1);
});

test('hidden or barely touching boxes are not reported', () => {
  assert.deepEqual(overlapPairs([box('label', 'a', 0, 0, 100, 40, 0.05), box('label', 'b', 50, 10)]), []);
  assert.deepEqual(overlapPairs([box('label', 'a', 0, 0, 100, 40), box('label', 'b', 99, 10)]), []);
  assert.deepEqual(overlapPairs([box('label', 'a', 0, 0, 100, 40), box('label', 'b', 300, 10)]), []);
});
