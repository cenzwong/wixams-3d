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
