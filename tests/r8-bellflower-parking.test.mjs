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

test('Bellflower Road 135–138 retain the marked pairs', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [135,136,137,138]) {
    const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay);
    assert.deepEqual(bays.map(b => b.bay).sort(), [1,2], String(n));
  }
});

test('Bellflower Road 142–145 retain both marked spaces', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [142,143,144,145]) {
    const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay);
    assert.deepEqual(bays.map(b => b.bay).sort(), [1,2], String(n));
  }
});

test('Sunflower Road 147 has two bays and 146 remains unassigned', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const bays = n => details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay);
  assert.deepEqual(bays(147).map(b => b.bay).sort(), [1,2]);
  assert.equal(bays(146).length, 0);
});

test('R8 148–153 distinguish driveway access from carriageways', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [148,149,150,151,152,153]) {
    const plotId = 'V2-BARRATT-' + n;
    assert.deepEqual(details.driveways.filter(b => b.plotId === plotId && b.bay)
      .map(b => b.bay).sort(), [1,2]);
    assert.deepEqual(details.metadata.numberedBayDrivewayOverlays.filter(b => b.plotId === plotId)
      .map(b => b.bay).sort(), [148,149].includes(n) ? [1,2] : []);
  }
});

test('R8 154 and 156–162 retain marked bays; 155 lacks a parcel', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [154,156,157,158,159,160,161,162]) {
    assert.deepEqual(details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay)
      .map(b => b.bay).sort(), [1,2], String(n));
  }
  assert.equal(details.driveways.filter(b => b.plotId === 'V2-BARRATT-155' && b.bay).length, 0);
});

test('R8 southern courts retain clear bays and withhold the 163 conflict', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [163,164,165,166,167,168,169,170]) {
    assert.deepEqual(details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay)
      .map(b => b.bay).sort(), n === 163 ? [1] : [1,2], String(n));
  }
});

test('R8 western courts preserve road conflict records', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [185,186,188,189,190,191,192,193]) {
    const id = 'V2-BARRATT-' + n;
    const withheld = false;
    assert.deepEqual(details.driveways.filter(b => b.plotId === id && b.bay)
      .map(b => b.bay).sort(), withheld ? [1] : [1,2], String(n));
    assert.deepEqual(details.metadata.numberedBayRoadConflicts.filter(b => b.plotId === id)
      .map(b => b.bay).sort(), withheld ? [2] : [], String(n));
  }
});

test('R8 207 retains the two angled spaces between the roofs', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-207' && b.bay)
    .sort((a,b) => a.bay-b.bay);
  assert.deepEqual(bays.map(b => b.bay), [1,2]);
  assert.deepEqual(bays[0].pts[2], bays[1].pts[1]);
  assert.deepEqual(bays[0].pts[3], bays[1].pts[0]);
});

test('R8 204 retains the eastern tandem strip', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-204' && b.bay)
    .sort((a,b) => a.bay-b.bay);
  assert.deepEqual(bays.map(b => b.bay), [1,2]);
  assert.deepEqual(bays[0].pts[2], bays[1].pts[1]);
  assert.deepEqual(bays[0].pts[3], bays[1].pts[0]);
});

test('R8 205 retains the four marked spaces west of 204', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-205' && b.bay)
    .sort((a,b) => a.bay-b.bay);
  assert.deepEqual(bays.map(b => b.bay), [1,2,3,4]);
  assert.deepEqual(bays[0].pts[1], bays[2].pts[0]);
  assert.deepEqual(bays[1].pts[1], bays[3].pts[0]);
});

test('R8 243 retains the two eastern tandem spaces', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-R8-243' && b.bay)
    .sort((a,b) => a.bay-b.bay);
  assert.deepEqual(bays.map(b => b.bay), [1,2]);
  assert.deepEqual(bays[0].pts[2], bays[1].pts[1]);
  assert.deepEqual(bays[0].pts[3], bays[1].pts[0]);
});

test('R8 311 and 312 retain their separately numbered pairs', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const pairs = [311,312].map(n => details.driveways
    .filter(b => b.plotId === 'V2-BARRATT-' + n && b.bay).sort((a,b) => a.bay-b.bay));
  for (const bays of pairs) {
    assert.deepEqual(bays.map(b => b.bay), [1,2]);
    assert.deepEqual(bays[0].pts[1], bays[1].pts[0]);
  }
  assert.deepEqual(pairs[0][0].pts[3], pairs[1][0].pts[0]);
  assert.deepEqual(pairs[0][1].pts[2], pairs[1][1].pts[1]);
});
