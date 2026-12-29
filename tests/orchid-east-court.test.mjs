import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));
test('Orchid east-west court follows the brown strip below the roofs',()=>{
 const t=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
 const inv=([x,z])=>[(t.a*(x-t.tx)+t.b*(z-t.ty))/(t.a**2+t.b**2),(-t.b*(x-t.tx)+t.a*(z-t.ty))/(t.a**2+t.b**2)];
 const roads=read('public/data/town-context.json').roads;
 const r=roads.find(r=>r.alignmentSource?.includes('indicative court centreline'));
 assert.ok(r);
 for(const [x,y] of [[671,766],[803,780],[918,775]])
  assert.ok(r.pts.map(inv).some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
 const hits=read('docs/qa/geometry-audit-report.json').carriagewayHits;
 for(const n of [189,190,191,192,193])
  assert.ok(!hits.some(h=>h.id==='V2-BARRATT-'+n && h.roadIndex===roads.indexOf(r)),String(n));
});
