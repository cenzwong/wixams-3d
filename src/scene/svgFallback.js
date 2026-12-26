import { DEVELOPER_STYLES, formatPlotPrice } from '../data/filters.js';

const SVG_NS = 'http://www.w3.org/2000/svg';

function el(tag, attrs = {}, text = null) {
  const node = document.createElementNS(SVG_NS, tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v != null) node.setAttribute(k, String(v));
  }
  if (text != null) node.textContent = text;
  return node;
}

function ptsAttr(pts) {
  return pts.map(([x, z]) => `${x.toFixed(1)},${z.toFixed(1)}`).join(' ');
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
  svg.append(gGreens, gWater, gParcels, gRoads, gOsmBldgs, gPlots, gLabels);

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
  const proposedNodes = [];
  for (const p of plots) {
    if (!p.footprint?.length) continue;
    const isHero = p.id === 'V2-BARRATT-476';
    const color = isHero ? '#1d6f56' : (DEVELOPER_STYLES[p.developer]?.color || '#7892a8');
    const poly = el('polygon', {
      points: ptsAttr(p.footprint),
      fill: p.roadConflict ? '#f59e0b' : color,
      'fill-opacity': p.roadConflict ? '0.36' : p.isProposed ? '0.68' : '0.92',
      stroke: isHero ? '#0f3f31' : '#26302d',
      'stroke-width': isHero ? '1.8' : '0.6',
      class: 'svg-clickable',
    });
    poly.addEventListener('click', () => {
      showCard(`Plot ${p.plotNumber} · ${p.houseType}`, p.developer, formatPlotPrice(p), p.roadConflict || p.planningNote || p.constructionNote || '');
    });
    if (p.isProposed) proposedNodes.push(poly);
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

  stage.appendChild(svg);

  // Header + notice + quick jump controls + detail card
  const bar = document.createElement('header');
  bar.className = 'topbar';
  bar.innerHTML = `
    <div class="topbar__brand">
      <div>
        <div class="topbar__eyebrow">2D VECTOR MAP FALLBACK · ${escHtml(reason.toUpperCase())}</div>
        <h1 class="topbar__title">Wixams <span>2D</span></h1>
      </div>
    </div>
    <nav class="topbar__views">
      <button type="button" class="view-pill" id="svg-jump-476">Plot 476</button>
      <button type="button" class="view-pill" id="svg-jump-dwh">DWH R6–R7</button>
      <button type="button" class="view-pill" id="svg-jump-dwh-r1a">DWH R1a</button>
      <button type="button" class="view-pill" id="svg-jump-tilia">Tilia GW</button>
      <button type="button" class="view-pill" id="svg-jump-hopkins">Hopkins GW</button>
      <button type="button" class="view-pill" id="svg-jump-all">Whole Town</button>
    </nav>
    <div class="topbar__meta">
      <label class="svg-toggle"><input type="checkbox" id="svg-proposed" checked /> Proposed</label>
    </div>
  `;
  uiRoot.appendChild(bar);

  const card = document.createElement('aside');
  card.className = 'svg-fallback-card';
  card.hidden = true;
  uiRoot.appendChild(card);

  const scaleEl = document.createElement('div');
  scaleEl.className = 'scale-bar svg-scale-bar';
  scaleEl.innerHTML = `<div class="scale-bar__line"></div><span>250 m</span>`;
  uiRoot.appendChild(scaleEl);

  function showCard(title, sub, meta, note) {
    card.hidden = false;
    card.innerHTML = `
      <button type="button" class="svg-card-close" aria-label="Close">×</button>
      <strong>${escHtml(title)}</strong>
      <div class="svg-card-sub">${escHtml(sub)}</div>
      <div class="svg-card-meta">${escHtml(meta)}</div>
      ${note ? `<p>${escHtml(note)}</p>` : ''}
    `;
    card.querySelector('.svg-card-close').onclick = () => { card.hidden = true; };
  }

  function applyVb() {
    svg.setAttribute('viewBox', `${vb.x.toFixed(1)} ${vb.y.toFixed(1)} ${vb.w.toFixed(1)} ${vb.h.toFixed(1)}`);
    const pxPerM = (stage.clientWidth || window.innerWidth) / vb.w;
    const targets = [25, 50, 100, 250, 500];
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

  bar.querySelector('#svg-jump-476').onclick = () => {
    const p = plots.find((x) => x.id === 'V2-BARRATT-476');
    if (p) { focusBox(p.x, p.z, 180); showCard(`Plot 476 · ${p.houseType}`, p.developer, formatPlotPrice(p), p.planningNote || ''); }
  };
  bar.querySelector('#svg-jump-dwh').onclick = () => {
    const pr = parcels.find((x) => x.id === 'parcel-dwh-willow-grove');
    if (pr) { focusBox(95, 25, 360); showCard(pr.name, pr.developer, `${pr.unitSummary} · ${pr.priceRangeLabel}`, pr.note); }
  };
  bar.querySelector('#svg-jump-dwh-r1a').onclick = () => {
    const pr = parcels.find((x) => x.id === 'parcel-dwh-r1a');
    if (pr) { focusBox(145, 210, 320); showCard(pr.name, pr.developer, `${pr.unitSummary} · ${pr.priceRangeLabel}`, pr.note); }
  };
  bar.querySelector('#svg-jump-tilia').onclick = () => {
    const pr = parcels.find((x) => x.id === 'parcel-tilia-greenway-view');
    if (pr) { focusBox(-585, 130, 340); showCard(pr.name, pr.developer, `${pr.unitSummary} · ${pr.priceRangeLabel}`, pr.note); }
  };
  bar.querySelector('#svg-jump-hopkins').onclick = () => {
    const pr = parcels.find((x) => x.id === 'parcel-hopkins-greenway-view');
    if (pr) { focusBox(-615, 245, 340); showCard(pr.name, pr.developer, `${pr.unitSummary} · ${pr.priceRangeLabel}`, pr.note); }
  };
  bar.querySelector('#svg-jump-all').onclick = () => { vb = { x: -1200, y: -900, w: 2200, h: 1700 }; applyVb(); };
  bar.querySelector('#svg-proposed').onchange = (e) => {
    conceptualVisible = e.target.checked;
    for (const n of proposedNodes) n.setAttribute('display', conceptualVisible ? '' : 'none');
  };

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

  window.addEventListener('resize', applyVb);
  applyVb();

  window.__wixams = {
    mode: 'svg-fallback',
    getStats: () => ({ plotCount: plots.length, parcelCount: parcels.length, roadCount: (ctx.roads || []).length, conceptualVisible }),
  };
}
