import test from 'node:test';
import assert from 'node:assert/strict';
import { reviewedSiteDetails } from '../src/data/loader.js';
import { obstacles } from '../src/scene/walk.js';
test('walking receives only reviewed boundaries', () => {
  const pts=[[0,0],[10,0],[10,5],[0,5]];
  const d=reviewedSiteDetails({gardens:[{pts,plotId:'p',sourceSheet:'s',reviewStatus:'indicative'}],
    fences:[{p0:pts[1],p1:pts[2],reviewStatus:'indicative'},{p0:[0,10],p1:[10,10],reviewStatus:'unverified'}],ponds:[]});
  const blocked=obstacles([],{buildings:[],waterPolys:[]},d);
  assert.ok(blocked(10,2)); assert.equal(blocked(5,10),false);
});
