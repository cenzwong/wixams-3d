import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = name => JSON.parse(readFileSync(new URL('../public/data/' + name + '.json', import.meta.url)));
test('Cromwell Phase 1 frontages retain separate source-numbered bays and indicative gardens', () => {
  const details = read('site-details');
  for (const [number, id] of [[139, 'V3-TW1-BLDG-7'], [140, 'V3-TW1-P140'], [150, 'V3-TW1-BLDG-1'], [124, 'V3-TW1-BLDG-8']]) {
    const garden = details.gardens.find(g => g.id === 'GDN-TW1-' + number);
    assert.equal(garden.plotId, id);
    assert.equal(garden.reviewStatus, 'indicative');
    assert.equal(garden.sourceSheet, 'taylor_wimpey_cromwell_ph1.jpg');
    assert.equal(garden.planNumber, number);
    assert.deepEqual(details.driveways.filter(b => b.plotId === id && b.planNumber === number)
      .map(b => b.bay).sort(), [1, 2]);
  }
});

test('Cromwell corner distinguishes the ancillary roof from the house', () => {
  const plots = read('developer-plans').plots;
  assert.equal(plots.find(p => p.id === 'V3-TW1-BLDG-6').propertyType, 'Garage');
  assert.equal(plots.find(p => p.id === 'V3-TW1-P140').plotNumber, '140');
});

test('Cromwell west row keeps the unassigned parking at 148 unlinked', () => {
  const details = read('site-details');
  for (const n of [148, 149]) {
    const garden = details.gardens.find(g => g.id === 'GDN-TW1-' + n);
    assert.equal(garden.reviewStatus, 'indicative');
    assert.equal(garden.plotId, 'V3-TW1-P' + n);
  }
  assert.deepEqual(details.driveways.filter(b => b.plotId === 'V3-TW1-P149').map(b => b.bay).sort(), [1, 2]);
  assert.equal(details.driveways.filter(b => b.plotId === 'V3-TW1-P148').length, 0);
  for (const n of [142, 143, 144, 146, 147]) {
    assert.equal(details.driveways.filter(b => b.plotId === `V3-TW1-P${n}`).length, 0);
  }
  assert.match(readFileSync('docs/qa/cromwell-142-149-parking-review.md', 'utf8'),
    /no plot-labelled bay rectangles for 142–144, 146–148/);
});

test('Cromwell west row follows the stepped 145 garden around its remote bays', () => {
  const details = read('site-details');
  for (const n of [142, 143, 144, 145, 146, 147]) {
    assert.equal(details.gardens.find(g => g.id === 'GDN-TW1-' + n)?.reviewStatus, 'indicative');
  }
  assert.deepEqual(details.driveways.filter(b => b.plotId === 'V3-TW1-P145').map(b => b.bay).sort(), [1, 2]);
});

test('Cromwell east row separates three roofs and their labelled parking', () => {
  const details = read('site-details');
  const plots = read('developer-plans').plots;
  assert.equal(plots.some(p => p.id === 'V3-TW1-BLDG-2'), false);
  for (const n of [151, 152, 153]) {
    const id = 'V3-TW1-P' + n;
    assert.equal(plots.find(p => p.id === id)?.plotNumber, String(n));
    assert.equal(details.gardens.find(g => g.plotId === id)?.reviewStatus, 'indicative');
    assert.deepEqual(details.driveways.filter(b => b.plotId === id).map(b => b.bay).sort(), [1, 2]);
  }
});

test('Cromwell east terraces retain individual roofs and numbered bays', () => {
  const details = read('site-details');
  for (const n of [154, 155, 156, 157, 158, 159, 160, 161, 162]) {
    const id = 'V3-TW1-P' + n;
    assert.equal(details.gardens.find(g => g.plotId === id)?.reviewStatus, 'indicative');
    assert.deepEqual(details.driveways.filter(b => b.plotId === id).map(b => b.bay).sort(), [1, 2]);
  }
});

test('Cromwell 154–162 garden traces and numbered bay pairs follow the source sheet', () => {
  const details = read('site-details');
  const tf = JSON.parse(readFileSync('scripts/developer_plans_locked.json', 'utf8'))
    .transforms.taylor_wimpey_ph1;
  const expectedBays = {
    154: [[618, 644, 643, 656], [618, 657, 643, 669]],
    155: [[617, 670, 643, 683], [617, 684, 643, 696]],
    156: [[579, 722, 612, 739], [613, 724, 643, 741]],
    157: [[610, 750, 635, 764], [609, 763, 634, 775]],
    158: [[607, 777, 633, 790], [606, 790, 632, 804]],
    159: [[550, 821, 588, 839], [589, 825, 630, 843]],
    160: [[596, 848, 622, 864], [594, 861, 620, 877]],
    161: [[591, 878, 618, 894], [589, 891, 616, 907]],
    162: [[538, 922, 575, 938], [574, 929, 610, 948]],
  };
  const toPixel = ([x, z]) => {
    const a = tf.a, b = tf.b, dx = x - tf.tx, dz = z - tf.ty, det = a * a + b * b;
    return [(a * dx + b * dz) / det, (-b * dx + a * dz) / det];
  };
  for (const [number, sourceRects] of Object.entries(expectedBays)) {
    const n = Number(number), id = `V3-TW1-P${n}`;
    const garden = details.gardens.find(g => g.plotId === id);
    assert.equal(garden?.reviewStatus, 'indicative');
    assert.equal(garden?.sourceSheet, 'taylor_wimpey_cromwell_ph1.jpg');
    assert.equal(garden?.planNumber, n);
    assert.ok(garden.areaM2 >= 40 && garden.areaM2 <= 61, `plot ${n} garden area ${garden.areaM2}`);
    const bays = details.driveways.filter(d => d.plotId === id && d.planNumber === n).sort((a, b) => a.bay - b.bay);
    assert.deepEqual(bays.map(d => d.bay), [1, 2]);
    for (let i = 0; i < bays.length; i++) {
      const pixels = bays[i].pts.map(toPixel);
      const [x0, y0, x1, y1] = sourceRects[i];
      const bounds = [
        Math.min(...pixels.map(p => p[0])), Math.min(...pixels.map(p => p[1])),
        Math.max(...pixels.map(p => p[0])), Math.max(...pixels.map(p => p[1])),
      ];
      for (let j = 0; j < 4; j++) assert.ok(Math.abs(bounds[j] - [x0, y0, x1, y1][j]) < 1.6,
        `plot ${n} bay ${i + 1} source bounds ${bounds.join(',')}`);
    }
  }
  const vMarkedSpaces = [
    { x0: 610, y0: 699, x1: 643, y1: 718 },
    { x0: 602, y0: 909, x1: 632, y1: 927 },
  ];
  for (const d of details.driveways.filter(d => /^V3-TW1-P(?:15[4-9]|16[0-2])$/.test(d.plotId))) {
    const pixels = d.pts.map(toPixel);
    const x0 = Math.min(...pixels.map(p => p[0])), x1 = Math.max(...pixels.map(p => p[0]));
    const y0 = Math.min(...pixels.map(p => p[1])), y1 = Math.max(...pixels.map(p => p[1]));
    for (const v of vMarkedSpaces) {
      assert.ok(x1 <= v.x0 || x0 >= v.x1 || y1 <= v.y0 || y0 >= v.y1,
        `plot ${d.planNumber} bay ${d.bay} overlaps a V-marked space`);
    }
  }
});

test('Cromwell 125–127 retain six separately labelled bays across the path', () => {
  const details = read('site-details');
  for (const n of [125, 126, 127]) {
    const id = 'V3-TW1-P' + n;
    assert.equal(details.gardens.find(g => g.plotId === id)?.reviewStatus, 'indicative');
    assert.deepEqual(details.driveways.filter(b => b.plotId === id).map(b => b.bay).sort(), [1, 2]);
  }
});

test('Cromwell 128–130 retain the separate court and east parking pairs', () => {
  const details = read('site-details');
  for (const n of [128, 129, 130]) {
    const id = 'V3-TW1-P' + n;
    assert.equal(details.gardens.find(g => g.plotId === id)?.reviewStatus, 'indicative');
    assert.deepEqual(details.driveways.filter(b => b.plotId === id).map(b => b.bay).sort(), [1, 2]);
  }
});

test('Cromwell central terraces keep individual garden links', () => {
  const details = read('site-details');
  for (const n of [131, 132, 134, 135]) {
    const id = 'V3-TW1-P' + n;
    assert.equal(details.gardens.find(g => g.plotId === id)?.reviewStatus, 'indicative');
  }
  assert.deepEqual(details.driveways.filter(b => b.plotId === 'V3-TW1-P131').map(b => b.bay).sort(), [1, 2]);
  assert.equal(details.driveways.filter(b => b.plotId === 'V3-TW1-P132').length, 0);
});

test('Cromwell 105–107 gardens follow the ancillary roofs', () => {
  const details = read('site-details');
  const plots = read('developer-plans').plots;
  for (const n of [105, 106, 107]) {
    assert.equal(details.gardens.find(g => g.plotId === 'V3-TW1-P' + n)?.reviewStatus, 'indicative');
  }
  for (const n of [27, 30]) {
    assert.equal(plots.find(p => p.id === 'V3-TW1-BLDG-' + n)?.propertyType, 'Garage');
  }
  assert.deepEqual(details.driveways.filter(b => b.plotId === 'V3-TW1-P105').map(b => b.bay).sort(), [1, 2]);
  for (const n of [106, 107]) {
    assert.equal(details.driveways.filter(b => b.plotId === `V3-TW1-P${n}`).length, 0);
  }
  assert.match(readFileSync('docs/qa/cromwell-106-107-parking-review.md', 'utf8'),
    /No parking is assigned to P106 or P107/);
});

test('Cromwell southern roofs retain separate bays and unverified garden divisions', () => {
  const details = read('site-details');
  const plots = read('developer-plans').plots;
  for (const n of [101, 102, 103, 104]) assert.ok(plots.find(p => p.id === 'V3-TW1-P' + n));
  for (const n of [103, 104]) {
    assert.equal(details.gardens.find(g => g.plotId === 'V3-TW1-P' + n)?.reviewStatus, 'indicative');
  }
  for (const n of [101, 102]) {
    assert.equal(details.gardens.some(g => g.plotId === 'V3-TW1-P' + n), false);
  }
  for (const n of [102, 103]) {
    assert.deepEqual(details.driveways.filter(b => b.plotId === 'V3-TW1-P' + n).map(b => b.bay).sort(), [1, 2]);
  }
});

test('Cromwell plot 104 parking stays unassigned when candidate bays overlap its roof', () => {
  const details = read('site-details');
  assert.equal(details.driveways.filter(d => d.plotId === 'V3-TW1-P104' && d.planNumber === 104).length, 0);
  assert.match(readFileSync('docs/qa/cromwell-104-parking-review.md', 'utf8'),
    /lower outline overlaps the published P104 roof footprint/);
  assert.equal(details.driveways.filter(d => d.plotId === 'V3-TW1-P105').length, 2);
  assert.equal(details.driveways.filter(d => d.plotId === 'V3-TW1-P106').length, 0);
});

test('Cromwell 117–123 retain separate roofs and indicative gardens', () => {
  const details = read('site-details');
  const plots = read('developer-plans').plots;
  for (const n of [117, 118, 119, 120, 121, 122, 123]) {
    const id = 'V3-TW1-P' + n;
    assert.equal(plots.find(p => p.id === id)?.plotNumber, String(n));
    assert.equal(details.gardens.find(g => g.plotId === id)?.reviewStatus, 'indicative');
    assert.deepEqual(details.driveways.filter(b => b.plotId === id).map(b => b.bay).sort(),
      n !== 117 ? [1, 2] : []);
  }
});

test('Cromwell legacy roof identities stay evidence blocked without a plot schedule', () => {
  const report = readFileSync('docs/qa/alignment-batches.md', 'utf8');
  assert.match(report, /The remaining review-blocked roof identities include V3-TW1-BLDG-19 and V3-TW1-BLDG-34/);
  assert.match(report, /BLDG-14, 16, 20, 23, 31, 32 and 36 overlay source roofs near printed labels, but the sheet has no key linking their historic TW1 component IDs to those plot labels/);
  assert.match(report, /### v3-taylor-wimpey-ph1 · review_blocked[\s\S]*V3-TW1-BLDG-14, V3-TW1-BLDG-16, V3-TW1-BLDG-19, V3-TW1-BLDG-20, V3-TW1-BLDG-23, V3-TW1-BLDG-31, V3-TW1-BLDG-32, V3-TW1-BLDG-34, V3-TW1-BLDG-36/);
  assert.match(readFileSync('docs/qa/cromwell-identity-review.md', 'utf8'), /Keep these seven mappings unresolved until an approved schedule/);
  assert.match(report, /Keep their identities and private boundaries unresolved until an approved plot schedule/);
});

test('Cromwell 108–116 is a shared block with no inferred private gardens', () => {
  const plots = read('developer-plans').plots;
  const details = read('site-details');
  const block = plots.find(p => p.id === 'V3-TW1-BLOCK-108-116');
  assert.equal(block?.propertyType, 'Apartments');
  assert.deepEqual(block?.plotNumbers, [108, 109, 110, 111, 112, 113, 114, 115, 116]);
  assert.equal(details.gardens.some(g => g.plotId === block.id), false);
});

test('Cromwell 133 has a roof separate from the 132 and 134 gardens', () => {
  const plots = read('developer-plans').plots;
  const details = read('site-details');
  assert.equal(plots.find(p => p.id === 'V3-TW1-P133')?.plotNumber, '133');
  assert.equal(details.driveways.some(b => b.plotId === 'V3-TW1-P133'), false);
  for (const n of [132, 134, 135]) {
    assert.equal(details.driveways.some(b => b.plotId === `V3-TW1-P${n}`), false);
  }
  assert.match(readFileSync('docs/qa/cromwell-132-135-parking-review.md', 'utf8'),
    /The arrows are not enough to assign parking ownership/);
});
