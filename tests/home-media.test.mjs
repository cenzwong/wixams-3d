import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { homeMediaForPlot } from '../src/data/homeMedia.js';
import { homeMediaMarkup } from '../src/ui/homeMediaMarkup.js';
import { homeMediaCoverage, coverageMarkdown } from '../scripts/build_home_media_coverage.mjs';

const { plots } = JSON.parse(readFileSync(new URL('../public/data/developer-plans.json', import.meta.url)));
const willowPlots = JSON.parse(readFileSync(new URL('../public/data/willow-grove-plots.json', import.meta.url))).plots;
test('verified Greenway types link to publisher in the correct phase', () => {
  const matches = plots.filter(p=>p.sitePlanId==='v3-tilia-hopkins-greenway-view-2025' && ['Hollingford House (9 Apartments)','The Wickmere','The Hartwood'].includes(p.houseType) && homeMediaForPlot(p));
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

test('publisher resource cards expose credit, access status and source page safely', () => {
  const media = homeMediaForPlot({
    developer: 'Barratt Homes', houseType: 'Norbury', sitePlanId: 'v2-barratt-31-1b-sales'
  });
  const html = homeMediaMarkup(media);
  assert.match(html, /Credit: Barratt Homes · Publisher link only/);
  assert.match(html, /Standard floor plans and illustrative images/);
  assert.match(html, /rel="noopener noreferrer"/);
  assert.equal(homeMediaMarkup({ url: 'https://example.test', label: '<script>', credit: 'A&B' }).includes('<script>'), false);
  assert.equal(homeMediaMarkup(null), '');
});

test('Norbury links are restricted to the Barratt sales sheets',()=>{
  const p={developer:'Barratt Homes',houseType:'Norbury',sitePlanId:'v2-barratt-31-1b-sales'};
  assert.match(homeMediaForPlot(p).url,/barratthomes.co.uk/);
  assert.equal(homeMediaForPlot({...p,developer:'David Wilson Homes'}),null);
  assert.equal(homeMediaForPlot({...p,sitePlanId:'other'}),null);
});

test('DWH resources match developer and phase, without claiming an elevation',()=>{
  for (const houseType of ['Kennett','Greenwood','Holden','Ingleby','Wilford','Archford','Avondale','Bradgate','Hadley','Kirkdale']) {
    const p={developer:'David Wilson Homes',houseType,sitePlanId:'v2-dwh-barratt-parcel31-ph1'};
    assert.match(homeMediaForPlot(p).url,/^https:\/\/www\.dwh\.co\.uk\/range\//);
    assert.equal(homeMediaForPlot({...p,developer:'Barratt Homes'}),null);
  }
});

test('Barratt type links do not leak to other developers',()=>{
  const p={developer:'Barratt Homes',houseType:'Alderney',sitePlanId:'v2-barratt-r8r9-2025-sales'};
  assert.match(homeMediaForPlot(p).url,/barratthomes.co.uk/);
  assert.equal(homeMediaForPlot({...p,developer:'David Wilson Homes'}),null);
});

test('Greenway representative pages remain scoped to the matching developer',()=>{
  const p={developer:'Tilia Homes',houseType:'The Bideford',sitePlanId:'v3-tilia-hopkins-greenway-view-2025'};
  assert.match(homeMediaForPlot(p).url,/tiliahomes.co.uk/);
  assert.equal(homeMediaForPlot({...p,developer:'Hopkins Homes'}),null);
});

test('Brook Meadows resources remain scoped to Bellway',()=>{
  const p={developer:'Bellway Homes',houseType:'The Arkwright',sitePlanId:'v4-bellway-brook-meadows-2026'};
  assert.match(homeMediaForPlot(p).url,/bellway.co.uk/);
  assert.equal(homeMediaForPlot({...p,sitePlanId:'other'}),null);
});


test('additional Barratt references stay within the mapped developer and sales plans',()=>{
  for(const houseType of ['Camberley','Hale','Hesketh','Ennerdale','Queensville','Ashburton','Alnmouth','Alverton','Bewdley','Brentford','Derwent','Haversham','Lutterworth','Marlowe','Lamberton','Richmond']) {
    const p={developer:'Barratt Homes',houseType,sitePlanId:'v2-barratt-r8r9-2025-sales'};
    assert.match(homeMediaForPlot(p).url,/barratthomes.co.uk/);
    assert.equal(homeMediaForPlot({...p,sitePlanId:'other'}),null);
    assert.equal(homeMediaForPlot({...p,developer:'David Wilson Homes'}),null);
  }
});

test('DWH plot references retain their developer and phase restrictions',()=>{
  for(const houseType of ['Bayswater','Belstead','Blyford','Buckingham','Cannington','Easthorpe','Exeter','Fairway','Hereford','Hertford','Manning','Moreton','Parkin']) {
    const p={developer:'David Wilson Homes',houseType,sitePlanId:'v2-dwh-willow-grove'};
    assert.match(homeMediaForPlot(p).url,/^https:\/\/www\.dwh\.co\.uk\/new-homes\//);
    assert.equal(homeMediaForPlot({...p,sitePlanId:'other'}),null);
  }
});

test('additional Greenway resources match both developer and type',()=>{
  for(const [developer,houseType] of [
    ['Hopkins Homes','The Appleton'],['Hopkins Homes','The Chappel'],
    ['Hopkins Homes','The Gosfield'],['Hopkins Homes','The Hopton'],
    ['Tilia Homes','The Lingwood'],['Tilia Homes','The Moulton']
  ]) {
    const p={developer,houseType,sitePlanId:'v3-tilia-hopkins-greenway-view-2025'};
    assert.ok(homeMediaForPlot(p)?.url);
    assert.equal(homeMediaForPlot({...p,sitePlanId:'other'}),null);
  }
});

test('home media report explains reviewed publisher gaps without substituting unrelated images',()=>{
  const report = coverageMarkdown(homeMediaCoverage([...plots, ...willowPlots]));
  assert.match(report, /## Reviewed unlinked groups/);
  assert.match(report, /Barratt Homes \| Oxford \| 2 \|/);
  assert.match(report, /David Wilson Homes \| Wixams Falkirk \| 1 \|/);
  assert.match(report, /Taylor Wimpey \| Cromwell Place ancillary building \| 3 \|/);
  assert.match(report, /do not substitute another Barratt home/);
  assert.match(report, /no matching apartment resource was found/);
  assert.match(report, /garages, not residential home types/);
});
