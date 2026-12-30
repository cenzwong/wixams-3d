import { prepareWalkView } from './walkView.js';
import * as THREE from 'three';

function closest(x,z,[a,b],[c,d]) {
  const u=c-a,v=d-b;
  const t=Math.max(0,Math.min(1,((x-a)*u+(z-b)*v)/(u*u+v*v||1)));
  return [a+t*u,b+t*v];
}

// Small spatial buckets keep point and edge checks local at walking speed.
export function obstacles(plots,context,details,showFences=()=>true) {
  const fences=new Set();
  const grid=new Map();
  const key=(i,j)=>i*10000+j;
  function add(poly) {
    if (!poly?.length) return;
    const xs=poly.map(p=>p[0]),zs=poly.map(p=>p[1]);
    for(let i=Math.floor((Math.min(...xs)-1)/20);i<=(Math.max(...xs)+1)/20;i++)
      for(let j=Math.floor((Math.min(...zs)-1)/20);j<=(Math.max(...zs)+1)/20;j++){
        const k=key(i,j);
        if(!grid.has(k)) grid.set(k,[]);
        grid.get(k).push(poly);
      }
  }
  for(const p of plots) if(!p.roadConflict && p.geometryAccuracy !== 'site_plan_plot_boundary') add(p.footprint);
  for(const b of [...context.buildings,...context.waterPolys,...details.ponds]) add(b.pts);
  for(const f of details.fences) {
    const line=[f.p0,f.p1];
    fences.add(line);
    add(line);
  }
  return (x,z)=>{
    if(Math.abs(x)>1550||Math.abs(z)>1550) return true;
    for(const p of grid.get(key(Math.floor(x/20),Math.floor(z/20)))||[]){
      if(fences.has(p) && !showFences()) continue;
      let inside=false;
      for(let i=0,j=p.length-1;i<p.length;j=i++){
        const [a,b]=p[i],[c,d]=p[j];
        const [u,v]=closest(x,z,p[i],p[j]);
        if((x-u)**2+(z-v)**2<0.09) return true;
        if((b>z)!==(d>z)&&x<a+(z-b)*(c-a)/(d-b)) inside=!inside;
      }
      if(inside) return true;
    }
    return false;
  };
}

// Merged facade and fence meshes span the town. Index nearby triangles
// without copying vertex attributes or changing the overhead geometry.
export function streetDetailIndex(groups) {
  const meshes=[];
  let lastX=Infinity,lastZ=Infinity;
  for (const group of groups) group.traverse(obj=>{
    if(!obj.isMesh || obj.isInstancedMesh || obj.geometry.index) return;
    const g=obj.geometry,p=g.attributes.position;
    if(p.count<3000) return;
    meshes.push({g,p});
  });
  return {
    update(x,z){
      if(Math.hypot(x-lastX,z-lastZ)<35) return;
      lastX=x;lastZ=z;
      for(const m of meshes){
        const {g,p}=m;
        if(!m.index) m.index=new THREE.BufferAttribute(new Uint32Array(p.count),1);
        const out=m.index.array;
        let used=0;
        for(let i=0;i<p.count;i+=3){
          if((p.getX(i)-x)**2+(p.getZ(i)-z)**2>210**2) continue;
          out[used++]=i;out[used++]=i+1;out[used++]=i+2;
        }
        m.index.clearUpdateRanges();
        if(used) m.index.addUpdateRange(0,used);
        m.index.needsUpdate=true;
        g.setIndex(m.index);
        g.setDrawRange(0,used);
      }
    },
    restore(){
      for(const {g} of meshes){g.setIndex(null);g.setDrawRange(0,Infinity);}
      lastX=Infinity;
    }
  };
}

// Subdivide long frames so the camera cannot jump across thin fences.
export function moveWalker(x,z,dx,dz,blocked) {
  const steps=Math.max(1,Math.ceil(Math.hypot(dx,dz)/0.15));
  for(let i=0;i<steps;i++){
    if(dx && !blocked(x+dx/steps,z)) x+=dx/steps;
    if(dz && !blocked(x,z+dz/steps)) z+=dz/steps;
  }
  return {x,z};
}

export function resolveWalkTarget(plots, selectedPlotId) {
  return plots.find(plot => plot.id === selectedPlotId) ||
    plots.find(plot => plot.id === 'V2-BARRATT-476') || null;
}

export function applyWalkPadKey(keys,direction,key,pressed) {
  if(key!=='Enter'&&key!==' ') return false;
  if(pressed) keys.add(direction);
  else keys.delete(direction);
  return true;
}

export function createWalk(engine,rig,plots,data,layers) {
  const beacon=engine.scene.getObjectByName("Plot476Beacon");
  const camera=new THREE.PerspectiveCamera(70,1,0.06,5200);
  const detail=streetDetailIndex(layers.slice(1).map(l=>l.group));
  const blocked=obstacles(plots,data.context,data.siteDetails,layers.find(l=>l.boundariesVisible)?.boundariesVisible);
  const roads=data.context.roads.filter(r=>['residential','service','tertiary','living_street','planned_residential'].includes(r.cls));
  const hud=document.createElement('div');
  hud.id='walk-hud';
  hud.setAttribute('role','region');
  hud.setAttribute('aria-label','Street walk controls');
  hud.innerHTML=`<div class="walk-head"><span role="status" aria-live="polite" aria-atomic="true"></span><button type="button" aria-label="Return to Plot 476">Plot 476</button><button type="button" aria-label="Exit street walk">Exit ×</button></div>
    <small id="walk-help">Drag to look · WASD or direction buttons to move · Shift to run · Esc to exit</small>
    <div class="walk-pad" role="group" aria-label="Movement controls" aria-describedby="walk-help">${['w','a','s','d'].map((k,i)=>'<button type="button" data-move="'+k+'" aria-label="'+['Move forward','Move left','Move backward','Move right'][i]+'">'+['↑','←','↓','→'][i]+'</button>').join('')}</div>`;
  document.body.append(hud);
  const keys=new Set(),pos=camera.position;
  let active=false,yaw=0,pitch=0,drag=null,restoreCamera,restoreView,elapsed=0;
  function nearest(x,z,spawnPoint=false,street=null) {
    let best=Infinity,hit;
    for(const r of roads) if(!street||r.name===street) for(let i=1;i<r.pts.length;i++){
      const a=r.pts[i-1],b=r.pts[i];
      const [u,v]=closest(x,z,a,b),dist=(u-x)**2+(v-z)**2;
      if(dist<best&&(!spawnPoint||!blocked(u,v))){
        best=dist;hit={u,v,a,b,name:r.name||'Local street'};
      }
    }
    return hit;
  }
  function spawn(target) {
    elapsed=0;
    const hero=target.id==='V2-BARRATT-476';
    const h=(hero && nearest(target.x,target.z,true,'Alder Street')) || nearest(target.x,target.z,true);
    if(!h) return;
    pos.set(h.u,1.68,h.v);
    yaw=Math.atan2(h.u-target.x,h.v-target.z);
    if(Math.hypot(h.u-target.x,h.v-target.z)<1) yaw=Math.atan2(h.a[0]-h.b[0],h.a[1]-h.b[1]);
    pitch=hero?0.14:0;
    hud.querySelector('span').textContent=h.name;
  }
  function enter(selected,restore){
    if(active) return;
    rig.cancel();
    const oldTarget=engine.controls.target.clone();
    restoreCamera=prepareWalkView(engine);
    engine.controls.enabled=false;
    active=true;
    if(beacon) beacon.visible=false;
    restoreView=restore;
    spawn(selected||oldTarget);
    layers.forEach(layer=>layer.updateLOD(1));
    document.body.classList.add('walking');
    document.activeElement?.blur();
  }
  function exit(){
    active=false;keys.clear();drag=null;
    detail.restore();
    if(beacon) beacon.visible=true;
    restoreCamera();
    restoreView();
    engine.controls.enabled=true;
    document.body.classList.remove('walking');
  }
  const [home,leave]=hud.querySelectorAll('.walk-head button');
  home.onclick=()=>spawn(plots.find(p=>p.id==='V2-BARRATT-476'));
  leave.onclick=exit;
  hud.onpointerdown=e=>{
    if(e.target.closest('button')||drag) return;
    hud.setPointerCapture(e.pointerId);drag=e;
  };
  hud.onpointermove=e=>{
    if(drag?.pointerId!==e.pointerId) return;
    yaw-=(e.clientX-drag.clientX)*0.005;
    pitch=Math.max(-1.2,Math.min(1.2,pitch-(e.clientY-drag.clientY)*0.005));
    drag=e;
  };
  hud.onlostpointercapture=e=>{if(drag?.pointerId===e.pointerId)drag=null;};
  for(const b of hud.querySelectorAll('[data-move]')){
    b.onpointerdown=e=>{b.setPointerCapture(e.pointerId);keys.add(b.dataset.move);};
    b.onpointerup=()=>keys.delete(b.dataset.move);
    b.onpointercancel=()=>keys.delete(b.dataset.move);
    b.onlostpointercapture=()=>keys.delete(b.dataset.move);
    b.onkeydown=e=>{
      if(!applyWalkPadKey(keys,b.dataset.move,e.key,true)) return;
      e.preventDefault();
    };
    b.onkeyup=e=>{
      if(!applyWalkPadKey(keys,b.dataset.move,e.key,false)) return;
      e.preventDefault();
    };
  }
  window.addEventListener('blur',()=>{keys.clear();drag=null;});
  window.addEventListener('keydown',e=>{
    if(!active) return;
    e.stopPropagation();
    if(e.key==='Escape') exit();
    else keys.add(e.key.toLowerCase());
  },true);
  window.addEventListener('keyup',e=>keys.delete(e.key.toLowerCase()));
  function tick(dt){
    if(!active) return null;
    // Resume smoothly after a background tab or a stalled frame.
    dt=Math.max(0,Math.min(Number.isFinite(dt)?dt:0,0.1));
    const f=Number(keys.has('w'))-Number(keys.has('s')),s=Number(keys.has('d'))-Number(keys.has('a'));
    const speed=(keys.has('shift')?4.5:1.8)*dt/Math.max(1,Math.hypot(f,s));
    const dx=(s*Math.cos(yaw)-f*Math.sin(yaw))*speed,dz=(-s*Math.sin(yaw)-f*Math.cos(yaw))*speed;
    const next=moveWalker(pos.x,pos.z,dx,dz,blocked);
    pos.x=next.x;pos.z=next.z;
    detail.update(pos.x,pos.z);
    camera.rotation.set(pitch,yaw,0,'YXZ');
    const canvas=engine.renderer.domElement,aspect=canvas.clientWidth/Math.max(canvas.clientHeight,1);
    if(camera.aspect!==aspect){camera.aspect=aspect;camera.updateProjectionMatrix();}
    engine.controls.target.set(pos.x,0,pos.z);
    elapsed+=dt;
    if(elapsed>1){
      hud.querySelector('span').textContent=nearest(pos.x,pos.z)?.name||'Wixams';
      elapsed=0;
    }
    return camera;
  }
  return {enter,tick};
}
