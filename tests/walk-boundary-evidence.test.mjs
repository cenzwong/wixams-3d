import test from 'node:test';
import assert from 'node:assert/strict';
import { obstacles } from '../src/scene/walk.js';

test('walking collides only with visible reviewed boundaries', () => {
  const details = {
    ponds: [],
    fences: [
      {p0:[0,0], p1:[10,0], reviewStatus:'indicative'},
      {p0:[0,5], p1:[10,5], reviewStatus:'unverified'},
      {p0:[0,10], p1:[10,10], reviewStatus:'withheld'}
    ]
  };
  let visible = true;
  const blocked = obstacles([], {buildings:[], waterPolys:[]}, details, () => visible);
  assert.equal(blocked(5,0), true);
  assert.equal(blocked(5,5), false);
  assert.equal(blocked(5,10), false);
  visible = false;
  assert.equal(blocked(5,0), false);
});
