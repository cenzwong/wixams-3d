import * as THREE from 'three';
import {houseTypeDisplayLabel,plotDisplayLabel} from '../data/plotLabels.js';

function parcelCentroid(pts) {
  if (!pts || !pts.length) return [0, 0];
  const ring = pts.length > 2 && pts[0][0] === pts[pts.length - 1][0] && pts[0][1] === pts[pts.length - 1][1]
    ? pts.slice(0, -1)
    : pts;
  const cx = ring.reduce((s, p) => s + p[0], 0) / ring.length;
  const cz = ring.reduce((s, p) => s + p[1], 0) / ring.length;
  return [cx, cz];
}

/**
 * Projects curated 3D anchor points (villages, dynamic developer-parcel badges
 * with responsible developer & guide price range, proposed infrastructure,
 * streets, and Plot 476 hero marker) to lightweight HTML pills.
 */
export function createLabelsOverlay(container, { onSelect } = {}) {
  const layer = document.createElement('div');
  layer.className = 'labels-layer';
  container.appendChild(layer);

  const items = [];
  const tmp = new THREE.Vector3();
  const lastProjection = new THREE.Matrix4();
  const projection = new THREE.Matrix4();
  let dirty = true;
  let previousWidth, previousHeight, previousDistance;
  let visible = true;
  let selectedItem = null;

  const KIND_PRIORITY = {
    selected: 100,
    hero: 90,
    developer: 60,
    village: 45,
    proposed: 45,
    park: 35,
    street: 20,
    town: 15,
  };

  function addLabel({ id, text, sub, x, y = 16, z, kind = 'town', minDist = 0, maxDist = 9999, priority = null, payload }) {
    const el = document.createElement('button');
    el.type = 'button';
    el.className = `map-label map-label--${kind}`;
    el.innerHTML = sub ? `<strong>${text}</strong><span>${sub}</span>` : `<strong>${text}</strong>`;
    if (onSelect) {
      el.addEventListener('click', (ev) => {
        ev.stopPropagation();
        onSelect({ id, kind, payload });
      });
    }
    layer.appendChild(el);
    const it = {
      id,
      el,
      pos: new THREE.Vector3(x, y, z),
      minDist,
      maxDist,
      priority: priority ?? KIND_PRIORITY[kind] ?? 10,
      w: 0,
      h: 0,
    };
    items.push(it);
    return it;
  }

  function populate({ zones, plots, context, parcels = [] }) {
    dirty = true;
    layer.replaceChildren();
    items.length = 0;

    // 1. Key village / infrastructure / proposed labels (far view)
    const zoneLabels = new Map([
      ['v1-lakeview', { text: 'Lakeview', sub: 'Village 1 · Built', minDist: 920, maxDist: 3800 }],
      ['v2-willow-grove', { text: 'Willow Grove', sub: 'Village 2', minDist: 2200, maxDist: 3800 }],
      ['v3-cromwell-place', { text: 'Cromwell Place', sub: 'Village 3', minDist: 2200, maxDist: 3800 }],
      ['v4-harrowden-green', { text: 'Harrowden Green', sub: 'Village 4', minDist: 2200, maxDist: 3800 }],
      ['station-quarter', { text: 'Wixams Station', sub: 'Planned 2030', kind: 'proposed', minDist: 280, maxDist: 3400 }],
      ['wixams-town-park', { text: 'Town Park', kind: 'park', minDist: 0, maxDist: 1400 }],
      ['land-south-of-wixams', { text: 'Land South of Wixams', sub: 'Appeal · Proposed', kind: 'proposed', minDist: 550, maxDist: 3200 }],
      ['wixam-park', { text: 'Wixam Park', sub: 'Proposed', kind: 'proposed', minDist: 550, maxDist: 3200 }],
    ]);

    for (const f of zones?.features || []) {
      const id = f.properties.id;
      const cfg = zoneLabels.get(id);
      if (!cfg) continue;
      const [x, z] = f.properties.centroidXZ;
      addLabel({
        id,
        text: cfg.text,
        sub: cfg.sub,
        x,
        y: cfg.kind === 'park' ? 10 : 24,
        z,
        kind: cfg.kind || 'village',
        minDist: cfg.minDist ?? 280,
        maxDist: cfg.maxDist,
        payload: { type: 'zone', feature: f },
      });
    }

    // 1b. Dynamic developer parcel badges — compact non-overlapping labels
    //     positioned at each corrected parcel centroid showing Developer & price.
    const compactParcelLabels = new Map([
      ['parcel-barratt-31', (pr) => ['Barratt 3.1', (pr.priceRangeLabel || '').replace(/\s+/g, '') || 'Willow Grove']],
      ['parcel-barratt-r8r9', (pr) => ['Barratt R8–R9', (pr.priceRangeLabel || '').replace(/\s+/g, '') || 'Willow Grove']],
      ['parcel-dwh-31', () => ['DWH 3.1', '£426k–£835k']],
      ['parcel-dwh-willow-grove', () => ['DWH R6–R7', '£426k–£835k']],
      ['parcel-dwh-r1a', () => ['DWH R1a', 'Approved · £426k–£835k']],
      ['parcel-tilia-greenway-view', () => ['Tilia · Greenway', 'From £420k']],
      ['parcel-hopkins-greenway-view', () => ['Hopkins · Greenway', 'From £420k']],
      ['parcel-vistry-32', () => ['Vistry / Amplius', '133 homes']],
      ['parcel-royal-gardens', () => ['Abbey', '£239k–£635k']],
      ['parcel-cromwell-place-tw', () => ['Taylor Wimpey', '£445k–£600k+']],
      ['parcel-brook-meadows', () => ['Bellway', '£365k–£630k']],
      ['parcel-town-centre', () => ['Town Centre', 'Proposed · 26/00991/REM']],
      ['parcel-unallocated-v33', () => ['Unallocated V3.3', 'Future housing']],
    ]);
    for (const pr of parcels) {
      if (!pr.pts || pr.pts.length < 3) continue;
      const [cx, cz] = Array.isArray(pr.labelXZ) ? pr.labelXZ : parcelCentroid(pr.pts);
      const fmt = compactParcelLabels.get(pr.id);
      const [text, sub] = fmt
        ? fmt(pr)
        : [pr.developer, pr.priceRangeLabel || ''];
      addLabel({
        id: `parcel-${pr.id}`,
        text,
        sub,
        x: cx,
        y: 21,
        z: cz,
        kind: pr.isProposed ? 'proposed' : 'developer',
        minDist: 200,
        maxDist: 2600,
        payload: { type: 'parcel', parcel: pr },
      });
    }

    // 2. Plot 476 · Norbury Hero Pin (with exact listed price!)
    const hero = (plots || []).find((p) => p.id === 'V2-BARRATT-476');
    if (hero) {
      addLabel({
        id: 'hero-476',
        text: 'Plot 476 · Norbury',
        sub: `${hero.priceFormatted || '£409,995'} · 3D ↗`,
        x: hero.x,
        y: 16.5,
        z: hero.z,
        kind: 'hero',
        minDist: 0,
        maxDist: 1450,
        payload: { type: 'plot', plot: hero },
      });
    }

    // 3. Key town & developer street labels (shown when zoomed in)
    const wantStreets = new Set([
      'Alder Street',
      'Hazel Road',
      'Larch Drive',
      'Four Acre Drive',
      'Rowan Road',
      'Primrose Drive',
      'Bellflower Road',
      'Sunflower Road',
      'Rosemary Lane',
      'Magnolia Way',
      'Orchid Way',
      'Verde Avenue',
      'Mahogany Road',
      'Emmer Drive',
      'Harvest Grove',
      'Redwinter Road',
      'Sorrel Lane',
      'Lovage Drive',
      'Parsley Lane',
      'Oregano Way',
      'Kendal Drive',
      'Beeston Way',
      'Middleham Road',
      'Brookside Road',
      'Southern Cross',
      'Bedford Road',
      'Green Lane',
      'Brooklands Avenue',
    ]);
    const streetBuckets = new Map();
    for (const rd of context?.roads || []) {
      if (!rd.name || !wantStreets.has(rd.name) || !rd.pts?.length) continue;
      const mid = rd.pts[Math.floor(rd.pts.length / 2)];
      if (!streetBuckets.has(rd.name)) streetBuckets.set(rd.name, []);
      streetBuckets.get(rd.name).push(mid);
    }
    for (const [name, pts] of streetBuckets.entries()) {
      const cx = pts.reduce((s, p) => s + p[0], 0) / pts.length;
      const cz = pts.reduce((s, p) => s + p[1], 0) / pts.length;
      addLabel({
        id: `street-${name}`,
        text: name,
        x: cx,
        y: 6,
        z: cz,
        kind: 'street',
        minDist: 0,
        maxDist: 520,
        payload: { type: 'street', name, x: cx, z: cz },
      });
    }
  }

  function setSelectedPlot(plot) {
    dirty = true;
    if (selectedItem) {
      selectedItem.el.remove();
      const idx = items.indexOf(selectedItem);
      if (idx >= 0) items.splice(idx, 1);
      selectedItem = null;
    }
    if (!plot || plot.id === 'V2-BARRATT-476') return;
    selectedItem = addLabel({
      id: `selected-${plot.id}`,
      text: `${plotDisplayLabel(plot)} · ${houseTypeDisplayLabel(plot)}`.trim(),
      sub: `${plot.developer || ''}`,
      x: plot.x,
      y: 16,
      z: plot.z,
      kind: 'hero',
      priority: 100,
      minDist: 0,
      maxDist: 1600,
      payload: { type: 'plot', plot },
    });
  }

  function update(camera, controls, effectiveDist = null) {
    if (!visible) {
      layer.style.display = 'none';
      return;
    }
    layer.style.display = '';
    const w = container.clientWidth || window.innerWidth;
    const h = container.clientHeight || window.innerHeight;
    const camDist = effectiveDist != null ? effectiveDist : camera.position.distanceTo(controls.target);

    // UI updates precede renderer.render, so use this frame's camera matrices.
    camera.updateMatrixWorld();
    projection.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse);
    if (!dirty && w === previousWidth && h === previousHeight &&
        camDist === previousDistance && projection.equals(lastProjection)) return;
    if (w !== previousWidth || h !== previousHeight) {
      for (const it of items) it.w = it.h = 0;
    }
    dirty = false;
    previousWidth = w;
    previousHeight = h;
    previousDistance = camDist;
    lastProjection.copy(projection);
    const candidates = [];
    for (const it of items) {
      if (camDist < it.minDist || camDist > it.maxDist) {
        it.el.style.display = 'none';
        continue;
      }
      tmp.copy(it.pos).project(camera);
      if (tmp.z < -1 || tmp.z > 1 || tmp.x < -1.08 || tmp.x > 1.08 || tmp.y < -1.08 || tmp.y > 1.08) {
        it.el.style.display = 'none';
        continue;
      }
      const px = (tmp.x * 0.5 + 0.5) * w;
      const py = (-tmp.y * 0.5 + 0.5) * h;
      candidates.push({ it, px, py });
    }

    // Priority sort: selected plot (100) > hero 476 (90) > developer parcel (60) > village (45) > park (35) > street (20)
    candidates.sort((a, b) => b.it.priority - a.it.priority);

    const pad = 6;
    const placed = [];
    for (const c of candidates) {
      const { it, px, py } = c;
      if (!it.w || !it.h) {
        it.el.style.display = '';
        it.el.style.visibility = 'hidden';
        it.w = Math.max(40, it.el.offsetWidth || 96);
        it.h = Math.max(18, it.el.offsetHeight || 28);
        it.el.style.visibility = '';
      }
      const x0 = px - it.w * 0.5 - pad;
      const x1 = px + it.w * 0.5 + pad;
      const y0 = py - it.h - pad;
      const y1 = py + pad;

      let collides = false;
      for (const box of placed) {
        if (x0 < box[1] && x1 > box[0] && y0 < box[3] && y1 > box[2]) {
          collides = true;
          break;
        }
      }
      if (collides && it.priority < 90) {
        it.el.style.display = 'none';
        continue;
      }
      placed.push([x0, x1, y0, y1]);
      it.el.style.display = '';
      it.el.style.zIndex = String(it.priority);
      it.el.style.transform = `translate3d(${px.toFixed(1)}px, ${py.toFixed(1)}px, 0) translate(-50%, -100%)`;
    }
  }

  return {
    populate,
    update,
    setSelectedPlot,
    setVisible(v) {
      dirty = true;
      visible = Boolean(v);
      layer.style.display = visible ? '' : 'none';
    },
  };
}
