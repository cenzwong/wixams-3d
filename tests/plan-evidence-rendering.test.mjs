import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { reviewedGardens, reviewedBoundaries } from '../src/data/planEvidence.js';

test('private landscape rendering excludes unreviewed and withheld geometry', () => {
  const d = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const gardens = reviewedGardens(d.gardens);
  const boundaries = reviewedBoundaries(d.fences);
  assert.ok(gardens.length > 0 && gardens.length < d.gardens.length);
  assert.ok(boundaries.length > 0 && boundaries.length < d.fences.length);
  assert.ok(gardens.every(g => g.reviewStatus === 'indicative'));
  assert.ok(boundaries.every(f => f.reviewStatus === 'indicative'));
  assert.ok(!gardens.some(g => g.id === 'GDN-1116'));
  assert.ok(gardens.some(g => g.id === 'GDN-R8-336'));
});
