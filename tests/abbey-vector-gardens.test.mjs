import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import {plotOptions} from '../src/data/locationNavigation.js';
import {budgetResults,searchAll} from '../src/data/filters.js';
import {houseTypeDisplayLabel,plotDisplayLabel} from '../src/data/plotLabels.js';
import {homeMediaForPlot} from '../src/data/homeMedia.js';
const read = p => JSON.parse(readFileSync(p, 'utf8'));

test('Abbey landmark plots remain flat boundaries pending roof verification', () => {
  const plots = read('public/data/developer-plans.json').plots
    .filter(p => p.sitePlanId === 'v3-abbey-royal-gardens-svg');
  const details = read('public/data/site-details.json');
  const audit = read('docs/qa/geometry-audit-report.json');
  assert.equal(plots.length, 151);
  assert.ok(plots.every(p => p.geometryAccuracy === 'site_plan_plot_boundary'));
  assert.ok(!details.gardens.some(g => g.id.startsWith('GDN-ABBEY-')));
  const ids = new Set(plots.map(p => p.id));
  assert.ok(!audit.carriagewayHits.some(h => ids.has(h.id)));
  assert.ok(!audit.genuineOverlaps?.some?.(h => ids.has(h.id)));
});

test('Abbey SVG plot IDs and publisher plot-type matches are shown without ordinal confusion', () => {
  const plots = read('public/data/developer-plans.json').plots
    .filter(p => p.sitePlanId === 'v3-abbey-royal-gardens-svg');
  const plot29 = plots.find(p => p.plotNumber === '29');
  const gascoyne = plots.filter(p => ['27','39'].includes(p.plotNumber));
  const grouped = plots.find(p => p.plotIdentityStatus === 'shared_outline_multiple_plot_ids');
  assert.ok(plot29);
  assert.notEqual(plot29.plotOutlineIndex, 29);
  assert.equal(plot29.houseType, 'The Usher A');
  assert.equal(plot29.bedrooms, 2);
  assert.equal(plot29.houseTypeIdentityStatus, 'developer_page_plot_match');
  assert.equal(plotDisplayLabel(plot29), 'Plot 29');
  assert.equal(houseTypeDisplayLabel(plot29), 'The Usher A');
  assert.equal(homeMediaForPlot(plot29).url, plot29.houseTypeSourceUrl);
  assert.equal(searchAll('29', [plot29], {features:[]})[0].item, plot29);
  assert.ok(grouped);
  assert.equal(grouped.plotNumber, null);
  assert.match(plotDisplayLabel(grouped), /Shared site-plan outline · plots/);
  assert.match(houseTypeDisplayLabel(grouped), /unverified/);
  assert.equal(searchAll('220', [grouped], {features:[]}).length, 0);
  const picker = plotOptions([plot29, grouped]);
  assert.match(picker, />Plot 29 · The Usher A/);
  assert.match(picker, /Shared site-plan outline/);
  const mapped = plots.filter(p => p.houseTypeIdentityStatus === 'developer_page_plot_match');
  assert.equal(mapped.length, 30);
  assert.equal(mapped.filter(p => Number.isInteger(p.bedrooms)).length, 26);
  assert.equal(gascoyne.length, 2);
  assert.ok(gascoyne.every(p => p.houseType === 'The Gascoyne' && p.bedrooms === 2));
  assert.ok(gascoyne.every(p => p.propertyType === 'Coach House' && p.salesStatus === 'sold'));
  assert.ok(gascoyne.every(p => p.salesObservedAt === '2026-12-31' && p.price == null));
  assert.ok(gascoyne.every(p => p.houseTypeSourceObservedAt === '2026-12-31'));
  assert.ok(gascoyne.every(p => p.houseTypeSourceUrl === 'https://www.abbeynewhomes.co.uk/developments/royal-gardens/housetypes/rg-the-gascoyne/'));
  const bedroomResults = budgetResults(plots, {developer:'Abbey New Homes', bedrooms:'2'});
  assert.equal(bedroomResults.rows.length, 13);
  assert.equal(bedroomResults.unclassifiedBedrooms, 125);
  assert.deepEqual(bedroomResults.rows.map(r => Number(r.plot.plotNumber)).sort((a,b) => a-b),
    [19,21,27,28,29,39,60,76,116,119,121,129,134]);
  const plot29Ask = bedroomResults.rows.find(r => r.plot.plotNumber === '29');
  assert.equal(plot29Ask.plot.price, 365000);
  assert.equal(plot29Ask.plot.priceBasis, 'listed_plot_price');
  assert.equal(plot29Ask.plot.salesStatus, 'available');
  assert.equal(plot29Ask.plot.salesObservedAt, '2026-12-31');
  const myrtlePlots = plots.filter(p => ['60','134'].includes(p.plotNumber));
  assert.equal(myrtlePlots.length, 2);
  assert.ok(myrtlePlots.every(p => p.salesStatus === 'sold' && p.salesObservedAt === '2026-12-31'));
  const fiveBedroomAsks = budgetResults(plots, {developer:'Abbey New Homes', bedrooms:'5'}).rows
    .map(r => r.plot.price).filter(Number.isInteger).sort((a,b) => a-b);
  assert.deepEqual(fiveBedroomAsks, [600000,605000]);
  const threeBedroomAsks = budgetResults(plots, {developer:'Abbey New Homes', bedrooms:'3'}).rows
    .map(r => r.plot.price).filter(Number.isInteger);
  assert.deepEqual(threeBedroomAsks, [400000]);
  const plot206 = mapped.find(p => p.plotNumber === '206');
  assert.equal(plot206.houseType, 'The Stewart');
  assert.equal(plot206.bedrooms, 5);
  assert.equal(plot206.propertyType, 'House');
  assert.equal(plot206.unitCount, 1);
  assert.equal(homeMediaForPlot(plot206).url, plot206.houseTypeSourceUrl);
  const plot136 = mapped.find(p => p.plotNumber === '136');
  assert.equal(plot136.houseType, 'The Maple');
  assert.equal(plot136.bedrooms, 1);
  assert.equal(plot136.propertyType, 'Apartments');
  assert.equal(plot136.unitCount, 1);
  const plot15 = mapped.find(p => p.plotNumber === '15');
  assert.equal(plot15.houseType, 'The Pembroke');
  assert.equal(plot15.bedrooms, null);
  const plot18 = mapped.find(p => p.plotNumber === '18');
  assert.equal(plot18.salesStatus, 'available');
  assert.equal(plot18.price, 605000);
  assert.equal(plot18.priceBasis, 'listed_plot_price');
  assert.equal(plot18.salesObservedAt, '2026-12-30');
  assert.equal(plot18.priceSourceUrl, plot18.houseTypeSourceUrl);
  assert.equal(mapped.find(p => p.plotNumber === '33').price, 600000);
  assert.equal(mapped.find(p => p.plotNumber === '209').price, 400000);
  assert.equal(mapped.find(p => p.plotNumber === '61').price, 240000);
  assert.equal(mapped.find(p => p.plotNumber === '62').price, 240000);
  assert.equal(mapped.find(p => p.plotNumber === '136').salesStatus, 'sold');
});
