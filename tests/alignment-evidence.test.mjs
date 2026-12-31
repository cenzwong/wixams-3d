import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';

test('Cromwell evidence separates garages, shared blocks and unknown boundaries', () => {
  const report = readFileSync('docs/qa/alignment-batches.md', 'utf8');
  for (const id of ['V3-TW1-BLDG-6','V3-TW1-BLDG-27','V3-TW1-BLDG-30']) {
    assert.ok(report.includes(`| ${id} | Ancillary | Roof reviewed | Not applicable | Not applicable |`));
  }
  for (const id of ['V3-TW1-P101','V3-TW1-P133']) {
    assert.ok(report.includes(`| ${id} | Residential | Indicative roof | Boundary unverified | Unassigned |`));
  }
  assert.match(report, /\| V3-TW1-P102 \| Residential \| Indicative roof \| Boundary unverified \| 2 marked spaces \| \[Taylor Wimpey — Cromwell Place Phase 1 Site Plan\]\(https:\/\/www\.taylorwimpey\.co\.uk\/new-homes\/wixams\/cromwell-place-at-wixams\) \|/);
  const details = JSON.parse(readFileSync('public/data/site-details.json'));
  assert.equal(details.driveways.filter(d => d.plotId === 'V3-TW1-P102' && d.bay != null).length, 2);
  assert.ok(report.includes('| V3-TW1-BLOCK-108-116 | Shared block · 9 units |'));
});

test('plan evidence coverage accounts for every published record', () => {
  const report = readFileSync('docs/qa/alignment-batches.md', 'utf8');
  const table = report.split('## Evidence coverage by plan')[1].split('\n\n')[2];
  const rows = table.split('\n').filter(line => line.startsWith('|')).slice(2);
  const plots = [
    ...JSON.parse(readFileSync('public/data/willow-grove-plots.json')).plots,
    ...JSON.parse(readFileSync('public/data/developer-plans.json')).plots
  ];
  assert.equal(rows.length, new Set(plots.map(p => p.sitePlanId || p.parcel || 'Unassigned')).size);
  assert.equal(rows.reduce((sum, line) => sum + Number(line.split('|')[2].trim()), 0), plots.length);
});

test('queue statuses account for every record and keep garages ancillary', () => {
  const report = readFileSync('docs/qa/alignment-batches.md', 'utf8');
  const queue = report.split('| Plan or parcel | Records |')[1].split('\n\n')[0];
  const rows = queue.split('\n').filter(line => line.startsWith('|')).slice(2);
  for (const line of rows) {
    const cells = line.split('|').slice(1, -1).map(value => value.trim());
    const total = Number(cells[1]);
    const classified = cells.slice(2).reduce((sum, count) => sum + Number(count), 0);
    assert.equal(classified, total, `${cells[0]} queue statuses`);
  }

  const garageRows = rows.filter(line => line.includes('v3-taylor-wimpey-ph1'));
  assert.equal(garageRows.length, 1);
  assert.match(garageRows[0], /\| 69 \| 33 \| 13 \| 0 \| 3 \| 8 \| 9 \| 3 \|/);
  const details = JSON.parse(readFileSync('public/data/site-details.json'));
  const plots = [
    ...JSON.parse(readFileSync('public/data/willow-grove-plots.json')).plots,
    ...JSON.parse(readFileSync('public/data/developer-plans.json')).plots
  ];
  const ancillary = plots.filter(p => ['Garage', 'GarageBlock'].includes(p.propertyType));
  assert.equal(ancillary.length, 3);
  const section = report.split('### v3-taylor-wimpey-ph1 · ancillary')[1].split('\n### ')[0];
  for (const plot of ancillary) {
    assert.ok(section.includes(plot.id), `${plot.id} appears in ancillary queue`);
    assert.equal(details.gardens.some(
      g => g.plotId === plot.id && g.reviewStatus === 'indicative'
    ), false, `${plot.id} has no indicative residential garden task`);
  }
  assert.equal(details.gardens.find(g => g.id === 'GDN-844')?.reviewStatus, 'unverified');
});

test('unpublished garden references remain visible for reconciliation', () => {
  const report = readFileSync('docs/qa/alignment-batches.md', 'utf8');
  const details = JSON.parse(readFileSync('public/data/site-details.json'));
  const plots = ['willow-grove-plots','developer-plans'].flatMap(
    name => JSON.parse(readFileSync('public/data/' + name + '.json')).plots
  );
  const ids = new Set(plots.map(p => p.id));
  for (const g of details.gardens.filter(g => g.plotId && !ids.has(g.plotId))) {
    assert.ok(report.includes(`- ${g.id} → ${g.plotId} (${g.reviewStatus ?? 'unknown'})`));
  }
});

test('Cromwell 133 replacement remains a roof-only candidate', () => {
  const report = readFileSync('docs/qa/alignment-batches.md', 'utf8');
  assert.ok(report.includes('Candidate V3-TW1-BLDG-24 → V3-TW1-P133 · roof replacement only; garden boundary unverified.'));
  const plots = JSON.parse(readFileSync('public/data/developer-plans.json')).plots;
  assert.ok(plots.some(p => p.id === 'V3-TW1-P133'));
  assert.ok(!plots.some(p => p.id === 'V3-TW1-BLDG-24'));
});

test('unpublished garden references cannot be displayed as indicative', () => {
  const details = JSON.parse(readFileSync('public/data/site-details.json'));
  const plots = ['willow-grove-plots','developer-plans'].flatMap(
    name => JSON.parse(readFileSync('public/data/' + name + '.json')).plots
  );
  const ids = new Set(plots.map(p => p.id));
  const dangling = details.gardens.filter(
    g => g.reviewStatus === 'indicative' && (!g.plotId || !ids.has(g.plotId))
  );
  assert.deepEqual(dangling.map(g => g.id), []);
});
