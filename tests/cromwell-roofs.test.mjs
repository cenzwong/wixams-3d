import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));
const plots=read('public/data/developer-plans.json').plots;
const tf=read('scripts/developer_plans_locked.json').transforms.taylor_wimpey_ph2;
function pixel([x,z]) {
  const dx=x-tf.tx,dz=z-tf.ty,d=tf.a*tf.a+tf.b*tf.b;
  return [(tf.a*dx+tf.b*dz)/d,(-tf.b*dx+tf.a*dz)/d];
}
test('Cromwell Phase 2 roof traces follow the reviewed source outlines',()=>{
  const expected={
    27:[[1171,875],[1222,865],[1231,909],[1179,919]],
    31:[[1156,923],[1175,919],[1183,957],[1164,961]]
  };
  for(const [n,points] of Object.entries(expected)) {
    const p=plots.find(p=>p.id==='V3-TW2-BLDG-'+n);
    assert.match(p.geometryNote,/Component identity and walls unverified/);
    const actual=p.footprint.map(pixel);
    points.forEach(([x,y],i)=>assert.ok(Math.hypot(actual[i][0]-x,actual[i][1]-y)<0.05));
  }
});
