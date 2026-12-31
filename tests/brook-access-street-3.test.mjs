import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));
test('Brook Meadows Access Street 3 clears the 18–19 frontage',()=>{
  const t=read('scripts/developer_plans_locked.json').transforms.bellway_parcel4_23_01008;
  const inv=([x,z])=>[(t.a*(x-t.tx)+t.b*(z-t.ty))/(t.a**2+t.b**2),
    (-t.b*(x-t.tx)+t.a*(z-t.ty))/(t.a**2+t.b**2)];
  const roads=read('public/data/town-context.json').roads;
  const i=roads.findIndex(r=>r.id==='bm-kendal-drive');
  assert.ok(i>=0);
  for(const [x,y] of [[648,1090],[820,1058],[954,1041]])
    assert.ok(roads[i].pts.map(inv).some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
  const hits=read('docs/qa/geometry-audit-report.json').carriagewayHits;
  for(const n of [18,19])
    assert.ok(!hits.some(h=>h.id==='V4-BM-BLDG-'+n && h.roadIndex===i),String(n));
});
