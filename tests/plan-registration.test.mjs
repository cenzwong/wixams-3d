import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { buildSitePlanLayer, detailedAlignment } from '../src/scene/sitePlanLayer.js';

test('a small fit cannot replace three distinct independent checks', () => {
  const a = {checkCount: 3, independentCheckRmseM: 1.5,
    checkDetails: ['a','b','c'].map(label => ({label, errM: 1.5}))};
  assert.ok(detailedAlignment(a));
  for (const patch of [{checkCount: 2}, {checkDetails: []}, {independentCheckRmseM: 2.1},
    {checkDetails: Array(3).fill(a.checkDetails[0])},
    {checkDetails: [...a.checkDetails.slice(0,2), {label:'c', errM:5}]}]) {
    assert.equal(detailedAlignment({...a, ...patch}), false);
  }
});

test('rotated crop stays registered through swipe and lazy plan change', () => {
  const plans = ['a','b'].map(id => ({id,coverageStatus:'georeferenced_overlay',
    alignment:{cornersXZ:[[0,0],[80,60],[50,100],[-30,40]]},
    overlayAsset:{cropUV:[0.1,0.2,0.9,0.8]}}));
  const layer = buildSitePlanLayer({plans});
  layer.setPlanVisible('a',true);
  const mesh = layer.entries.get('a').mesh;
  const original = mesh.geometry;
  const hidden = layer.entries.get('b').mesh.geometry;
  const version = hidden.attributes.uv.version;
  for (const s of [1,0.5,0.02,1,0.5]) {
    layer.setSwipeFraction(s);
    assert.equal(mesh.geometry, original);
    const {position,uv} = original.attributes;
    assert.ok(Math.abs(position.getX(1)-(2+64*s)) < 1e-5);
    assert.ok(Math.abs(position.getZ(2)-(38+48*s)) < 1e-5);
    assert.ok(Math.abs(uv.getX(2)-(0.1+0.8*s)) < 1e-5);
    assert.ok(Math.abs(uv.getY(1)-0.8)<1e-5);
    assert.equal(hidden.attributes.uv.version,version);
  }
  layer.setPlanVisible('b',true);
  assert.deepEqual(hidden.attributes.position.array,original.attributes.position.array);
});

test('V3 road, landscape and access regression budget', () => {
  const q = JSON.parse(readFileSync('docs/qa/geometry-audit-report.json','utf8'));
  assert.ok(q.summary.carriagewayHits <= 99);
  assert.ok((q.carriagewayHitsByParcel['greenway-view'] ?? 0) <= 2);
  assert.ok((q.carriagewayHitsByParcel['cromwell-place-tw'] ?? 0) <= 21);
  assert.ok(q.summary.genuineBuildingOverlaps <= 38);
  assert.equal(q.summary.devGreensCrossedByRoads,0);
  assert.equal(q.summary.disconnectedPlanRoads,0);
  assert.ok(q.roadGraph.plot476Reachability.reachesWiderArterials);
  assert.ok(!q.carriagewayHits.some(h => ['V3-GW-AFF-86','V3-GW-HOPKINS-56'].includes(h.id)));
});
