import test from 'node:test';
import assert from 'node:assert/strict';
import { reviewedSiteDetails } from '../src/data/loader.js';

test('the shared loader excludes missing, withheld and unverified landscape', () => {
  const records = [{reviewStatus:'indicative'}, {reviewStatus:'withheld'}, {reviewStatus:'unverified'}, {}];
  const input = {gardens:records, fences:records, trees:[]};
  const result = reviewedSiteDetails(input);
  assert.deepEqual(result.gardens, [records[0]]);
  assert.deepEqual(result.fences, [records[0]]);
  assert.equal(input.gardens.length, 4);
  assert.equal(result.trees, input.trees);
});
