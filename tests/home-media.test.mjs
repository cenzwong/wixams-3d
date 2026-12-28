import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { homeMediaForPlot } from '../src/data/homeMedia.js';

const { plots } = JSON.parse(readFileSync(new URL('../public/data/developer-plans.json', import.meta.url)));
test('verified Greenway types link to publisher in the correct phase', () => {
  const matches = plots.filter(homeMediaForPlot);
  assert.equal(matches.length, 10);
  assert.ok(matches.some(p => p.id === 'GV-APT-HOLLINGFORD'));
  assert.ok(matches.every(p => homeMediaForPlot(p).url.startsWith('https://www.hopkinshomes.co.uk/')));
});
test('same number or name elsewhere cannot inherit media', () => {
  const plot = plots.find(p => p.id === 'V3-GW-TILIA-129');
  assert.ok(homeMediaForPlot(plot));
  for (const change of [{ developer: 'Hopkins Homes' }, { sitePlanId: 'other' },
    { houseType: 'The Hartwood' }, { plotNumber: '130' }]) {
    assert.equal(homeMediaForPlot({ ...plot, ...change }), null);
  }
  assert.equal(homeMediaForPlot(null), null);
});

test('Norbury links are restricted to the Barratt sales sheets',()=>{
  const p={developer:'Barratt Homes',houseType:'Norbury',sitePlanId:'v2-barratt-31-1b-sales'};
  assert.match(homeMediaForPlot(p).url,/barratthomes.co.uk/);
  assert.equal(homeMediaForPlot({...p,developer:'David Wilson Homes'}),null);
  assert.equal(homeMediaForPlot({...p,sitePlanId:'other'}),null);
});
