import * as THREE from 'three';

/**
 * Projects curated 3D anchor points (villages, proposed infrastructure, streets,
 * and Plot 476 hero marker) to lightweight HTML pills with distance-based LOD.
 */
export function createLabelsOverlay(container, { onSelect } = {}) {
  const layer = document.createElement('div');
  layer.className = 'labels-layer';
  container.appendChild(layer);

  const items = [];
  const tmp = new THREE.Vector3();
  let visible = true;

  function addLabel({ id, text, sub, x, y = 16, z, kind = 'town', minDist = 0, maxDist = 9999, payload }) {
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
    items.push({ el, pos: new THREE.Vector3(x, y, z), minDist, maxDist });
  }

  function populate({ zones, plots, context }) {
    layer.replaceChildren();
    items.length = 0;

    // 1. Key village / infrastructure / proposed labels (far view)
    const zoneLabels = new Map([
      ['v1-lakeview', { text: 'Lakeview', sub: 'Village 1', minDist: 750, maxDist: 3400 }],
      ['v2-willow-grove', { text: 'Willow Grove', sub: 'Village 2 · Barratt & DWH', minDist: 820, maxDist: 3400 }],
      ['v3-cromwell-place', { text: 'Cromwell Place', sub: 'Village 3', minDist: 880, maxDist: 3400 }],
      ['v4-harrowden-green', { text: 'Harrowden Green', sub: 'Village 4', minDist: 820, maxDist: 3400 }],
      ['town-centre', { text: 'Town Centre', sub: 'Proposed · 26/00991/REM', kind: 'proposed', minDist: 0, maxDist: 2400 }],
      ['station-quarter', { text: 'Wixams Station', sub: 'Planned 2030', kind: 'proposed', minDist: 280, maxDist: 3000 }],
      ['wixams-town-park', { text: 'Town Park', kind: 'park', minDist: 0, maxDist: 1400 }],
      ['land-south-of-wixams', { text: 'Land South of Wixams', sub: 'Appeal · Proposed', kind: 'proposed', minDist: 450, maxDist: 2800 }],
      ['wixam-park', { text: 'Wixam Park', sub: 'Proposed', kind: 'proposed', minDist: 450, maxDist: 2800 }],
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

    // 1b. Developer parcel badges (clearly marks Tilia, Hopkins, Abbey, Taylor Wimpey, Vistry, Bellway, Barratt)
    const devBadges = [
      { id: 'dev-gw', text: 'Greenway View', sub: 'Tilia & Hopkins Homes', x: -600, z: 78, view: 'greenway-view' },
      { id: 'dev-ab', text: 'Royal Gardens', sub: 'Abbey New Homes', x: -492, z: -322, view: 'royal-gardens' },
      { id: 'dev-v32', text: 'Parcel 3.2 North', sub: 'Vistry / Amplius', x: -428, z: -540, view: 'parcel-32' },
      { id: 'dev-tw', text: 'Cromwell Place', sub: 'Taylor Wimpey', x: -285, z: -458, view: 'cromwell-place-tw' },
      { id: 'dev-bm', text: 'Brook Meadows', sub: 'Bellway Homes', x: -935, z: -20, view: 'brook-meadows' },
      { id: 'dev-dwh', text: 'East Crescent', sub: 'David Wilson Homes', x: 96, z: 54, view: 'v2-willow-grove' },
      { id: 'dev-wg31', text: 'Parcel 3.1', sub: 'Barratt Homes', x: -190, z: 365, view: 'willow-grove-31' },
    ];
    for (const db of devBadges) {
      addLabel({
        id: db.id,
        text: db.text,
        sub: db.sub,
        x: db.x,
        y: 19,
        z: db.z,
        kind: 'developer',
        minDist: 160,
        maxDist: 1750,
        payload: { type: 'view', viewId: db.view },
      });
    }

    // 2. Plot 476 · Norbury Hero Pin
    const hero = (plots || []).find((p) => p.id === 'V2-BARRATT-476');
    if (hero) {
      addLabel({
        id: 'hero-476',
        text: 'Plot 476 · Norbury',
        sub: '3D Interior ↗',
        x: hero.x,
        y: 16.5,
        z: hero.z,
        kind: 'hero',
        minDist: 0,
        maxDist: 1650,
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
      'Greenway View Avenue',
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
        maxDist: 560,
        payload: { type: 'street', name, x: cx, z: cz },
      });
    }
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
      it.el.style.display = '';
      it.el.style.transform = `translate3d(${px.toFixed(1)}px, ${py.toFixed(1)}px, 0) translate(-50%, -100%)`;
    }
  }

  return {
    populate,
    update,
    setVisible(v) {
      visible = Boolean(v);
      layer.style.display = visible ? '' : 'none';
    },
  };
}
