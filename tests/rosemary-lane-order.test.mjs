import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));

test('Rosemary Lane south arm follows the source junction without doubling back',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[ (tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2) ];
  const roads=read('public/data/town-context.json').roads.filter(r=>r.name==='Rosemary Lane' && r.alignmentSource);
  const arm=roads.find(r=>r.pts.length===5);
  assert.ok(arm);
  const pts=arm.pts.map(inv);
  for (const [i,expected] of [[1,[1292,331]],[2,[1307,245]],[3,[1308,220]],[4,[1288,190]]]) {
    assert.ok(Math.hypot(pts[i][0]-expected[0],pts[i][1]-expected[1])<2,JSON.stringify(pts));
  }
  assert.ok(pts.slice(1).every((p,i)=>i===0 || p[1]<pts[i][1]));
});

test('Rosemary Lane straight section follows the asphalt and shares its junction',()=>{
  const tf=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const inv=([x,z])=>[(tf.a*(x-tf.tx)+tf.b*(z-tf.ty))/(tf.a**2+tf.b**2),
    (-tf.b*(x-tf.tx)+tf.a*(z-tf.ty))/(tf.a**2+tf.b**2)];
  const roads=read('public/data/town-context.json').roads;
  const main=roads.find(r=>r.name==='Rosemary Lane' && r.pts.length>9);
  assert.ok(main);
  const pts=main.pts.map(inv);
  for(const [x,y] of [[1091,548],[1095,500],[1099,420],[1100,355],[1108,305],[1110,251]]) {
    assert.ok(pts.some(([u,v])=>Math.hypot(u-x,v-y)<2),x+','+y);
  }
  const junction=main.pts[0];
  assert.ok(roads.some(r=>r.name==='Primrose Drive' && r.pts.some(p=>Math.hypot(p[0]-junction[0],p[1]-junction[1])<0.03)));
});
