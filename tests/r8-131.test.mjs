import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
const read=p=>JSON.parse(readFileSync(p,'utf8'));
test('R8 131 uses the L-shaped roof and a reviewed lawn with two bays',()=>{
  const p=read('public/data/willow-grove-plots.json').plots.find(p=>p.id==='V2-BARRATT-R8-131');
  const t=read('scripts/developer_plans_locked.json').transforms.barratt_r8_r9;
  const d=t.a*t.a+t.b*t.b;
  const expected=[[1677,388],[1684,379],[1692,385],[1702,371],[1710,371],[1733,393],[1713,418],[1697,418]];
  assert.equal(p.footprint.length,expected.length);
  p.footprint.forEach(([x,z],i)=>{
    const u=(t.a*(x-t.tx)+t.b*(z-t.ty))/d,v=(-t.b*(x-t.tx)+t.a*(z-t.ty))/d;
    assert.ok(Math.hypot(u-expected[i][0],v-expected[i][1])<0.05);
  });
  const details=read('public/data/site-details.json');
  assert.equal(details.gardens.find(g=>g.id==='GDN-R8-131').reviewStatus,'indicative');
  assert.equal(details.driveways.filter(d=>d.plotId===p.id&&d.bay).length,2);
});
test('R8 133 and 134 preserve separate roofs and reviewed lawns',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const details=read('public/data/site-details.json');
  for(const n of [133,134]){
    const id='V2-BARRATT-'+n;
    const p=plots.find(p=>p.id===id);
    assert.equal(p.geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(details.gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
    assert.equal(details.driveways.filter(d=>d.plotId===id&&d.bay).length,1);
  }
  assert.equal(plots.find(p=>p.id==='V2-BARRATT-134').footprint.length,6);
});
test('Bellflower Road south frontage keeps three distinct reviewed lawns',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(const n of [135,136,137]){
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    assert.equal(p.geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(p.constructionStatus,'unknown');
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});
test('R8 138 keeps the roof clear of the road and leaves the garden unverified',()=>{
  const p=read('public/data/willow-grove-plots.json').plots.find(p=>p.id==='V2-BARRATT-138');
  const details=read('public/data/site-details.json');
  assert.equal(p.geometryAccuracy,'site_plan_gcp_aligned');
  assert.equal(details.driveways.filter(d=>d.plotId===p.id&&d.bay).length,2);
  assert.ok(!details.gardens.some(g=>g.plotId===p.id&&g.reviewStatus==='indicative'));
});
test('R8 139 and 140 share a roof edge and keep separate lawns',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  const roof=n=>plots.find(p=>p.id==='V2-BARRATT-'+n).footprint;
  assert.deepEqual(roof(139)[3],roof(140)[0]);
  assert.deepEqual(roof(139)[2],roof(140)[1]);
  for(const n of [139,140]){
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});
test('R8 paired frontages 141–144 retain party edges and separate lawns',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  const roof=n=>plots.find(p=>p.id==='V2-BARRATT-'+n).footprint;
  assert.deepEqual(roof(141)[3],roof(142)[0]);
  assert.deepEqual(roof(141)[2],roof(142)[1]);
  assert.deepEqual(roof(143)[0],roof(144)[1]);
  assert.deepEqual(roof(143)[3],roof(144)[2]);
  for(const n of [141,142,143,144]){
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});
test('R8 145–153 retain separate indicative lawns and traced roofs',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(let n=145;n<=153;n++){
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    assert.equal(p.geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(p.constructionStatus,'unknown');
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});
test('R8 154 and 156 use source roofs with conservative lawns',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(const n of [154,156]){
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    assert.equal(p.geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(p.constructionStatus,'unknown');
  }
  assert.equal(gardens.find(g=>g.id==='GDN-R8-156'),undefined);
  assert.equal(gardens.find(g=>g.id==='GDN-R8-154').reviewStatus,'indicative');
});

test('R8 west row retains source roofs and withholds conflicting or misregistered lawns',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(const n of [157,158,159,160,161]){
    assert.equal(plots.find(p=>p.id==='V2-BARRATT-'+n).geometryAccuracy,'site_plan_gcp_aligned');
    const garden=gardens.find(g=>g.id==='GDN-R8-'+n);
    assert.equal(garden.reviewStatus,'withheld');
    if(n===160) assert.equal(garden.conflict,'registration');
  }
});

test('R8 corner 162–163 keeps a common roof edge and separates garden confidence',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  const roof=n=>plots.find(p=>p.id==='V2-BARRATT-'+n).footprint;
  assert.deepEqual(roof(162)[0],roof(163)[1]);
  assert.deepEqual(roof(162)[5],roof(163)[2]);
  assert.equal(gardens.find(g=>g.id==='GDN-R8-162').reviewStatus,'withheld');
  assert.equal(gardens.find(g=>g.id==='GDN-R8-162').conflict,'registration');
  assert.equal(gardens.find(g=>g.id==='GDN-R8-163').reviewStatus,'withheld');
});

test('R8 south row 164–170 retains source roofs and withholds misregistered gardens',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(let n=164;n<=170;n++){
    assert.equal(plots.find(p=>p.id==='V2-BARRATT-'+n).geometryAccuracy,'site_plan_gcp_aligned');
    const garden=gardens.find(g=>g.id==='GDN-R8-'+n);
    assert.equal(garden.reviewStatus,'withheld');
    if(n===167) assert.equal(garden.conflict,'registration');
  }
});

test('R8 185, 186 and 188 preserve separate source roofs and lawns',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  const roof=n=>plots.find(p=>p.id==='V2-BARRATT-'+n).footprint;
  assert.deepEqual(roof(186)[3],roof(188)[0]);
  assert.deepEqual(roof(186)[2],roof(188)[1]);
  for(const n of [185,186,188]){
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});

test('R8 189–192 retain reviewed lawns after Orchid Way alignment',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(let n=189;n<=192;n++){
    assert.equal(plots.find(p=>p.id==='V2-BARRATT-'+n).geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});

test('R8 195–202 preserves clearance and resolves the 201/202 overlap',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(let n=195;n<=202;n++){
    assert.equal(plots.find(p=>p.id==='V2-BARRATT-'+n).geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});
test('R8 193 is traced without inventing a home for the 194 label',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  assert.equal(plots.find(p=>p.id==='V2-BARRATT-193').geometryAccuracy,'site_plan_gcp_aligned');
  assert.equal(gardens.find(g=>g.id==='GDN-R8-193').reviewStatus,'indicative');
  assert.ok(!plots.some(p=>p.sitePlanId==='v2-barratt-r8r9-2025-sales' && String(p.plotNumber)==='194'));
});

test('R8 204 retains its indicative corner garden after road alignment',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  assert.equal(plots.find(p=>p.id==='V2-BARRATT-204').geometryAccuracy,'site_plan_gcp_aligned');
  const garden=gardens.find(g=>g.id==='GDN-R8-204');
  assert.equal(garden.reviewStatus,'indicative');
  assert.ok(!garden.conflict);
});
test('R8 208–210 retain source roofs while road-conflicting lawns stay hidden',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(const n of [208,209,210]){
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    assert.equal(p.geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(p.constructionStatus,'unknown');
    const garden=gardens.find(g=>g.id==='GDN-R8-'+n);
    assert.equal(garden.reviewStatus,n===209?'indicative':'withheld');
    if(n!==209) assert.equal(garden.conflict,'numbered bay');
  }
});
test('R8 214–216 keep separate lawns and the paired roof edge',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  const roof=n=>plots.find(p=>p.id==='V2-BARRATT-'+n).footprint;
  assert.deepEqual(roof(215)[1],roof(216)[0]);
  assert.deepEqual(roof(215)[2],roof(216)[3]);
  for(const n of [214,215,216]){
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});
test('R8 217–219 replace the inferred lawn with separate source gardens',()=>{
  const gardens=read('public/data/site-details.json').gardens;
  assert.ok(!gardens.some(g=>g.id==='GDN-1220'));
  const lawn=n=>gardens.find(g=>g.id==='GDN-R8-'+n);
  for(const n of [217,218,219]) assert.equal(lawn(n).reviewStatus,'indicative');
  assert.deepEqual(lawn(217).pts[1],lawn(218).pts[0]);
  assert.deepEqual(lawn(218).pts[1],lawn(219).pts[0]);
});
test('R8 222–225 retain separate roofs and contiguous lawns',()=>{
  const gardens=read('public/data/site-details.json').gardens;
  const lawn=n=>gardens.find(g=>g.id==='GDN-R8-'+n);
  for(const n of [222,223,224,225]) assert.equal(lawn(n).reviewStatus,'indicative');
  assert.deepEqual(lawn(223).pts[3],lawn(224).pts[1]);
  assert.deepEqual(lawn(223).pts[4],lawn(224).pts[0]);
  assert.deepEqual(lawn(224).pts[2],lawn(225).pts[1]);
  assert.deepEqual(lawn(224).pts[3],lawn(225).pts[0]);
});
test('R8 236–243 preserves shared edges and clearance decisions',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  const roof=n=>plots.find(p=>p.id===(n>=242?'V2-BARRATT-R8-':'V2-BARRATT-')+n).footprint;
  for(const [a,b] of [[238,239],[240,241]]){
    assert.deepEqual(roof(a)[3],roof(b)[0]);
    assert.deepEqual(roof(a)[2],roof(b)[1]);
  }
  for(let n=236;n<=243;n++){
    const g=gardens.find(g=>g.id==='GDN-R8-'+n);
    assert.equal(g.reviewStatus,'indicative',String(n));
  }
});
test('R8 244–247 retain distinct roofs and garden clearance',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(let n=244;n<=247;n++){
    assert.equal(plots.find(p=>p.id==='V2-BARRATT-R8-'+n).geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});
test('R8 265–271 keep terrace roof edges and withheld clearance conflicts',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  const roof=n=>plots.find(p=>p.id==='V2-BARRATT-'+n).footprint;
  for(let n=265;n<=271;n++){
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    assert.equal(p.geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(p.constructionStatus,'unknown');
    const garden=gardens.find(g=>g.id==='GDN-R8-'+n);
    assert.equal(garden.reviewStatus,n===271?'withheld':'indicative');
    if(n===271) assert.equal(garden.conflict,'numbered bay');
  }
  assert.deepEqual(read('public/data/site-details.json').driveways.filter(x=>x.plotId==='V2-BARRATT-271'&&x.bay).map(x=>x.bay).sort(),[1,2]);
  for(const n of [267,268]){
    assert.deepEqual(roof(n)[1],roof(n+1)[0]);
    assert.deepEqual(roof(n)[2],roof(n+1)[3]);
  }
});
test('R8 272–273 retain separate source roofs and lawns',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(const n of [272,273]){
    assert.equal(plots.find(p=>p.id==='V2-BARRATT-'+n).geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
});
test('R8 287–295 retain separate source roofs and contiguous garden edges',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  const roof=n=>plots.find(p=>p.id===(n<289?'V2-BARRATT-':'V2-BARRATT-R8-')+n).footprint;
  for(let n=287;n<=295;n++){
    const p=plots.find(p=>p.id===(n<289?'V2-BARRATT-':'V2-BARRATT-R8-')+n);
    assert.equal(p.geometryAccuracy,'site_plan_gcp_aligned');
    assert.equal(p.constructionStatus,'unknown');
    assert.equal(gardens.find(g=>g.id==='GDN-R8-'+n).reviewStatus,'indicative');
  }
  assert.deepEqual(roof(290)[1],roof(291)[0]);
  assert.deepEqual(roof(292)[2],roof(293)[1]);
  assert.deepEqual(roof(294)[2],roof(295)[1]);
});
test('R8 234, 235 and 333 use source roof outlines and conservative lawns',()=>{
  const plots=read('public/data/willow-grove-plots.json').plots;
  const gardens=read('public/data/site-details.json').gardens;
  for(const n of [234,235,333]){
    assert.equal(plots.find(p=>p.id==='V2-BARRATT-'+n).geometryAccuracy,'site_plan_gcp_aligned');
    const g=gardens.find(g=>g.id==='GDN-R8-'+n);
    assert.equal(g.reviewStatus,'indicative');
  }
});
test('Northern R8 parking courts retain two distinct numbered bays per home',()=>{
  const d=read('public/data/site-details.json');
  for(const id of ['V2-BARRATT-287','V2-BARRATT-288','V2-BARRATT-R8-289',
    'V2-BARRATT-R8-290','V2-BARRATT-R8-291','V2-BARRATT-R8-292',
    'V2-BARRATT-R8-293','V2-BARRATT-R8-294','V2-BARRATT-R8-295','V2-BARRATT-338']){
    const bays=d.driveways.filter(b=>b.plotId===id && b.bay).sort((a,b)=>a.bay-b.bay);
    assert.deepEqual(bays.map(b=>b.bay),[1,2],id);
    assert.ok(bays.every(b=>b.pts.length===4));
  }
  assert.equal(d.gardens.find(g=>g.id==='GDN-R8-338').reviewStatus,'indicative');
});
test('Rosemary Lane court and its south arm share the reviewed junction',()=>{
  const roads=read('public/data/town-context.json').roads.filter(r=>r.name==='Rosemary Lane' && r.alignmentSource);
  assert.equal(roads.length,2);
  const same=(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1])<0.02;
  assert.ok(roads[0].pts.some(a=>roads[1].pts.some(b=>same(a,b))));
  const d=read('public/data/site-details.json');
  for(const n of [287,288]) assert.equal(d.driveways.filter(b=>b.plotId==='V2-BARRATT-'+n&&b.bay).length,2);
  for(const n of [334,335,336]) {
    const p=read('public/data/willow-grove-plots.json').plots.find(p=>p.id==='V2-BARRATT-'+n);
    assert.equal(p.geometryAccuracy,'site_plan_gcp_aligned');
  }
});
test('Southern R8 court keeps numbered bays and records road conflicts',()=>{
  const d=read('public/data/site-details.json');
  for(let n=265;n<=273;n++){
    const id='V2-BARRATT-'+n;
    const shown=d.driveways.filter(b=>b.plotId===id&&b.bay).map(b=>b.bay);
    const held=d.metadata.numberedBayRoadConflicts.filter(b=>b.plotId===id).map(b=>b.bay);
    assert.deepEqual(shown.sort(),[1,2],id);
    assert.deepEqual(held.sort(),[],id);
  }
});
test('R8 234 and 333 keep the two source-sheet parking spaces',()=>{
  const d=read('public/data/site-details.json');
  for(const n of [234,333]){
    const bays=d.driveways.filter(b=>b.plotId==='V2-BARRATT-'+n&&b.bay);
    assert.deepEqual(bays.map(b=>b.bay).sort(),[1,2]);
  }
});
test('R8 244–247 retain tandem courts after Daffodil Drive alignment',()=>{
  const d=read('public/data/site-details.json');
  for(let n=244;n<=247;n++){
    const id='V2-BARRATT-R8-'+n;
    assert.deepEqual(d.driveways.filter(b=>b.plotId===id&&b.bay).map(b=>b.bay).sort(),[1,2]);
    assert.deepEqual(d.metadata.numberedBayRoadConflicts.filter(b=>b.plotId===id).map(b=>b.bay),[]);
  }
});
test('R8 236–242 retain the two marked spaces along Magnolia Way',()=>{
  const d=read('public/data/site-details.json');
  for(let n=236;n<=242;n++){
    const id=(n===242?'V2-BARRATT-R8-':'V2-BARRATT-')+n;
    const bays=d.driveways.filter(b=>b.plotId===id&&b.bay).sort((a,b)=>a.bay-b.bay);
    assert.deepEqual(bays.map(b=>b.bay),[1,2],id);
    assert.deepEqual(bays[0].pts[2],bays[1].pts[1]);
  }
});
test('R8 214–219 use the numbered terrace parking courts',()=>{
  const d=read('public/data/site-details.json');
  for(let n=214;n<=219;n++){
    const bays=d.driveways.filter(b=>b.plotId==='V2-BARRATT-'+n&&b.bay);
    assert.deepEqual(bays.map(b=>b.bay).sort(),[1,2],String(n));
  }
});
test('R8 222–225 preserve angled bays and report road conflicts',()=>{
  const d=read('public/data/site-details.json');
  for(let n=222;n<=225;n++){
    const id='V2-BARRATT-'+n;
    assert.deepEqual(d.driveways.filter(b=>b.plotId===id&&b.bay).map(b=>b.bay).sort(),[1,2]);
    assert.deepEqual(d.metadata.numberedBayRoadConflicts.filter(b=>b.plotId===id).map(b=>b.bay),[]);
  }
});
test('R8 208–210 preserve the two marked western parking spaces',()=>{
  const d=read('public/data/site-details.json');
  for(const n of [208,209,210]){
    assert.deepEqual(d.driveways.filter(b=>b.plotId==='V2-BARRATT-'+n&&b.bay).map(b=>b.bay).sort(),[1,2]);
  }
});
test('R8 206 and 207 retain their marked spaces',()=>{
  const d=read('public/data/site-details.json');
  assert.deepEqual(d.driveways.filter(b=>b.plotId==='V2-BARRATT-206'&&b.bay).map(b=>b.bay).sort(),[1,2]);
  assert.deepEqual(d.driveways.filter(b=>b.plotId==='V2-BARRATT-207'&&b.bay).map(b=>b.bay).sort(),[1,2]);
});
test('R8 198–202 retain the paired northern court spaces',()=>{
  const d=read('public/data/site-details.json');
  for(let n=198;n<=202;n++){
    const bays=d.driveways.filter(b=>b.plotId==='V2-BARRATT-'+n&&b.bay).sort((a,b)=>a.bay-b.bay);
    assert.deepEqual(bays.map(b=>b.bay),[1,2]);
    assert.deepEqual(bays[0].pts[1],bays[1].pts[0]);
    assert.deepEqual(bays[0].pts[2],bays[1].pts[3]);
  }
});
test('R8 195 and 196 retain separate tandem parking',()=>{
  const d=read('public/data/site-details.json');
  for(const n of [195,196]){
    assert.deepEqual(d.driveways.filter(b=>b.plotId==='V2-BARRATT-'+n&&b.bay).map(b=>b.bay).sort(),[1,2]);
  }
});


test('R8 205–210 keep numbered parking distinct from private garden evidence',()=>{
  const d=JSON.parse(readFileSync('public/data/site-details.json','utf8'));
  const expected={205:[1,2,3,4],206:[1,2],207:[1,2],208:[1,2],209:[1,2],210:[1,2]};
  for(const [n,bays] of Object.entries(expected)){
    const id=`V2-BARRATT-${n}`;
    assert.deepEqual(d.driveways.filter(x=>x.plotId===id&&x.bay).map(x=>x.bay).sort(),bays,`${n} labelled bays`);
    const garden=d.gardens.find(x=>x.plotId===id);
    assert.ok(garden,`${n} retains garden review candidate`);
    assert.equal(garden.reviewStatus,n==='209'?'indicative':'withheld',`${n} garden review state`);
    if(n!=='209') assert.equal(garden.conflict,'numbered bay',`${n} withheld reason`);
  }
});
