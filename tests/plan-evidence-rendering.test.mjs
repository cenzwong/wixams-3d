import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { reviewedSiteDetails } from '../src/data/loader.js';

test('landscape loader rejects unsupported and duplicate boundaries', () => {
  const pts = [[0,0],[4,0],[4,5],[0,5]];
  const garden = {plotId:'plot', sourceSheet:'sheet', reviewStatus:'indicative', pts};
  const edge = {p0:pts[1],p1:pts[2],reviewStatus:'indicative'};
  const d = reviewedSiteDetails({
    gardens:[garden, {...garden,conflict:'building'}, {...garden,blockId:'block'},
      {...garden,sourceSheet:null}, {...garden,pts:[[NaN,0],...pts]}],
    fences:[edge, edge, {...edge,p0:pts[0],p1:pts[1]},
      {...edge,p0:[8,8],p1:[9,9]}], trees:[1]
  });
  assert.deepEqual(d.gardens,[garden]);
  assert.deepEqual(d.fences,[edge]);
  assert.deepEqual(d.trees,[1]);
});

test('published landscape retains all reviewed source edges', () => {
  const raw = JSON.parse(readFileSync('public/data/site-details.json','utf8'));
  const d = reviewedSiteDetails(raw);
  assert.equal(d.gardens.length,raw.gardens.filter(g=>g.reviewStatus==='indicative').length);
  assert.equal(d.fences.length,raw.fences.filter(f=>f.reviewStatus==='indicative').length);
});
