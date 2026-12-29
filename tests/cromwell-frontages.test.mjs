import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = name => JSON.parse(readFileSync(new URL('../public/data/' + name + '.json', import.meta.url)));
test('Cromwell Phase 1 frontages retain separate source-numbered bays and indicative gardens', () => {
  const details = read('site-details');
  for (const [number, id] of [[150, 'V3-TW1-BLDG-1'], [124, 'V3-TW1-BLDG-8']]) {
    const garden = details.gardens.find(g => g.id === 'GDN-TW1-' + number);
    assert.equal(garden.plotId, id);
    assert.equal(garden.reviewStatus, 'indicative');
    assert.equal(garden.sourceSheet, 'taylor_wimpey_cromwell_ph1.jpg');
    assert.equal(garden.planNumber, number);
    assert.deepEqual(details.driveways.filter(b => b.plotId === id && b.planNumber === number)
      .map(b => b.bay).sort(), [1, 2]);
  }
});
