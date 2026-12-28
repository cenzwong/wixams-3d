import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));
test('Brook Meadows block excludes the adjacent yellow roof',()=>{
  const p=read('public/data/developer-plans.json').plots.find(p=>p.id==='V4-BM-BLDG-3');
  const t=read('scripts/developer_plans_locked.json').transforms.bellway_brook_meadows;
  const d=t.a*t.a+t.b*t.b;
  const expected=[[641,631],[695,629],[698,690],[644,692]];
  p.footprint.forEach(([x,z],i)=>{
    const dx=x-t.tx,dz=z-t.ty;
    const u=(t.a*dx+t.b*dz)/d,v=(-t.b*dx+t.a*dz)/d;
    assert.ok(Math.hypot(u-expected[i][0],v-expected[i][1])<0.05);
  });
  assert.match(p.geometryNote,/Plot identity and wall lines unverified/);
});
