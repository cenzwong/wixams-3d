import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));
test('R8 152–153 access follows the brown strip beyond parking',()=>{
  const t=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[(t.a*(x-t.tx)+t.b*(z-t.ty))/(t.a**2+t.b**2),
    (-t.b*(x-t.tx)+t.a*(z-t.ty))/(t.a**2+t.b**2)];
  const roads=read('public/data/town-context.json').roads;
  const i=roads.findIndex(r=>r.alignmentSource?.includes('indicative access strip'));
  assert.ok(i>=0);
  for(const [x,y] of [[1652,549],[1645,590],[1625,620],[1605,643]])
    assert.ok(roads[i].pts.map(inv).some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
  const hits=read('docs/qa/geometry-audit-report.json').carriagewayHits;
  for(const n of [152,153])
    assert.ok(!hits.some(h=>h.id==='V2-BARRATT-'+n && h.roadIndex===i),String(n));
});
