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

test('Cromwell BLDG-19 and BLDG-34 stay unresolved without a plot schedule', () => {
  const report = readFileSync('docs/qa/alignment-batches.md', 'utf8');
  assert.match(report, /The remaining roof-identity checks are V3-TW1-BLDG-19 and V3-TW1-BLDG-34/);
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
});
