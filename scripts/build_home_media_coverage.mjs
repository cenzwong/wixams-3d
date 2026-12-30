import { readFileSync, writeFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { homeMediaForPlot } from '../src/data/homeMedia.js';

const compare = (a,b) => a < b ? -1 : a > b ? 1 : 0;
const cell = value => String(value ?? '').replaceAll('|','\\|').replaceAll('\n',' ');

const reviewedUnlinked = new Map([
  ['Barratt Homes|Oxford', {
    reason: 'Two Willow Grove plot records are named Oxford, but the current search did not surface an accessible first-party type page for this exact home. Keep the existing plot links as evidence; do not substitute another Barratt home.',
    url: 'https://www.barratthomes.co.uk/new-homes/dev001355-willow-grove/'
  }],
  ['David Wilson Homes|Wixams Falkirk', {
    reason: 'This mapped record is a two-bedroom apartment group. Its old plot page resolves to the current Willow Grove overview, which lists three-, four- and five-bedroom homes; no matching apartment resource was found.',
    url: 'https://www.dwh.co.uk/new-homes/dev001897-willow-grove/'
  }],
  ['Taylor Wimpey|Cromwell Place ancillary building', {
    reason: 'These three records are garages, not residential home types. They need no house-image resource.',
    url: 'https://www.taylorwimpey.co.uk/new-homes/wixams/cromwell-place-at-wixams'
  }],
]);

export function homeMediaCoverage(plots) {
  const groups = new Map();
  for (const plot of plots) {
    // Planning blocks and generic tenure labels do not identify a house type.
    if (!plot.houseType || !plot.developer || plot.isProposed ||
        /\((?:Built\/OSM|Under Construction)\)|^Affordable (?:Home|Apartments)\b/i.test(plot.houseType) ||
        /(?:^| )(?:house|houses|apartments|block|blocks|semi\s*\/\s*terrace)$/i.test(plot.houseType)) continue;
    const variant = plot.elevationVariant || null;
    const key = JSON.stringify([plot.developer, plot.houseType, variant]);
    if (!groups.has(key)) groups.set(key, {
      developer:plot.developer, type:plot.houseType, variant, plots:0, linked:0,
      resources:new Map()
    });
    const group = groups.get(key);
    group.plots++;
    const media = homeMediaForPlot(plot);
    if (!media) continue;
    group.linked++;
    group.resources.set(media.url, {url:media.url, credit:media.credit, rights:media.rights});
  }
  return [...groups.values()].sort((a,b) =>
    compare(a.developer,b.developer) || compare(a.type,b.type) || compare(a.variant || '',b.variant || '')
  ).map(g => ({...g, resources:[...g.resources.values()].sort((a,b)=>compare(a.url,b.url))}));
}

export function coverageMarkdown(groups) {
  const linked = groups.filter(g=>g.linked > 0).length;
  const lines = [
    '# Home type resource coverage', '',
    'Generated from mapped, non-proposed plots and the publisher-link catalogue. Links are representative resources. Exact plot elevations and image reuse rights remain unverified. A missing variant means the dataset does not identify it.', '',
    `Named developer/type/variant groups: ${groups.length}. Groups with at least one publisher link: ${linked}.`, '',
    '| Developer | Type | Variant | Linked plots | Publisher resources |',
    '| --- | --- | --- | ---: | --- |'
  ];
  for (const g of groups) {
    const links=g.resources.map(r=>`[${cell(r.credit)}](${r.url}) · ${cell(r.rights)}`).join('<br>') || 'No catalogue link';
    lines.push(`| ${cell(g.developer)} | ${cell(g.type)} | ${cell(g.variant || 'Unknown')} | ${g.linked}/${g.plots} | ${links} |`);
  }
  const reviewed = groups.filter(g => g.linked === 0 && reviewedUnlinked.has(`${g.developer}|${g.type}`));
  if (reviewed.length) {
    lines.push('', '## Reviewed unlinked groups', '',
      'These gaps have been checked against the current publisher pages. Keep them unlinked until an exact, suitable resource is available.', '',
      '| Developer | Type | Plots | Review |', '| --- | --- | ---: | --- |');
    for (const g of reviewed) {
      const note = reviewedUnlinked.get(`${g.developer}|${g.type}`);
      lines.push(`| ${cell(g.developer)} | ${cell(g.type)} | ${g.plots} | ${cell(note.reason)} [Publisher page](${note.url}) |`);
    }
  }
  return lines.join('\n') + '\n';
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const read = path => JSON.parse(readFileSync(path,'utf8')).plots;
  const plots = [...read('public/data/willow-grove-plots.json'), ...read('public/data/developer-plans.json')];
  writeFileSync('docs/qa/home-media-coverage.md', coverageMarkdown(homeMediaCoverage(plots)));
}
