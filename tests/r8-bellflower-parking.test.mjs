import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

test('Bellflower Road 139–141 retain their separate numbered parking pairs', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [139, 140, 141]) {
    const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay)
      .sort((a,b) => a.bay-b.bay);
    assert.deepEqual(bays.map(b => b.bay), [1,2]);
    assert.deepEqual(bays[0].pts[1], bays[1].pts[0]);
    assert.deepEqual(bays[0].pts[2], bays[1].pts[3]);
  }
});

test('Bellflower Road 135–138 keeps the corner conflict withheld', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [135,136,137,138]) {
    const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay);
    assert.deepEqual(bays.map(b => b.bay).sort(), n === 135 ? [1] : [1,2], String(n));
  }
});

test('Bellflower Road 142–145 retain both marked spaces', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [142,143,144,145]) {
    const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay);
    assert.deepEqual(bays.map(b => b.bay).sort(), [1,2], String(n));
  }
});
