import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const read = p => JSON.parse(readFileSync(p, 'utf8'));
test('1B paired gardens touch rear walls and share a boundary', () => {
  const plots = read('public/data/willow-grove-plots.json').plots;
  const {gardens, driveways, fences} = read('public/data/site-details.json');
  const pair = ['475','476','474'].map(n => {
    const id = 'V2-BARRATT-' + n;
    const p = plots.find(p => p.id === id);
    const gs = gardens.filter(g => g.plotId === id);
    assert.equal(gs.length, 1);
    const expectedAnchor = n === '476'
      ? [plots.find(q => q.id === 'V2-BARRATT-475').footprint[1], p.footprint[1]]
      : p.footprint.slice(0,2);
    assert.deepEqual(gs[0].pts.slice(0,2), expectedAnchor);
    assert.equal(driveways.filter(d => d.plotId === id && d.bay).length, 2);
    assert.ok(Math.abs(gs[0].areaM2 - ({474:106,475:48,476:78})[n]) < 1);
    const pts = gs[0].pts;
    for (let i=1; i<pts.length; i++) {
      const near = (a,b) => Math.hypot(a[0]-b[0],a[1]-b[1]) < 0.04;
      const a = pts[i], b = pts[(i+1)%pts.length];
      assert.equal(fences.filter(f => (near(f.p0,a) && near(f.p1,b)) ||
        (near(f.p1,a) && near(f.p0,b))).length, 1);
    }
    return gs[0];
  });
  const shared = pair[0].pts.filter(p => pair[1].pts.some(q => Math.hypot(p[0]-q[0],p[1]-q[1]) < 0.04));
  assert.equal(shared.length, 2);
});

test('Hazel Road retail homes replace duplicate blocks and share rear boundaries', () => {
  const {gardens,driveways} = read('public/data/site-details.json');
  const blocks = read('public/data/developer-plans.json').plots;
  for (const n of [38,39,40]) assert.ok(!blocks.some(p => p.id === 'V2-BARRATT-31P1-'+n));
  const plots = read('public/data/willow-grove-plots.json').plots;
  let previous;
  for (let n=470; n<=474; n++) {
    const id = 'V2-BARRATT-'+n;
    const garden = gardens.find(g => g.plotId === id);
    assert.deepEqual(garden.pts.slice(0,2), plots.find(p => p.id === id).footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d => d.plotId === id).map(d => d.bay), [1,2]);
    if (previous) assert.equal(previous.pts.filter(a => garden.pts.some(b =>
      a[0] === b[0] && a[1] === b[1])).length, 2);
    previous = garden;
  }
});

test('2B enclosures have simple boundaries, two bays and no duplicated retail units', () => {
  const {gardens,driveways} = read('public/data/site-details.json');
  const plots = read('public/data/willow-grove-plots.json').plots;
  const blocks = read('public/data/developer-plans.json').plots;
  const turn = ([x,y],[u,v],[a,b]) => (u-x)*(b-y)-(v-y)*(a-x);
  for (let n=477; n<=483; n++) {
    const g = gardens.find(g => g.planNumber === n);
    assert.deepEqual(driveways.filter(d => d.planNumber === n).map(d => d.bay), [1,2]);
    if (n <= 480) {
      const p = plots.find(p => p.id === g.plotId);
      assert.deepEqual(g.pts.slice(0,2), p.footprint.slice(0,2));
      assert.ok(p.orientationDeg > 90 && p.orientationDeg < 105);
    } else {
      if (n === 483) {
        const unit = blocks.find(p => p.id === g.plotId);
        assert.equal(unit.plotNumber, '483');
        assert.deepEqual(g.pts.slice(0,2), unit.footprint.slice(0,2));
      } else {
      assert.ok(blocks.some(p => p.id === g.blockId));
      assert.ok(!g.plotId);
      }
    }
    const edges = g.pts.map((p,i) => [p,g.pts[(i+1)%g.pts.length]]);
    for (const [a,b] of edges) {
      assert.notDeepEqual(a,b);
      for (const [c,d] of edges) {
        assert.ok(!(turn(a,b,c)*turn(a,b,d)<0 && turn(c,d,a)*turn(c,d,b)<0), String(n));
      }
    }
  }
});

test('2B north row resolves labels and separates 489 from 111', () => {
  const {gardens,driveways} = read('public/data/site-details.json');
  const homes = ['developer-plans','willow-grove-plots'].flatMap(name =>
    read('public/data/'+name+'.json').plots);
  for (const n of [111,484,485,486,487,488,489,490,491,492,493]) {
    const matches = gardens.filter(g => g.planNumber === n);
    assert.equal(matches.length,1);
    const g = matches[0];
    const p = homes.find(p => p.id === g.plotId);
    assert.equal(String(p.plotNumber),String(n));
    assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d => d.plotId === p.id).map(d => d.bay),[1,2]);
    assert.ok(n === 489 ? p.z > 460 : p.z < 400);
  }
});

test('2B bend preserves frontage, paired walls and both numbered bays', () => {
  const {gardens,driveways} = read('public/data/site-details.json');
  const {plots} = read('public/data/willow-grove-plots.json');
  const home = n => plots.find(p => p.id === 'V2-BARRATT-'+n);
  for (const n of [55, ...Array.from({length:10},(_,i) => 494+i)]) {
    const p = home(n);
    const matches = gardens.filter(g => g.plotId === p.id);
    assert.equal(matches.length,1,String(n));
    assert.deepEqual(matches[0].pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d => d.plotId === p.id).map(d => d.bay),[1,2],String(n));
  }
  for (const [a,b] of [[55,500],[497,496],[495,494],[494,493],[502,503]]) {
    assert.equal(home(a).footprint.filter(p => home(b).footprint.some(q =>
      p[0] === q[0] && p[1] === q[1])).length,2);
  }
});

test('504–513 and 515–519 share party walls, rear fences and tandem parking dividers', () => {
  const {gardens,driveways,fences} = read('public/data/site-details.json');
  const {plots} = read('public/data/willow-grove-plots.json');
  let previous;
  for (let n=504; n<=519; n++) {
    if (n===514) continue;
    const id = 'V2-BARRATT-'+n;
    const plot = plots.find(p => p.id === id);
    const matches = gardens.filter(g => g.plotId === id);
    assert.equal(matches.length,1);
    const pts = matches[0].pts;
    assert.deepEqual(pts.slice(0,2),plot.footprint.slice(0,2));
    const bays = driveways.filter(d => d.plotId === id);
    assert.deepEqual(bays.map(b => b.bay),[1,2]);
    assert.deepEqual(bays[0].pts.slice(2).reverse(),bays[1].pts.slice(0,2));
    const same = (a,b) => a[0]===b[0] && a[1]===b[1];
    if ((n<=513 && n%2) || n>=518) {
      assert.deepEqual(previous.footprint[1],plot.footprint[0]);
      assert.deepEqual(previous.footprint[2],plot.footprint[3]);
    }
    for (let i=1;i<pts.length;i++) {
      const a=pts[i], b=pts[(i+1)%pts.length];
      assert.equal(fences.filter(f => (same(a,f.p0)&&same(b,f.p1)) ||
        (same(b,f.p0)&&same(a,f.p1))).length,1,String(n));
    }
    previous=plot;
  }
});

test('Alder Street corner follows the numbered pairs and shared garden corners', () => {
  const {gardens,driveways} = read('public/data/site-details.json');
  const {plots} = read('public/data/willow-grove-plots.json');
  const home = n => plots.find(p => p.id === 'V2-BARRATT-'+n).footprint;
  const garden = n => gardens.find(g => g.planNumber === n).pts;
  for (const n of [521,522,523,524,525,110,527]) {
    assert.deepEqual(garden(n).slice(0,2), n===523 ? [home(n)[3],home(n)[0]] : home(n).slice(0,2));
    const bays = driveways.filter(d => d.plotId === 'V2-BARRATT-'+n);
    assert.deepEqual(bays.map(b => b.bay), [1,2]);
    assert.ok(bays.every(b => b.layout === (n===110 || n===527 ? 'side-by-side' : 'tandem')));
  }
  for (const [a,b] of [[524,525],[110,527]]) {
    assert.deepEqual(home(a)[1], home(b)[0]);
    assert.deepEqual(home(a)[2], home(b)[3]);
  }
  for (const [a,b] of [[522,524],[522,525],[524,525],[527,110],[521,527],[523,522]]) {
    const shared = garden(a).filter(([x,z]) => garden(b).some(([u,v]) => x===u && z===v));
    assert.equal(shared.length,2,a+' / '+b);
  }
});

test('528–532 court has five distinct homes, shared terrace walls and a connected bend', () => {
  const plots = ['willow-grove-plots','developer-plans'].flatMap(f => read('public/data/'+f+'.json').plots);
  const {gardens,driveways} = read('public/data/site-details.json');
  const roofs = new Map();
  for (let n=528; n<=532; n++) {
    const matches = plots.filter(p => p.id.startsWith('V2-BARRATT-') && Number(p.plotNumber) === n);
    assert.equal(matches.length,1,String(n));
    const {id,footprint} = matches[0];
    roofs.set(n,footprint);
    const garden = gardens.find(g => g.plotId === id);
    assert.deepEqual(garden.pts.slice(0,2),n===529 ? footprint.slice(1,3) : footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d => d.plotId === id).map(d => d.bay),n===529 ? [1,2,3] : [1,2]);
  }
  for (const n of [530,531]) {
    assert.deepEqual(roofs.get(n)[0],roofs.get(n+1)[1]);
    assert.deepEqual(roofs.get(n)[3],roofs.get(n+1)[2]);
  }
  const {roads} = read('public/data/town-context.json');
  const street = id => roads.find(r => r.id === 'wg32b-'+id).pts;
  assert.deepEqual(street('middle-cross').at(-1),street('lower-spine')[0]);
  assert.ok(driveways.some(d => d.id === 'court-528'));
});

test('533–543 have separate gardens, single shared fences and two frontage bays each', () => {
  const {gardens,driveways,fences} = read('public/data/site-details.json');
  const {plots} = read('public/data/willow-grove-plots.json');
  const edge = (a,b) => [a.join(','),b.join(',')].sort().join('|');
  const counts = new Map();
  for (const {p0,p1} of fences) {
    const key = edge(p0,p1);
    counts.set(key,(counts.get(key) || 0)+1);
  }
  for (let n=533; n<=543; n++) {
    const id = 'V2-BARRATT-'+n;
    const matches = gardens.filter(g => g.plotId === id);
    assert.equal(matches.length,1,id);
    const {pts} = matches[0];
    assert.deepEqual(pts.slice(0,2),plots.find(p => p.id === id).footprint.slice(0,2));
    for (let i=1;i<pts.length;i++) assert.equal(counts.get(edge(pts[i],pts[(i+1)%pts.length])),1,id);
    const bays = driveways.filter(d => d.plotId === id);
    assert.deepEqual(bays.map(b => b.bay),[1,2]);
    assert.deepEqual(bays[0].pts.slice(1,3),[bays[1].pts[0],bays[1].pts[3]]);
  }
});

test('544 and 546–552 use individually numbered homes and split parking on the bend', () => {
  const plots = ['willow-grove-plots','developer-plans'].flatMap(f => read('public/data/'+f+'.json').plots);
  const {gardens,driveways} = read('public/data/site-details.json');
  const roofs = {};
  for (const n of [544,546,547,548,549,550,551,552]) {
    const matches = plots.filter(p => p.id.startsWith('V2-BARRATT-') && +p.plotNumber === n);
    assert.equal(matches.length,1,String(n));
    const {id,footprint} = matches[0];
    roofs[n] = footprint;
    assert.deepEqual(gardens.find(g => g.plotId===id).pts.slice(0,2),footprint.slice(0,2));
    const bays = driveways.filter(d => d.plotId === id);
    assert.deepEqual(bays.map(b => b.bay),[1,2]);
    if (n===550 || n===551) assert.ok(bays.every(b => b.layout==='single'));
  }
  for (const [a,b] of [[544,547],[548,549],[549,550],[551,552]]) {
    assert.deepEqual(roofs[a][1],roofs[b][0]);
    assert.deepEqual(roofs[a][2],roofs[b][3]);
  }
});

test('southern loop connects both ends and separates the western plot pairs', () => {
  const {roads} = read('public/data/town-context.json');
  const {gardens,driveways} = read('public/data/site-details.json');
  const {plots} = read('public/data/willow-grove-plots.json');
  const street = id => roads.find(r => r.id === 'wg32b-'+id).pts;
  const court = street('southern-court');
  assert.deepEqual(court[0],street('west-perimeter').at(-3));
  assert.deepEqual(court.at(-1),street('south-loop')[4]);
  assert.deepEqual(street('mews-west')[0],street('middle-cross')[3]);
  const roof = n => plots.find(p => p.id === 'V2-BARRATT-'+n).footprint;
  for (const n of [545,558,...Array.from({length:13},(_,i)=>25+i)]) {
    const id = 'V2-BARRATT-'+n;
    const linked = gardens.filter(g=>g.plotId===id);
    assert.equal(linked.length,1,id);
    const i = n===37 ? 1 : 0;
    assert.deepEqual(linked[0].pts.slice(0,2),roof(n).slice(i,i+2));
    assert.deepEqual(driveways.filter(d=>d.plotId===id).map(d=>d.bay),[1,2]);
  }
  for (const [a,b] of [[25,545],[558,27],[27,28],[29,30],[31,32],[33,34],[35,36]]) {
    assert.deepEqual(roof(a)[1],roof(b)[0]);
    assert.deepEqual(roof(a)[2],roof(b)[3]);
  }
  for (const n of [125,126]) {
    const get = phase => plots.find(p=>p.id==='V2-BARRATT-'+phase+'-'+n);
    assert.equal(get('32B').parcel,'3-1-2b');
    assert.notDeepEqual(get('32B').footprint,get('R8').footprint);
    assert.doesNotMatch(get('R8').geometryNote || '',/Barratt 2B/);
  }
});

test('2B south bend gardens meet rear walls and paired homes share a full party wall', () => {
  const {plots} = read('public/data/willow-grove-plots.json');
  const {gardens,driveways} = read('public/data/site-details.json');
  const roof = n => plots.find(p => p.id === 'V2-BARRATT-'+n).footprint;
  for (let n=98; n<=109; n++) {
    const id = 'V2-BARRATT-'+n;
    const linked = gardens.filter(g => g.plotId === id);
    assert.equal(linked.length,1,id);
    assert.deepEqual(linked[0].pts.slice(0,2),roof(n).slice(0,2));
    assert.deepEqual(driveways.filter(d => d.plotId === id).map(d => d.bay),[1,2]);
    if (n>=100 && n%2===0) {
      assert.deepEqual(roof(n)[1],roof(n+1)[0]);
      assert.deepEqual(roof(n)[2],roof(n+1)[3]);
    }
  }
});

test('park frontage links only to 2B and clears the garden review', () => {
  const {plots} = read('public/data/willow-grove-plots.json');
  const {gardens,driveways} = read('public/data/site-details.json');
  for (let n=125;n<=131;n++) {
    const id = 'V2-BARRATT-32B-'+n;
    const linked = gardens.filter(g=>g.planNumber===n && g.sitePlanId==='v2-barratt-31-2b-sales');
    assert.equal(linked.length,1);
    assert.equal(linked[0].plotId,id);
    assert.equal(linked[0].reviewStatus,'indicative',id);
    assert.deepEqual(linked[0].pts.slice(0,2),plots.find(p=>p.id===id).footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===id).map(d=>d.bay),[1,2]);
    assert.ok(!plots.find(p=>p.id==='V2-BARRATT-R8-'+n).geometryNote?.includes('Barratt 2B'));
  }
});

test('eastern shared parking aisle connects to park road without inventing a coach house garden',()=>{
  const {roads}=read('public/data/town-context.json');
  const {gardens,driveways}=read('public/data/site-details.json');
  const road=name=>roads.find(r=>r.id==='wg32b-'+name).pts;
  assert.deepEqual(road('park-court')[0],road('east-park-road')[7]);
  for(const n of [40,249,250,251,252,253,255]){
    const id='V2-BARRATT-'+n;
    assert.equal(gardens.filter(g=>g.plotId===id && g.reviewStatus==='indicative').length,n===255?0:1);
    assert.equal(driveways.filter(d=>d.plotId===id && d.bay).length,2);
  }
});

test('park frontage keeps the DWH party walls and the Barratt gardens separate',()=>{
  const {plots}=read('public/data/developer-plans.json');
  const {gardens,driveways}=read('public/data/site-details.json');
  const roof=n=>plots.find(p=>p.id.startsWith('V2-DWH-31P1-') && Number(p.plotNumber)===n).footprint;
  for(const n of [235,237]){
    assert.deepEqual(roof(n)[1],roof(n-1)[0]);
    assert.deepEqual(roof(n)[2],roof(n-1)[3]);
  }
  for(let n=242;n<=248;n++){
    const g=gardens.find(g=>g.id==='GDN-2B-'+n);
    assert.equal(g.reviewStatus,'indicative',g.id);
    assert.equal(driveways.filter(d=>d.plotId===g.plotId && d.bay).length,2);
  }

});

test('southern terraces share party walls and both parking courts join their streets',()=>{
  const {roads}=read('public/data/town-context.json');
  const road=id=>roads.find(r=>r.id==='wg32b-'+id).pts;
  const joins=(from,to,index=0)=>assert.ok(road(to).some(q=>q.every((v,i)=>v===road(from).at(index)[i])));
  joins('terrace-street','middle-cross');
  joins('terrace-street','south-loop',-1);
  joins('flats-court','terrace-street');
  joins('terrace-court','south-loop');
  const {plots}=read('public/data/willow-grove-plots.json');
  const {gardens,driveways}=read('public/data/site-details.json');
  const roof=n=>plots.find(p=>p.id==='V2-BARRATT-'+n).footprint;
  for(const row of [[254,624,623],[622,621,620],[526,626,625],[603,602],[605,606],[514],[604]]){
    row.forEach((n,i)=>{
      const id='V2-BARRATT-'+n;
      assert.equal(gardens.filter(g=>g.plotId===id && g.reviewStatus==='indicative').length,1,id);
      assert.equal(driveways.filter(d=>d.plotId===id && d.bay).length,[514,622,623].includes(n)?1:2,id);
      if(i){
        assert.deepEqual(roof(row[i-1])[1],roof(n)[0]);
        assert.deepEqual(roof(row[i-1])[2],roof(n)[3]);
      }
    });
  }
});

test('western 2B frontage has attached gardens and marked parking without a through road',()=>{
  const {roads}=read('public/data/town-context.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  const {gardens,driveways}=read('public/data/site-details.json');
  for(const n of [564,565,566,567,572,573,575,576,578,579,580,...Array.from({length:11},(_,i)=>627+i)]){
    const id='V2-BARRATT-'+n;
    const plot=plots.find(p=>p.id===id);
    const garden=gardens.find(g=>g.plotId===id && g.reviewStatus==='indicative');
    assert.ok(garden,id);
    assert.deepEqual(garden.pts.slice(0,2),plot.footprint.slice(0,2));
    const spaces=driveways.filter(b=>b.plotId===id && b.bay);
    assert.equal(spaces.length,[573,579].includes(n)?3:n===578?1:2,id);
  }
  const aisle=roads.find(r=>r.id==='wg32b-mews-west');
  assert.equal(aisle.svc,'parking_aisle');
  assert.ok(!roads.find(r=>r.id==='wg32b-south-loop').pts.some(q=>String(q)===String(aisle.pts.at(-1))));
});

test('Rowan Road retains the corner return, party wall and twelve labelled bays',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  const home=n=>plots.find(p=>p.id==='V2-BARRATT-'+n);
  for(const n of [557,559,560,561,562,563]){
    const p=home(n);
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative',String(n));
    assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
  }
  assert.deepEqual(home(562).footprint.slice(1,3),[home(561).footprint[0],home(561).footprint[3]]);
  assert.ok(Math.abs(Math.cos((home(562).orientationDeg-home(563).orientationDeg)*Math.PI/180))<0.1);
});

test('459–467 turn from Rowan onto Hazel with independent gardens and labelled drives',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  const home=n=>plots.find(p=>p.id==='V2-BARRATT-'+n);
  for(let n=459;n<=467;n++){
    const p=home(n);
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative',String(n));
    assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
    if(n<=463) assert.ok(Math.abs(home(459).orientationDeg-p.orientationDeg)<6);
  }
  assert.deepEqual(home(465).footprint.slice(1,3),[home(464).footprint[0],home(464).footprint[3]]);
});

test('Larch Drive 378–380 retain attached gardens and paired parking',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  for(const n of [378,379,380]){
    const id='V2-BARRATT-'+n;
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(g.pts.slice(0,2),plots.find(p=>p.id===id).footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===id).map(d=>d.bay),[1,2]);
  }
});

test('East Larch 381–382 share a wall with separate side drives',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  const home=n=>plots.find(p=>p.id==='V2-BARRATT-'+n);
  assert.deepEqual(home(381).footprint.slice(1,3),[home(382).footprint[0],home(382).footprint[3]]);
  for(const n of [381,382]){
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(g.pts.slice(0,2),home(n).footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===home(n).id).map(d=>d.bay),[1,2]);
  }
});

test('Larch 306 roof and tandem parking clear the neighbouring house',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const p=read('public/data/willow-grove-plots.json').plots.find(p=>p.id==='V2-BARRATT-31B-306');
  const g=gardens.find(g=>g.id==='GDN-1B-306');
  assert.equal(g.reviewStatus,'indicative');
  assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
  assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
});

test('Larch 307–309 retain rear gardens and separate tandem bays',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  for(const n of [307,308,309]){
    const p=plots.find(p=>p.id==='V2-BARRATT-31B-'+n);
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
  }
});

test('Larch 303–305 preserve the shared roof and separate gardens',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  const ids=['V2-BARRATT-303','V2-BARRATT-31B-304','V2-BARRATT-305'];
  for(let i=0;i<ids.length;i++){
    const g=gardens.find(g=>g.id==='GDN-1B-'+(303+i));
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(g.pts.slice(0,2),plots.find(p=>p.id===ids[i]).footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===ids[i]).map(d=>d.bay),[1,2]);
  }
});

test('Larch turn 301–302 has a shared wall and separate rear parking',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  const home=n=>plots.find(p=>p.id==='V2-BARRATT-'+n);
  assert.deepEqual(home(301).footprint.slice(1,3),[home(302).footprint[0],home(302).footprint[3]]);
  for(const n of [301,302]){
    assert.equal(gardens.find(g=>g.id==='GDN-1B-'+n).reviewStatus,'indicative');
    assert.deepEqual(driveways.filter(d=>d.plotId===home(n).id).map(d=>d.bay),[1,2]);
  }
});

test('Larch 300 garden attaches to the corrected rear wall',()=>{
  const p=read('public/data/willow-grove-plots.json').plots.find(p=>p.id==='V2-BARRATT-300');
  const g=read('public/data/site-details.json').gardens.find(g=>g.id==='GDN-1B-300');
  assert.equal(g.reviewStatus,'indicative');
  assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
  assert.deepEqual(read('public/data/site-details.json').driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
});

test('Larch 298–299 retain separate side-by-side parking and rear gardens',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  for(const n of [298,299]){
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
  }
});

test('Larch 294–297 shared roofs retain separate rear gardens and parking',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  for(const n of [294,295,296,297]){
    const id='V2-BARRATT-'+(n<=295?'31B-':'')+n;
    const p=plots.find(p=>p.id===id);
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===id).map(d=>d.bay),[1,2]);
  }
});

test('Larch 290 uses its 31B record and has two clear side bays',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  const p=plots.find(p=>p.id==='V2-BARRATT-31B-290');
  const g=gardens.find(g=>g.id==='GDN-1B-290');
  assert.equal(g.reviewStatus,'indicative');
  assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
  assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
});

test('Larch 289 council duplicate does not obscure the 290 side bays',()=>{
  const {plots}=read('public/data/developer-plans.json');
  const {gardens,driveways}=read('public/data/site-details.json');
  assert.ok(!plots.some(p=>p.id==='V2-DWH-31P1-15'));
  const id='V2-BARRATT-31B-290';
  assert.equal(gardens.find(g=>g.id==='GDN-1B-290').reviewStatus,'indicative');
  assert.deepEqual(driveways.filter(d=>d.plotId===id).map(d=>d.bay),[1,2]);
});

test('Larch 291–293 distinguish the two blue halves from the green roof',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  const home=n=>plots.find(p=>p.id==='V2-BARRATT-31B-'+n);
  assert.deepEqual(home(291).footprint.slice(1,3),[home(292).footprint[0],home(292).footprint[3]]);
  for(const n of [291,292,293]){
    assert.equal(gardens.find(g=>g.id==='GDN-1B-'+n).reviewStatus,'indicative');
    assert.deepEqual(driveways.filter(d=>d.plotId===home(n).id).map(d=>d.bay),[1,2]);
  }
});

test('Larch 289 L-shaped house retains a rear enclosure and two bays',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const p=read('public/data/willow-grove-plots.json').plots.find(p=>p.id==='V2-BARRATT-31B-289');
  const g=gardens.find(g=>g.id==='GDN-1B-289');
  assert.equal(g.reviewStatus,'indicative');
  assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
  assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
});

test('Larch 377 retains its rear garden and paired parking',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const p=read('public/data/willow-grove-plots.json').plots.find(p=>p.id==='V2-BARRATT-377');
  const g=gardens.find(g=>g.id==='GDN-1B-377');
  assert.equal(g.reviewStatus,'indicative');
  assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
  assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
});

test('Hazel 401 keeps its rear garden and paired bays',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const p=read('public/data/willow-grove-plots.json').plots.find(p=>p.id==='V2-BARRATT-401');
  const g=gardens.find(g=>g.id==='GDN-1B-401');
  assert.equal(g.reviewStatus,'indicative');
  assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
  assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
});

test('Hazel 398–400 retain separate gardens and paired parking',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  for(const n of [398,399,400]){
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
  }
});

test('Hazel 403 and 405 retain separate gardens and labelled bays',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  for(const n of [403,405]){
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
  }
});

test('Hazel 402 and 404 retain indicative gardens and paired bays',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const {plots}=read('public/data/willow-grove-plots.json');
  for(const n of [402,404]){
    const p=plots.find(p=>p.id==='V2-BARRATT-'+n);
    const g=gardens.find(g=>g.id==='GDN-1B-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
    assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
  }
});

test('R8 125 uses its own plot identity and paired parking',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const p=read('public/data/willow-grove-plots.json').plots.find(p=>p.id==='V2-BARRATT-R8-125');
  const g=gardens.find(g=>g.id==='GDN-R8-125');
  assert.equal(g.plotId,p.id);
  assert.equal(g.reviewStatus,'indicative');
  assert.deepEqual(g.pts.slice(0,2),p.footprint.slice(0,2));
  assert.deepEqual(driveways.filter(d=>d.plotId===p.id).map(d=>d.bay),[1,2]);
});

test('R8 124 and 126 preserve traced gardens and labelled bays',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  for(const n of [124,126]){
    const g=gardens.find(g=>g.id==='GDN-R8-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.equal(g.sourceSheet,'barratt_r8_r9.jpg');
    assert.deepEqual(driveways.filter(d=>d.plotId===g.plotId).map(d=>d.bay),[1,2]);
  }
});

test('R8 127–129 retain separate gardens and parking columns',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  for(const n of [127,128,129]){
    const g=gardens.find(g=>g.id==='GDN-R8-'+n);
    assert.equal(g.reviewStatus,'indicative');
    assert.deepEqual(driveways.filter(d=>d.plotId===g.plotId).map(d=>d.bay),[1,2]);
  }
});

test('R8 130 end house keeps its garden clear of parking',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const g=gardens.find(g=>g.id==='GDN-R8-130');
  assert.equal(g.reviewStatus,'indicative');
  assert.deepEqual(driveways.filter(d=>d.plotId===g.plotId).map(d=>d.bay),[1,2]);
});

test('R8 132 keeps its garden and labelled parking',()=>{
  const {gardens,driveways}=read('public/data/site-details.json');
  const g=gardens.find(g=>g.id==='GDN-R8-132');
  assert.equal(g.reviewStatus,'indicative');
  assert.deepEqual(driveways.filter(d=>d.plotId===g.plotId).map(d=>d.bay),[1,2]);
});

test('every withheld garden has a documented conflict in the review queue',()=>{
  const {gardens}=read('public/data/site-details.json');
  const register=readFileSync('docs/qa/alignment-batches.md','utf8').split('\n');
  for(const garden of gardens.filter(g=>g.reviewStatus==='withheld')) {
    assert.ok(garden.conflict, garden.id);
    assert.ok(register.includes('- '+garden.id+' ('+garden.conflict+')'), garden.id);
  }
});
