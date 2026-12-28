import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { isReviewedGarden, isReviewedBoundary } from '../src/data/reviewedLandscape.js';

test('only indicative landscape is eligible for display and collision', () => {
  for (const check of [isReviewedGarden, isReviewedBoundary]) {
    assert.equal(check({reviewStatus:'indicative'}), true);
    for (const item of [null, {}, {reviewStatus:'withheld'}, {reviewStatus:'unverified'}])
      assert.equal(check(item), false);
  }
});

test('published site details retain review status for both landscape layers', () => {
  const data = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  assert.ok(data.gardens.some(isReviewedGarden));
  assert.ok(data.gardens.some(g => !isReviewedGarden(g)));
  assert.ok(data.fences.some(isReviewedBoundary));
  assert.ok(data.fences.some(f => !isReviewedBoundary(f)));
});
