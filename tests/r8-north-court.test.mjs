import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

test('Northern R8 court links the lower 336 space to 336, not the 334 lawn', () => {
  const d = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const bays = n => d.driveways.filter(p => p.plotId === 'V2-BARRATT-' + n);
  assert.deepEqual(bays(334).map(p => p.bay), []);
  assert.deepEqual(bays(335).map(p => p.bay).sort(), [1]);
  assert.deepEqual(bays(336).map(p => p.bay).sort(), [1, 2, 3]);
  const [a,b] = bays(336);
  assert.equal(a.pts.filter(p => b.pts.some(q => q[0] === p[0] && q[1] === p[1])).length, 2);
  assert.equal(bays(336)[2].pts.length, 4);
});


test('R8 334 and 337 gardens stay hidden without a reliable plan-to-plot boundary match', () => {
  const d = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [334, 337]) {
    const candidates = d.gardens.filter(g => g.plotId === `V2-BARRATT-${n}`);
    assert.ok(candidates.length > 0, `retains review candidate for ${n}`);
    assert.ok(candidates.every(g => g.reviewStatus !== 'indicative'), `no public garden for ${n}`);
  }
});


test('R8 310–314 keep labelled parking while ambiguous green cells stay hidden', () => {
  const d = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [310, 311, 312, 313, 314]) {
    const id = `V2-BARRATT-${n}`;
    assert.deepEqual(d.driveways.filter(x => x.plotId === id && x.bay).map(x => x.bay).sort(), [1, 2], `${n} bays`);
    assert.equal(d.gardens.some(g => g.plotId === id && g.reviewStatus === 'indicative'), false, `${n} garden remains hidden`);
  }
  assert.equal(d.gardens.some(g => g.plotId === 'V2-BARRATT-315' && g.reviewStatus === 'indicative'), true, 'neighboring reviewed lawn remains visible');
});


test('R8 315–318 retain labelled bays and only evidenced rear lawns', () => {
  const d = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [315, 316, 317, 318]) {
    const id = `V2-BARRATT-${n}`;
    assert.deepEqual(d.driveways.filter(x => x.plotId === id && x.bay).map(x => x.bay).sort(), [1, 2], `${n} bays`);
  }
  for (const n of [315, 316]) {
    assert.ok(d.gardens.some(g => g.plotId === `V2-BARRATT-${n}` && g.reviewStatus === 'indicative'), `${n} labelled lawn remains visible`);
  }
  assert.ok(d.gardens.some(g => g.plotId === 'V2-BARRATT-317' && g.reviewStatus === 'withheld'), '317 building conflict stays withheld');
  assert.equal(d.gardens.some(g => g.plotId === 'V2-BARRATT-318'), false, '318 has no evidenced garden polygon');
});


test('R8 304 and 306–309 keep labelled parking while coarse garden candidates stay hidden', () => {
  const d = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [304, 306, 307, 308, 309]) {
    const id = `V2-BARRATT-R8-${n}`;
    assert.deepEqual(d.driveways.filter(x => x.plotId === id && x.bay).map(x => x.bay).sort(), [1, 2], `${n} bays`);
  }
  for (const n of [304, 306, 307, 308]) {
    const candidates = d.gardens.filter(g => g.plotId === `V2-BARRATT-R8-${n}`);
    assert.ok(candidates.length > 0, `${n} candidate retained for review`);
    assert.ok(candidates.every(g => g.reviewStatus !== 'indicative'), `${n} garden stays hidden`);
  }
  assert.equal(d.gardens.some(g => g.plotId === 'V2-BARRATT-R8-309'), false, '309 has no mapped garden candidate');
});
