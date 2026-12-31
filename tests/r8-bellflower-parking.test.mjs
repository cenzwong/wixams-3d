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

test('R8 western courts retain two linked bays with no recorded bay-road conflicts', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  for (const n of [185,186,188,189,190,191,192,193]) {
    const id = 'V2-BARRATT-' + n;
    assert.deepEqual(details.driveways.filter(b => b.plotId === id && b.bay)
      .map(b => b.bay).sort(), [1,2], String(n));
    assert.deepEqual(details.metadata.numberedBayRoadConflicts.filter(b => b.plotId === id)
      .map(b => b.bay).sort(), [], `${n} has no recorded numbered-bay road conflict`);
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

test('R8 bend 311–317 roofs and parking follow the registered source sheet', () => {
  const plots = JSON.parse(readFileSync('public/data/willow-grove-plots.json', 'utf8')).plots;
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const {a,b,tx,ty} = JSON.parse(readFileSync('scripts/developer_plans_locked.json', 'utf8'))
    .transforms.barratt_r8_r9;
  const source = ([x,z]) => [(a*(x-tx)+b*(z-ty))/(a*a+b*b),
    (-b*(x-tx)+a*(z-ty))/(a*a+b*b)];
  const centres = [[1403,443],[1368,484],[1334,515],[1318,521],
    [1275,523],[1225,520],[1179,519]];
  for (let n=311;n<=317;n++) {
    const id = 'V2-BARRATT-' + n;
    const plot = plots.find(p => p.id === id);
    const [u,v] = source([plot.x,plot.z]);
    assert.ok(Math.hypot(u-centres[n-311][0],v-centres[n-311][1]) < 4, String(n));
    assert.deepEqual(details.driveways.filter(d => d.plotId === id && d.bay)
      .map(d => d.bay).sort(), [1,2], String(n));
  }
});

test('R8 northern bend keeps marked bays and the detached-garage conflict', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json', 'utf8'));
  const pairs = ['R8-304','R8-306','R8-307','R8-308','R8-309','310',
    '313','314','315','316','317','318','328'];
  for (const suffix of pairs) {
    const bays = details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + suffix && b.bay);
    assert.deepEqual(bays.map(b => b.bay).sort(), [1,2], suffix);
  }
  for (const suffix of ['327']) {
    assert.equal(details.driveways.filter(b => b.plotId === 'V2-BARRATT-' + suffix && b.bay).length, 1);
  }
  assert.equal(details.driveways.filter(b => b.plotId === 'V2-BARRATT-334' && b.bay).length, 0);
  assert.equal(details.driveways.filter(b => b.plotId === 'V2-BARRATT-336' && b.bay).length, 3);
  const garden = details.gardens.find(g => g.id === 'GDN-R8-317');
  assert.equal(garden.reviewStatus, 'withheld');
  assert.equal(garden.conflict, 'building');
  for (const n of [315,316]) {
    assert.equal(details.gardens.find(g => g.id === 'GDN-R8-' + n).reviewStatus, 'indicative');
  }
});
