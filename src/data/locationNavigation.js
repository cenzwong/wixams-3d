import {houseTypeDisplayLabel,plotDisplayLabel} from './plotLabels.js';

// Shared location hierarchy for the WebGL and SVG maps.
const escape = value => String(value ?? '').replaceAll('&','&amp;').replaceAll('<','&lt;')
  .replaceAll('>','&gt;').replaceAll('"','&quot;');

export function locationGroups(zones = [], parcels = []) {
  return zones.filter(z => z.category === 'village').map(v => ({
    id:v.id, name:v.name,
    parcels:parcels.filter(p => p.village === v.id)
      .sort((a,b) => String(a.developer).localeCompare(String(b.developer)) || a.name.localeCompare(b.name))
  }));
}
const isGreenway = p => p.id.endsWith('-greenway-view');

export function locationOptions(groups) {
  const option = (id,name) => '<option value="'+escape(id)+'">'+escape(name)+'</option>';
  const parcelOption = p => option(p.id,p.developer+' · '+p.name);
  return option('','Whole town') + groups.map(g => {
    const greenway=g.parcels.filter(isGreenway), ordinary=g.parcels.filter(p=>!isGreenway(p));
    return '<optgroup label="'+escape(g.name)+'">'+option(g.id,g.name+' · All')+
      ordinary.map(parcelOption).join('')+'</optgroup>'+
      (greenway.length ? '<optgroup label="'+escape(g.name+' · Greenway View')+'">'+
        option('greenway-view','Greenway View · All')+greenway.map(parcelOption).join('')+'</optgroup>' : '');
  }).join('');
}

export function locationTrail(groups,id) {
  const trail=[{id:'town',name:'Whole town'}];
  for (const g of groups) {
    const p=g.parcels.find(p=>p.id===id), greenway=g.parcels.some(isGreenway);
    if(g.id!==id && !p && !(id==='greenway-view' && greenway)) continue;
    trail.push({id:g.id,name:g.name.replace(/^Village \d+ - /,'')});
    if(id==='greenway-view' || (p && isGreenway(p))) trail.push({id:'greenway-view',name:'Greenway View'});
    if(p) trail.push({id:p.id,name:p.developer+' · '+p.name});
    break;
  }
  return trail;
}
export function trailMarkup(groups,id) {
  return locationTrail(groups,id).map((item,i,all) => i===all.length-1
    ? '<span aria-current="location">'+escape(item.name)+'</span>'
    : '<button type="button" data-location="'+escape(item.id)+'">'+escape(item.name)+'</button>'
  ).join('<span aria-hidden="true"> / </span>');
}

function containsPoint(points,x,z) {
  if(!points || points.length<3 || !Number.isFinite(x) || !Number.isFinite(z)) return false;
  let inside=false;
  for(let i=0,j=points.length-1;i<points.length;j=i++){
    const [a,b]=points[i], [c,d]=points[j];
    if((b>z)!==(d>z) && x<(c-a)*(z-b)/(d-b)+a) inside=!inside;
  }
  return inside;
}

export function plotsAtLocation(groups,id,plots) {
  const group=groups.find(g=>g.id===id);
  if(group) return plots.filter(p=>p.village===group.id);
  const parcels=groups.flatMap(g=>g.parcels).filter(p=>p.id===id ||
    (id==='greenway-view' && isGreenway(p)));
  if(!parcels.length) return [];
  return plots.filter(p=>{
    const location=locationForPlot(groups,p);
    return parcels.some(q=>q.id===location);
  }).sort((a,b)=>String(a.plotIdentityStatus ? a.plotOutlineIndex : a.plotNumber)
    .localeCompare(String(b.plotIdentityStatus ? b.plotOutlineIndex : b.plotNumber),undefined,{numeric:true}) || a.id.localeCompare(b.id));
}

export function locationForPlot(groups,plot) {
  if(!plot) return '';
  const parcels=groups.flatMap(g=>g.parcels);
  const matches=parcels.filter(p=>p.sitePlanId && p.sitePlanId===plot.sitePlanId);
  const exact=matches.length===1 ? matches[0] : null;
  const spatial=parcels.find(p=>p.village===plot.village && p.developer===plot.developer &&
    containsPoint(p.pts,plot.x,plot.z));
  return spatial?.id || exact?.id || plot.village || '';
}

export function plotOptions(plots,selected='') {
  const counts=new Map(), seen=new Map();
  const key=p=>p.plotIdentityStatus ? `outline:${p.id}` : String(p.plotNumber);
  for(const p of plots) counts.set(key(p),(counts.get(key(p)) || 0)+1);
  return '<option value="">Choose a plot</option>'+plots.map(p=>{
    const number=key(p), index=(seen.get(number) || 0)+1;
    seen.set(number,index);
    const suffix=counts.get(number)>1 ? ' · Record '+index+' of '+counts.get(number) : '';
    return '<option value="'+escape(p.id)+'"'+(p.id===selected?' selected':'')+'>'+
      escape(plotDisplayLabel(p)+' · '+houseTypeDisplayLabel(p)+suffix)+'</option>';
  }).join('');
}
