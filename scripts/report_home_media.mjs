import {readFileSync,writeFileSync} from 'node:fs';
import {homeMediaForPlot} from '../src/data/homeMedia.js';
const plots=['willow-grove-plots','developer-plans'].flatMap(n=>
  JSON.parse(readFileSync('public/data/'+n+'.json','utf8')).plots);
const groups=new Map();
for(const p of plots) {
  if(!p.houseType || /house \(built\/osm\)|house \(under construction\)|^.* house$|affordable|block|parcel|apartment block/i.test(p.houseType)) continue;
  const key=JSON.stringify([p.developer,p.houseType]);
  const row=groups.get(key) || {developer:p.developer,type:p.houseType,total:0,linked:0};
  row.total++;
  if(homeMediaForPlot(p)) row.linked++;
  groups.set(key,row);
}
const rows=[...groups.values()].sort((a,b)=>a.developer.localeCompare(b.developer)||a.type.localeCompare(b.type));
const output=['# Home-type resource coverage','',
  'Publisher links are representative resources. Exact elevations and image reuse rights remain unverified. Generic records are excluded.','',
  '| Developer | Type | Records | Publisher links |','| --- | --- | ---: | ---: |',
  ...rows.map(r=>`| ${r.developer} | ${r.type} | ${r.total} | ${r.linked} |`),''].join('\n');
const path='docs/qa/home-media-coverage.md';
if(process.argv.includes('--check')) {
  if(readFileSync(path,'utf8')!==output) { console.error('Home media coverage is stale'); process.exitCode=1; }
} else writeFileSync(path,output);
