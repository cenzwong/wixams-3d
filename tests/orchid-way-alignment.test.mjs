import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));

test('Orchid Way follows the reviewed court frontage and retains its transition',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2)];
  const roads=read('public/data/town-context.json').roads.filter(r=>r.name==='Orchid Way');
  const points=roads.flatMap(r=>r.pts).map(inv);
  for(const [x,y] of [[917,564],[920,632],[918,775],[920,815],[920,939],[916,981],[895,1002]])
    assert.ok(points.some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
  const details=read('public/data/site-details.json');
  for(const n of [189,190,191,192,193]){
    const id='V2-BARRATT-'+n;
    assert.deepEqual(details.driveways.filter(b=>b.plotId===id && b.bay).map(b=>b.bay).sort(),[1,2],id);
  }
});
