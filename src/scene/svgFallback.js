import { comparableEstimate } from '../data/comparableSales.js';
import comparableSales from '../data/comparable-sales.json' with { type: 'json' };
import { homeMediaForPlot } from '../data/homeMedia.js';
import { homeMediaMarkup } from '../ui/homeMediaMarkup.js';
import {locationGroups, locationOptions, trailMarkup, plotsAtLocation, locationForPlot, plotOptions} from '../data/locationNavigation.js';
import {areaEvidenceLinks, budgetPanel} from '../ui/budget.js';
import {latLonToScene} from '../data/projection.js';
import { DEVELOPER_STYLES, formatPlotPrice, getPriceSourceLinkLabel, getPriceSourceLinkUrl } from '../data/filters.js';
import {houseTypeDisplayLabel,plotDisplayLabel} from '../data/plotLabels.js';

const SVG_NS = 'http://www.w3.org/2000/svg';

function el(tag, attrs = {}, text = null) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v != null) node.setAttribute(k, String(v));
  }
  if (text != null) node.textContent = text;
  return node;
}

export function ptsAttr(pts) {
  return pts.map(([x, z]) => `${x},${z}`).join(' ');
}

function escHtml(s) {
  return String(s ?? '')
    .replaceAll('&', '&amp;')
    .replaceAll('<', '&lt;')
    .replaceAll('>', '&gt;')
    .replaceAll('"', '&quot;');
}

/**
 * Independent pan-and-zoomable 2D SVG map rendered from the exact same vector
 * datasets when WebGL initialization fails (or via #fallback=svg).
 */
export function mountSvgFallback(stage, uiRoot, data, { reason = 'WebGL unavailable' } = {}) {
  stage.replaceChildren();
  uiRoot.replaceChildren();

  const ctx = data.context || {};
  const plots = data.allPlots || [...(data.plots?.plots || []), ...(data.developerPlans?.plots || [])];
  const parcels = data.developerParcels || data.developerPlans?.parcels || [];

  const villages = (data.zones?.features || []).filter(f =>
    f.properties.category === 'village' && f.geometry.type === 'Polygon'
  ).map(({properties,geometry}) => ({
    ...properties, pts: geometry.coordinates[0].map(([lon,lat]) => {
      const {x,z} = latLonToScene(lat,lon);
      return [x,z];
    })
  }));
  const greenway = parcels.filter(p => p.id.endsWith('-greenway-view'));
  const zones = greenway.length ? [{id:'greenway-view',name:'Greenway View',pts:greenway.flatMap(p=>p.pts)}] : [];
  const places = [...villages,...zones,...parcels];
  const locationIndex = locationGroups(villages, parcels);

  const ROAD_STYLE = {
    trunk: { w: 11.5, c: '#565e66' },
    primary: { w: 9.2, c: '#626a72' },
    secondary: { w: 8.0, c: '#737b83' },
    tertiary: { w: 6.8, c: '#828a92' },
    residential: { w: 5.5, c: '#8e959c' },
    service: { w: 3.5, c: '#a4a9ad' },
    service_minor: { w: 2.6, c: '#b7bcbe' },
    construction: { w: 5.0, c: '#c2a378' },
    planned_primary: { w: 7.4, c: '#a4947c', dash: '10 6' },
    planned_residential: { w: 5.2, c: '#b0a38e', dash: '8 5' },
    path: { w: 2.0, c: '#cfc7b5' },
  };
  const MINOR_SVC = new Set(['driveway', 'parking_aisle', 'drive-through']);

  let vb = { x: -1200, y: -900, w: 2200, h: 1700 };

  const svg = el('svg', {
    class: 'svg-fallback-map',
    viewBox: `${vb.x} ${vb.y} ${vb.w} ${vb.h}`,
    role: 'img',
    'aria-label': 'Wixams 2D Vector Map fallback',
  });
  svg.appendChild(el('rect', { x: -4000, y: -4000, width: 8000, height: 8000, fill: '#edf1ea' }));

  const gGreens = el('g', { id: 'svg-greens' });
  const gWater = el('g', { id: 'svg-water' });
  const gParcels = el('g', { id: 'svg-parcels' });
  const gRoads = el('g', { id: 'svg-roads' });
  const gOsmBldgs = el('g', { id: 'svg-osm-bldgs' });
  const gPlots = el('g', { id: 'svg-plots' });
  const gLabels = el('g', { id: 'svg-labels' });
  const lawns = el('g', {id:'svg-lawns', fill:'#accb88', display:'none','pointer-events':'none'});
  const fences = el('g', {id:'svg-fences', stroke:'#647a5b','stroke-width':0.18,'stroke-dasharray':'1.1 0.8',display:'none','pointer-events':'none'});
  for (const g of data.siteDetails?.gardens || []) {
    lawns.append(el('polygon', {points:ptsAttr(g.pts), 'data-plot':g.plotId}));
  }
  for (const f of data.siteDetails?.fences || []) {
    fences.append(el('polyline', {points:ptsAttr([f.p0,f.p1]), fill:'none'}));
  }
  svg.append(gGreens, gWater, gParcels, lawns, gRoads, gOsmBldgs, fences, gPlots, gLabels);

  const greenColors = { grass: '#ccdab8', park: '#bad0a4', wood: '#9cb48a', pitch: '#a4c48c' };
  for (const g of ctx.greens || []) {
    if (!g.pts?.length) continue;
    gGreens.appendChild(el('polygon', { points: ptsAttr(g.pts), fill: greenColors[g.kind] || '#bad0a4', stroke: 'none' }));
  }

  for (const wp of ctx.waterPolys || []) {
    if (!wp.pts?.length) continue;
    gWater.appendChild(el('polygon', { points: ptsAttr(wp.pts), fill: '#86b4c4', stroke: 'none' }));
  }
  for (const wl of ctx.waterLines || []) {
    if (!wl.pts?.length) continue;
    gWater.appendChild(el('polyline', {
      points: ptsAttr(wl.pts),
      fill: 'none',
      stroke: '#86b4c4',
      'stroke-width': wl.cls === 'river' ? 6 : 2.6,
      'stroke-linecap': 'round',
      'stroke-linejoin': 'round',
    }));
  }

  for (const pr of parcels) {
    if (!pr.pts?.length) continue;
    const color = DEVELOPER_STYLES[pr.developer]?.color || '#3a6cac';
    const poly = el('polygon', {
      points: ptsAttr(pr.pts),
      fill: color,
      'fill-opacity': '0.11',
      stroke: color,
      'stroke-width': '2',
      'stroke-dasharray': pr.isProposed ? '10 6' : null,
      class: 'svg-clickable',
    });
    poly.addEventListener('click', () => showCard(pr.name, pr.developer, `${pr.unitSummary || ''} · ${pr.priceRangeLabel || ''}`, pr.note));
    gParcels.appendChild(poly);
  }

  for (const rd of ctx.roads || []) {
    if (!rd.pts?.length) continue;
    const key = rd.cls === 'service' && MINOR_SVC.has(rd.svc) ? 'service_minor' : rd.cls;
    const st = ROAD_STYLE[key];
    if (!st) continue;
    gRoads.appendChild(el('polyline', {
      points: ptsAttr(rd.pts),
      fill: 'none',
      stroke: st.c,
      'stroke-width': st.w,
      'stroke-linecap': 'round',
      'stroke-linejoin': 'round',
      'stroke-dasharray': st.dash || null,
    }));
  }

  for (const b of ctx.buildings || []) {
    if (!b.pts?.length) continue;
    gOsmBldgs.appendChild(el('polygon', { points: ptsAttr(b.pts), fill: '#dfd6c5', stroke: '#a8a29a', 'stroke-width': '0.5' }));
  }

  let conceptualVisible = true;
  const plotNodes = new Map();
  for (const p of plots) {
    if (!p.footprint?.length) continue;
    const isHero = p.id === 'V2-BARRATT-476';
    const isPlotBoundary = p.geometryAccuracy === 'site_plan_plot_boundary';
    const color = isHero ? '#1d6f56' : (DEVELOPER_STYLES[p.developer]?.color || '#7892a8');
    const poly = el('polygon', {
      points: ptsAttr(p.footprint),
      fill: p.roadConflict ? '#f59e0b' : color,
      'fill-opacity': isPlotBoundary ? '0.25' : p.roadConflict ? '0.36' : p.isProposed ? '0.68' : '0.92',
      stroke: isHero ? '#0f3f31' : '#26302d',
      'stroke-width': isHero ? '1.8' : '0.6',
      'stroke-dasharray': isPlotBoundary ? '2 2' : null,
      class: 'svg-clickable',
    });
    poly.addEventListener('click', () => navigate('plot:'+p.id));
    plotNodes.set(p,poly);
    gPlots.appendChild(poly);
  }

  for (const pr of parcels) {
    if (!pr.pts?.length) continue;
    const xs = pr.pts.map((q) => q[0]);
    const zs = pr.pts.map((q) => q[1]);
    const [cx, cz] = Array.isArray(pr.labelXZ)
      ? pr.labelXZ
      : [(Math.min(...xs) + Math.max(...xs)) * 0.5, (Math.min(...zs) + Math.max(...zs)) * 0.5];
    const lbl = el('text', {
      x: cx.toFixed(1),
      y: cz.toFixed(1),
      'text-anchor': 'middle',
      class: 'svg-parcel-label',
    }, pr.name.replace('Willow Grove · ', ''));
    gLabels.appendChild(lbl);
  }

  const villageLabels = el('g');
  for (const v of villages) {
    const [x,y] = v.centroidXZ;
    villageLabels.append(el('text',{x,y,'text-anchor':'middle',class:'svg-parcel-label'},v.name.split(' - ').at(-1)));
  }
  svg.append(villageLabels);
  stage.appendChild(svg);

  // Header + notice + quick jump controls + detail card
  const bar = document.createElement('header');
  bar.className = 'topbar svg-header';
  bar.innerHTML = `
    <div class="topbar__brand">
      <div>
        <div class="topbar__eyebrow">2D VECTOR MAP FALLBACK · ${escHtml(reason.toUpperCase())}</div>
        <h1 class="topbar__title">Wixams <span>2D</span></h1>
      </div>
    </div>
    <nav class="topbar__views">
      <button type="button" class="view-pill" id="svg-jump-476">Plot 476</button>
      <select aria-label="Go to development" id="svg-place">
        <option value="">Whole town</option>
        <option value="476">Plot 476</option>
        ${locationOptions(locationIndex).replace('<option value="">Whole town</option>', '')}

      </select>
      <button type="button" class="view-pill" id="svg-jump-all">Whole Town</button>
    </nav>
    <nav id="svg-location-trail" class="location-trail" aria-label="Location breadcrumb"></nav>
    <select id="svg-plot" aria-label="Go to plot" hidden></select>
    <div class="topbar__meta">
      <label class="svg-toggle" title="Approximate private garden shapes and edge lines from source plans; not legal boundaries."><input type="checkbox" id="svg-fence-toggle" /> Indicative gardens &amp; edges</label>
      <label class="svg-toggle"><input type="checkbox" id="svg-proposed" checked /> Proposed</label>
    </div>
  `;
  uiRoot.appendChild(bar);

  const card = document.createElement('aside');
  card.className = 'svg-fallback-card';
  card.hidden = true;
  uiRoot.appendChild(card);
  let cardTemporarilyHiddenForBudget = false;

  const scaleEl = document.createElement('div');
  scaleEl.className = 'scale-bar svg-scale-bar';
  scaleEl.innerHTML = `<div class="scale-bar__line"></div><span>250 m</span>`;
  uiRoot.appendChild(scaleEl);

  function showCard(title, sub, meta, note, plot = null) {
    const media = homeMediaForPlot(plot);
    const estimate = comparableEstimate(plot, comparableSales, new Date().toISOString().slice(0,10));
    const money = n => '£'+Math.round(n).toLocaleString('en-GB');
    const areaReference = plot?.areaReference;
    const priceSourceUrl = areaEvidenceLinks({sources:[getPriceSourceLinkUrl(plot)]})[0];
    const areaSourceLinks = areaEvidenceLinks(areaReference).map((url, index) => `<a href="${escHtml(url)}" target="_blank" rel="noopener noreferrer">Area source ${index + 1}</a>`).join(' · ');
    const areaRange = areaReference && Number.isFinite(Number(areaReference.min)) && Number.isFinite(Number(areaReference.max))
      ? `${Number(areaReference.min).toLocaleString('en-GB')}${Number(areaReference.min) === Number(areaReference.max) ? '' : `–${Number(areaReference.max).toLocaleString('en-GB')}`} ${escHtml(areaReference.unit || 'ft²')}`
      : '';
    card.hidden = false;
    card.innerHTML = `
      <button type="button" class="svg-card-close" aria-label="Close">×</button>
      <strong>${escHtml(title)}</strong>
      <div class="svg-card-sub">${escHtml(sub)}</div>
      ${Number.isFinite(plot?.bedrooms) ? `<div class="svg-card-specs">${plot.bedrooms} ${plot.bedrooms === 1 ? 'bedroom' : 'bedrooms'}</div>` : ''}
      <div class="svg-card-meta">${escHtml(meta)}</div>
      ${priceSourceUrl ? `<p class="svg-card-source">Price source · <a href="${escHtml(priceSourceUrl)}" target="_blank" rel="noopener noreferrer">${escHtml(getPriceSourceLinkLabel(plot?.priceBasis))}</a></p>` : ''}
      ${plot?.priceSource && plot?.priceBasis === 'listed_plot_price_range' ? `<p class="svg-card-source">${escHtml(plot.priceSource)}</p>` : ''}
      ${areaRange ? `<p class="svg-card-source">Reference area estimate · ${areaRange}${areaReference.basis ? ` · ${escHtml(areaReference.basis)}` : ''}${areaSourceLinks ? ` · ${areaSourceLinks}` : ''}</p>` : ''}
      ${note ? `<p>${escHtml(note)}</p>` : ''}
      ${estimate.status === 'estimate' ? `<p>Comparable sales estimate · ${money(estimate.median)} median · ${money(estimate.lower)}–${money(estimate.upper)} middle 50% · ${estimate.count} sales · ${escHtml(estimate.scope)} · ${estimate.from} to ${estimate.to} · ${escHtml(estimate.sources.join(' / '))}</p>` : ''}
      ${media ? homeMediaMarkup(media) : ''}
      ${plot?.houseType ? `<button type="button" class="svg-matching-types">Show matching plots</button>` : ''}
    `;
    const matching = card.querySelector('.svg-matching-types');
    if (matching && plot) matching.onclick = () => {
      const hash = new URLSearchParams(location.hash.slice(1));
      const criteria = JSON.stringify({developer:plot.developer,houseType:plot.houseType});
      hash.set('bf',criteria);
      hash.set('fallback','svg');
      history.pushState(null,'','#'+hash);
      budget.restore(criteria);
      refreshBudget();
      budget.panel.open = true;
    };
    card.querySelector('.svg-card-close').onclick = () => {
      card.hidden = true;
      cardTemporarilyHiddenForBudget = false;
      const detailNote = budget.panel.querySelector('.budget-detail-note');
      if (typeof detailNote?.remove === 'function') detailNote.remove();
    };
    syncBudgetCardVisibility();
  }

  function applyVb() {
    svg.setAttribute('viewBox', `${vb.x.toFixed(1)} ${vb.y.toFixed(1)} ${vb.w.toFixed(1)} ${vb.h.toFixed(1)}`);
    const pxPerM = (stage.clientWidth || window.innerWidth) / vb.w;
    gLabels.setAttribute('display', pxPerM > 0.9 && pxPerM < 5 ? 'inline' : 'none');
    villageLabels.setAttribute('display',pxPerM <= 0.9 ? 'inline' : 'none');
    for (const label of [...gLabels.children,...villageLabels.children]) {
      label.style.fontSize = (13/pxPerM)+'px';
      label.style.strokeWidth = (3/pxPerM)+'px';
      if (typeof label.getBBox === 'function') {
        const box = label.getBBox();
        const edge = 2 / pxPerM;
        const fullyVisible = box.x >= vb.x + edge
          && box.y >= vb.y + edge
          && box.x + box.width <= vb.x + vb.w - edge
          && box.y + box.height <= vb.y + vb.h - edge;
        label.setAttribute('visibility', fullyVisible ? 'visible' : 'hidden');
      }
    }
    const targets = [2, 5, 10, 25, 50, 100, 250, 500];
    let best = 250;
    for (const m of targets) {
      if (m * pxPerM >= 55 && m * pxPerM <= 180) { best = m; break; }
    }
    scaleEl.querySelector('.scale-bar__line').style.width = `${Math.round(best * pxPerM)}px`;
    scaleEl.querySelector('span').textContent = `${best} m`;
  }

  function focusBox(cx, cz, spanM) {
    const aspect = (stage.clientWidth || window.innerWidth) / Math.max(1, stage.clientHeight || window.innerHeight);
    vb = { x: cx - spanM * aspect * 0.5, y: cz - spanM * 0.5, w: spanM * aspect, h: spanM };
    applyVb();
  }

  function showPlot(id) {
    const p=plots.find(x=>x.id===id);
    if (!p) return;
    focusBox(p.x,p.z,180);
    showCard(plotDisplayLabel(p)+' · '+houseTypeDisplayLabel(p),p.developer,formatPlotPrice(p),p.roadConflict || p.planningNote || p.constructionNote || '',p);
  }
  const picker = bar.querySelector('#svg-place');
  const fenceToggle = bar.querySelector('#svg-fence-toggle');
  const renderFences = () => {
    const display = fenceToggle.checked ? 'inline' : 'none';
    lawns.setAttribute('display', display);
    fences.setAttribute('display', display);
  };
  function goToPlace(id) {
    const parcel = places.find(p => p.id === id);
    picker.value = parcel?.id || '';
    card.hidden = true;
    const points = parcel?.pts || [[-1200,-900],[1000,800],...places.flatMap(p=>p.pts || [])];
    const xs = points.map(q=>q[0]), zs = points.map(q=>q[1]);
    const left = Math.min(...xs), right = Math.max(...xs);
    const top = Math.min(...zs), bottom = Math.max(...zs);
    const w = stage.clientWidth, h = stage.clientHeight;
    const pad = bar.getBoundingClientRect().bottom + 12;
    const m = Math.max((right-left)/Math.max(1,w-44),(bottom-top)/Math.max(1,h-pad-52));
    focusBox((left+right)/2,(top+bottom)/2-(pad-52)*m/2,h*m);
  }
  function navigate(id, refocus = true) {
    const hash = new URLSearchParams(location.hash.slice(1));
    hash.set('fallback','svg');
    if (id === '476') id = 'plot:V2-BARRATT-476';
    if (id) hash.set('place',id);
    else hash.delete('place');
    hash.set('proposed',conceptualVisible ? '1' : '0');
    hash.set('fences',fenceToggle.checked ? '1' : '0');
    history.pushState(null,'','#'+hash);
    restore(refocus);
  }
  bar.querySelector('#svg-jump-476').onclick = () => navigate('476');
  picker.onchange = () => navigate(picker.value);
  const plotPicker=bar.querySelector('#svg-plot');
  plotPicker.onchange=()=>{ if(plotPicker.value) navigate('plot:'+plotPicker.value); };
  bar.querySelector('#svg-location-trail').addEventListener('click', e => {
    const button = e.target.closest('[data-location]');
    if (button) navigate(button.dataset.location === 'town' ? '' : button.dataset.location);
  });
  bar.querySelector('#svg-jump-all').onclick = () => navigate('');
  const budget = budgetPanel([...plotNodes.keys()], () => {
    const hash = new URLSearchParams(location.hash.slice(1));
    if (budget.serialize()) hash.set('bf',budget.serialize());
    else hash.delete('bf');
    hash.set('fallback','svg');
    history.pushState(null,'','#'+hash);
    refreshBudget();
  }, p => {
    budget.panel.open = false;
    navigate('plot:'+p.id);
  },true);
  uiRoot.appendChild(budget.panel);
  function syncBudgetCardVisibility() {
    const viewportWidth = stage.clientWidth || window.innerWidth || 1000;
    const detailNote = budget.panel.querySelector('.budget-detail-note');
    if (viewportWidth <= 600 && budget.panel.open) {
      if (!card.hidden) {
        const cardHasFocus = typeof card.contains === 'function'
          && card.contains(document.activeElement);
        card.hidden = true;
        cardTemporarilyHiddenForBudget = true;
        if (cardHasFocus) {
          const summary = budget.panel.querySelector('summary');
          if (typeof summary?.focus === 'function') summary.focus();
        }
      }
      if (cardTemporarilyHiddenForBudget && !detailNote) {
        const note = document.createElement('small');
        note.className = 'budget-detail-note';
        note.setAttribute('role', 'status');
        note.setAttribute('aria-live', 'polite');
        note.textContent = 'Plot details are tucked away while budget filters are open. Close Budget & results to restore them.';
        budget.panel.querySelector('.budget-status')?.after(note);
      }
    } else {
      if (cardTemporarilyHiddenForBudget) card.hidden = false;
      cardTemporarilyHiddenForBudget = false;
      if (typeof detailNote?.remove === 'function') detailNote.remove();
    }
  }
  budget.panel.addEventListener('toggle', syncBudgetCardVisibility);
  function refreshBudget() {
    const candidates = [...plotNodes.keys()].filter(p=>conceptualVisible || !p.isProposed);
    const matched = new Set(budget.update(candidates));
    for(const [plot,node] of plotNodes) node.setAttribute('display',matched.has(plot)?'inline':'none');
  }
  const proposed = bar.querySelector('#svg-proposed');
  let selection = '';
  function restore(refocus = true) {
    const hash = new URLSearchParams(location.hash.slice(1));
    const place = hash.get('place') || '';
    selection = place === '476' ? 'plot:V2-BARRATT-476' : place;
    const plot = selection.startsWith('plot:') ? plots.find(p=>p.id===selection.slice(5)) : null;
    const scope = plot ? locationForPlot(locationIndex,plot) : selection;
    const members=plotsAtLocation(locationIndex,scope,plots);
    const plotPicker=bar.querySelector('#svg-plot');
    plotPicker.hidden=!members.length;
    plotPicker.innerHTML=plotOptions(members,plot?.id);
    const trail = bar.querySelector('#svg-location-trail');
    trail.innerHTML = trailMarkup(locationIndex, scope);
    if (refocus) {
      if (plot) { picker.value=scope; showPlot(plot.id); }
      else goToPlace(selection);
    }
    budget.restore(hash.get('bf'));
    fenceToggle.checked = hash.get('fences') === '1';
    renderFences();
    conceptualVisible = proposed.checked = hash.get('proposed') !== '0';
    refreshBudget();
  };

  proposed.onchange = () => { conceptualVisible = proposed.checked; navigate(selection, false); };
  fenceToggle.onchange = () => navigate(selection, false);
  window.addEventListener('popstate', restore);

  // Pan & Wheel Zoom
  let dragging = null;
  svg.addEventListener('pointerdown', (e) => { dragging = { x: e.clientX, y: e.clientY, vbX: vb.x, vbY: vb.y }; });
  window.addEventListener('pointermove', (e) => {
    if (!dragging) return;
    const scaleX = vb.w / Math.max(1, stage.clientWidth || window.innerWidth);
    const scaleY = vb.h / Math.max(1, stage.clientHeight || window.innerHeight);
    vb.x = dragging.vbX - (e.clientX - dragging.x) * scaleX;
    vb.y = dragging.vbY - (e.clientY - dragging.y) * scaleY;
    applyVb();
  });
  window.addEventListener('pointerup', () => { dragging = null; });
  svg.addEventListener('wheel', (e) => {
    e.preventDefault();
    const factor = e.deltaY > 0 ? 1.15 : 0.87;
    const rect = svg.getBoundingClientRect();
    const rx = (e.clientX - rect.left) / rect.width;
    const ry = (e.clientY - rect.top) / rect.height;
    const nw = Math.max(80, Math.min(4500, vb.w * factor));
    const nh = Math.max(60, Math.min(3500, vb.h * factor));
    vb.x += (vb.w - nw) * rx;
    vb.y += (vb.h - nh) * ry;
    vb.w = nw;
    vb.h = nh;
    applyVb();
  }, { passive: false });

  window.addEventListener('resize', () => {
    focusBox(vb.x+vb.w/2,vb.y+vb.h/2,vb.h);
    syncBudgetCardVisibility();
  });
  restore();

  window.__wixams = {
    mode: 'svg-fallback',
    getStats: () => ({ plotCount: plots.length, parcelCount: parcels.length, roadCount: (ctx.roads || []).length, conceptualVisible }),
  };
}
