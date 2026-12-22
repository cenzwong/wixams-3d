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

    // 1. Key village / infrastructure / proposed labels
    const zoneLabels = new Map([
      ['v1-lakeview', { text: 'Lakeview', sub: 'Village 1', maxDist: 3200 }],
      ['v2-willow-grove', { text: 'Willow Grove', sub: 'Village 2 · Plots', maxDist: 3200 }],
      ['v3-cromwell-place', { text: 'Cromwell Place', sub: 'Village 3', maxDist: 3200 }],
      ['v4-harrowden-green', { text: 'Harrowden Green', sub: 'Village 4', maxDist: 3200 }],
      ['town-centre', { text: 'Town Centre', sub: 'Proposed · Not built', kind: 'proposed', maxDist: 2800 }],
      ['station-quarter', { text: 'Wixams Station', sub: 'Planned 2030', kind: 'proposed', maxDist: 3000 }],
      ['wixams-town-park', { text: 'Town Park', kind: 'park', maxDist: 1800 }],
      ['land-south-of-wixams', { text: 'Land South of Wixams', sub: 'Appeal · Proposed', kind: 'proposed', maxDist: 2800 }],
      ['wixam-park', { text: 'Wixam Park', sub: 'Proposed', kind: 'proposed', maxDist: 2800 }],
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
        y: cfg.kind === 'park' ? 10 : 22,
        z,
        kind: cfg.kind || 'village',
        minDist: cfg.kind === 'park' ? 0 : 280,
        maxDist: cfg.maxDist,
        payload: { type: 'zone', feature: f },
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
        maxDist: 1950,
        payload: { type: 'plot', plot: hero },
      });
    }

    // 3. Key town & Willow Grove street labels (shown when zoomed in)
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

  function update(camera, controls) {
    if (!visible) {
      layer.style.display = 'none';
      return;
    }
    layer.style.display = '';
    const w = container.clientWidth || window.innerWidth;
    const h = container.clientHeight || window.innerHeight;
    const camDist = camera.position.distanceTo(controls.target);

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
