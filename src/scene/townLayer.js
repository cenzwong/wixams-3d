import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RENDER_ORDER } from './layerStack.js';

/**
 * Normalizes a BufferGeometry so mergeGeometries never fails on mismatched attributes/indexing.
 */
function prepForMerge(geo) {
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  if (!g.attributes.normal) g.computeVertexNormals();
  // Strip uv / uv1 so all geometries share identical attribute keys
  for (const key of Object.keys(g.attributes)) {
    if (key !== 'position' && key !== 'normal') {
      g.deleteAttribute(key);
    }
  }
  return g;
}

/**
 * Builds a flat ground polygon lying in XZ plane from [[x, z], ...]
 * Maps scene (x, z) -> Shape (x, -z), then rotateX(-PI/2) -> world (x, y, z).
 */
function makeFlatPoly(pts, y = 0) {
  if (!pts || pts.length < 3) return null;
  const shape = new THREE.Shape();
  shape.moveTo(pts[0][0], -pts[0][1]);
  for (let i = 1; i < pts.length; i++) {
    shape.lineTo(pts[i][0], -pts[i][1]);
  }
  shape.closePath();
  const geo = new THREE.ShapeGeometry(shape);
  geo.rotateX(-Math.PI / 2);
  if (y) geo.translate(0, y, 0);
  return prepForMerge(geo);
}

/**
 * Extrudes a building footprint [[x, z], ...] cleanly upward from y=0 to height h.
 */
function makeExtrudedPoly(pts, h, yBase = 0) {
  if (!pts || pts.length < 3) return null;
  const shape = new THREE.Shape();
  shape.moveTo(pts[0][0], -pts[0][1]);
  for (let i = 1; i < pts.length; i++) {
    shape.lineTo(pts[i][0], -pts[i][1]);
  }
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, { depth: h, bevelEnabled: false, curveSegments: 1 });
  geo.rotateX(-Math.PI / 2);
  if (yBase) geo.translate(0, yBase, 0);
  return prepForMerge(geo);
}

/**
 * Appends a circular disc cap (n-segment fan facing +Y) at (cx, y, cz).
 */
function pushDiscCap(positions, normals, cx, cz, radius, y, segs = 6) {
  for (let i = 0; i < segs; i++) {
    const a0 = (i / segs) * Math.PI * 2;
    const a1 = ((i + 1) / segs) * Math.PI * 2;
    const x0 = cx + Math.cos(a0) * radius;
    const z0 = cz - Math.sin(a0) * radius;
    const x1 = cx + Math.cos(a1) * radius;
    const z1 = cz - Math.sin(a1) * radius;
    positions.push(cx, y, cz, x0, y, z0, x1, y, z1);
    normals.push(0, 1, 0, 0, 1, 0, 0, 1, 0);
  }
}

/**
 * Creates a thick ribbon strip on the ground following a polyline [[x, z], ...]
 * with rounded circular disc joins at every vertex so bends and junctions have
 * zero wedge cracks when zoomed in.
 */
function makeRibbon(pts, width, y = 0.08, addCaps = true) {
  if (!pts || pts.length < 2) return null;
  const hw = width * 0.5;
  const positions = [];
  const normals = [];
  const up = [0, 1, 0];

  for (let i = 0; i < pts.length - 1; i++) {
    const [x0, z0] = pts[i];
    const [x1, z1] = pts[i + 1];
    const dx = x1 - x0;
    const dz = z1 - z0;
    const len = Math.hypot(dx, dz);
    if (len < 0.05) continue;
    const nx = (-dz / len) * hw;
    const nz = (dx / len) * hw;

    // Quad as two CCW triangles facing +Y
    const ax = x0 + nx, az = z0 + nz;
    const bx = x0 - nx, bz = z0 - nz;
    const cx = x1 - nx, cz = z1 - nz;
    const ex = x1 + nx, ez = z1 + nz;

    positions.push(
      ax, y, az,  ex, y, ez,  bx, y, bz,
      bx, y, bz,  ex, y, ez,  cx, y, cz
    );
    for (let k = 0; k < 6; k++) normals.push(...up);
  }
  if (!positions.length) return null;
  if (addCaps) {
    const capSegs = hw >= 2.2 ? 8 : 6;
    for (let i = 0; i < pts.length; i++) {
      const [px, pz] = pts[i];
      pushDiscCap(positions, normals, px, pz, hw, y, capSegs);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  return geo;
}

/**
 * Creates a dashed centreline ribbon along a polyline [[x, z], ...].
 */
function makeDashedRibbon(pts, width, y, dashLen = 4.0, gapLen = 5.0) {
  if (!pts || pts.length < 2) return null;
  const hw = width * 0.5;
  const positions = [];
  const normals = [];
  const up = [0, 1, 0];
  const cycle = dashLen + gapLen;

  let accum = 0;
  for (let i = 0; i < pts.length - 1; i++) {
    const [x0, z0] = pts[i];
    const [x1, z1] = pts[i + 1];
    const dx = x1 - x0;
    const dz = z1 - z0;
    const segLen = Math.hypot(dx, dz);
    if (segLen < 0.2) continue;
    const ux = dx / segLen;
    const uz = dz / segLen;
    const nx = -uz * hw;
    const nz = ux * hw;

    let s = 0;
    while (s < segLen) {
      const phase = (accum + s) % cycle;
      const inDash = phase < dashLen;
      const step = Math.min(segLen - s, inDash ? dashLen - phase : cycle - phase);
      if (inDash && step > 0.35) {
        const ax = x0 + ux * s, az = z0 + uz * s;
        const bx = x0 + ux * (s + step), bz = z0 + uz * (s + step);
        positions.push(
          ax + nx, y, az + nz,  bx + nx, y, bz + nz,  ax - nx, y, az - nz,
          ax - nx, y, az - nz,  bx + nx, y, bz + nz,  bx - nx, y, bz - nz
        );
        for (let k = 0; k < 6; k++) normals.push(...up);
      }
      s += step;
    }
    accum += segLen;
  }
  if (!positions.length) return null;
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  return geo;
}

function isConvexRing(pts) {
  if (!pts || pts.length < 3 || pts.length > 6) return false;
  let sign = 0;
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    const a = pts[i];
    const b = pts[(i + 1) % n];
    const c = pts[(i + 2) % n];
    const cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]);
    if (Math.abs(cross) < 1e-4) continue;
    const s = cross > 0 ? 1 : -1;
    if (sign === 0) sign = s;
    else if (sign !== s) return false;
  }
  return sign !== 0;
}

function ringArea(pts) {
  if (!pts || pts.length < 3) return 0;
  let sum = 0;
  for (let i = 0; i < pts.length; i++) {
    const [x0, z0] = pts[i];
    const [x1, z1] = pts[(i + 1) % pts.length];
    sum += x0 * z1 - x1 * z0;
  }
  return Math.abs(sum) * 0.5;
}

/**
 * Builds the pitched hip/gable cap on simple convex residential footprints.
 * Slightly overhangs the wall top (1.015x) so roof skirts never share a
 * coplanar face with wall top caps.
 */
function normalizeCcwXZ(pts) {
  let area2 = 0;
  const n = pts.length;
  for (let i = 0; i < n; i++) {
    const [x0, z0] = pts[i];
    const [x1, z1] = pts[(i + 1) % n];
    area2 += x0 * z1 - x1 * z0;
  }
  return area2 > 0 ? [...pts].reverse() : pts;
}

function makeRoofCap(rawPts, eaveY, capH = 1.45) {
  if (!isConvexRing(rawPts)) return null;
  const pts = normalizeCcwXZ(rawPts);
  let cx = 0;
  let cz = 0;
  for (const [x, z] of pts) {
    cx += x;
    cz += z;
  }
  cx /= pts.length;
  cz /= pts.length;

  const n = pts.length;
  const pos = [];
  const eave = pts.map(([x, z]) => [cx + (x - cx) * 1.015, cz + (z - cz) * 1.015]);
  const shrink = 0.56;
  const inset = pts.map(([x, z]) => [cx + (x - cx) * shrink, cz + (z - cz) * shrink]);

  // Sloped roof skirt quads
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const [x0, z0] = eave[i];
    const [x1, z1] = eave[j];
    const [ix0, iz0] = inset[i];
    const [ix1, iz1] = inset[j];
    pos.push(
      x0, eaveY, z0,  x1, eaveY, z1,  ix1, eaveY + capH, iz1,
      x0, eaveY, z0,  ix1, eaveY + capH, iz1,  ix0, eaveY + capH, iz0
    );
  }
  // Flat ridge cap fan
  for (let i = 1; i < n - 1; i++) {
    pos.push(
      inset[0][0], eaveY + capH, inset[0][1],
      inset[i][0], eaveY + capH, inset[i][1],
      inset[i + 1][0], eaveY + capH, inset[i + 1][1]
    );
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.computeVertexNormals();
  return prepForMerge(geo);
}

function pointInPoly(px, pz, pts) {
  let inside = false;
  for (let i = 0, j = pts.length - 1; i < pts.length; j = i++) {
    const [xi, zi] = pts[i];
    const [xj, zj] = pts[j];
    if ((zi > pz) !== (zj > pz) && px < ((xj - xi) * (pz - zi)) / ((zj - zi) || 1e-12) + xi) {
      inside = !inside;
    }
  }
  return inside;
}

// Deterministic PRNG for reproducible tree placement
function mulberry32(seed) {
  let a = seed >>> 0;
  return () => {
    a |= 0;
    a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

function hashId(id) {
  let h = 2166136261;
  const s = String(id);
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

/**
 * Constructs the entire Wixams town context layer:
 * - Architectural ground plinth & countryside
 * - Greenways, parks, woodland, sports pitches
 * - Lakes & Elstow Brook
 * - Hierarchical road network & Midland Main Line railway
 * - 4,200+ real OSM buildings merged into < 10 draw calls
 * - Instanced low-poly trees inside real woodland / park polygons
 */
export function buildTownLayer(context, { siteDetails = null } = {}) {
  const group = new THREE.Group();
  group.name = 'TownContextLayer';

  // 1) Base countryside terrain (writes depth cleanly at y = 0.0)
  const groundGeo = new THREE.PlaneGeometry(7600, 7600);
  groundGeo.rotateX(-Math.PI / 2);
  const groundMat = new THREE.MeshStandardMaterial({
    color: 0xe3e8dc,
    roughness: 0.96,
    metalness: 0.0,
  });
  const ground = new THREE.Mesh(groundGeo, groundMat);
  ground.position.y = 0.0;
  ground.renderOrder = RENDER_ORDER.ground;
  ground.receiveShadow = true;
  group.add(ground);

  // 2) Green spaces (grass, park, pitch, wood) — strict painter's order at y = 0.0
  //    with depthTest: false, depthWrite: false so overlapping greens NEVER Z-fight.
  const greenOrder = {
    grass: RENDER_ORDER.greenGrass,
    park: RENDER_ORDER.greenPark,
    wood: RENDER_ORDER.greenWood,
    pitch: RENDER_ORDER.greenPitch,
  };
  const greenColors = {
    grass: 0xccdab8,
    park: 0xbad0a4,
    pitch: 0xa4c48c,
    wood: 0x9cb48a,
  };
  const greenBuckets = { grass: [], park: [], pitch: [], wood: [] };
  for (const g of context.greens || []) {
    const geo = makeFlatPoly(g.pts, 0.0);
    if (geo && greenBuckets[g.kind]) greenBuckets[g.kind].push(geo);
  }
  for (const [kind, list] of Object.entries(greenBuckets)) {
    if (!list.length) continue;
    const merged = mergeGeometries(list, false);
    const mat = new THREE.MeshStandardMaterial({
      color: greenColors[kind],
      roughness: 0.95,
      depthTest: false,
      depthWrite: false,
    });
    const mesh = new THREE.Mesh(merged, mat);
    mesh.renderOrder = greenOrder[kind];
    mesh.receiveShadow = true;
    group.add(mesh);
  }

  // 3) Water bodies & streams — strict painter's order at y = 0.0
  const waterLineGeos = [];
  const waterPolyGeos = [];
  for (const wl of context.waterLines || []) {
    const geo = makeRibbon(wl.pts, wl.cls === 'river' ? 6.0 : 2.6, 0.0);
    if (geo) waterLineGeos.push(geo);
  }
  for (const wp of context.waterPolys || []) {
    const geo = makeFlatPoly(wp.pts, 0.0);
    if (geo) waterPolyGeos.push(geo);
  }
  if (waterLineGeos.length) {
    const m = new THREE.Mesh(
      mergeGeometries(waterLineGeos, false),
      new THREE.MeshStandardMaterial({
        color: 0x86b4c4,
        roughness: 0.28,
        metalness: 0.08,
        depthTest: false,
        depthWrite: false,
      })
    );
    m.renderOrder = RENDER_ORDER.waterLine;
    m.receiveShadow = true;
    group.add(m);
  }
  if (waterPolyGeos.length) {
    const m = new THREE.Mesh(
      mergeGeometries(waterPolyGeos, false),
      new THREE.MeshStandardMaterial({
        color: 0x86b4c4,
        roughness: 0.28,
        metalness: 0.08,
        depthTest: false,
        depthWrite: false,
      })
    );
    m.renderOrder = RENDER_ORDER.waterPoly;
    m.receiveShadow = true;
    group.add(m);
  }

  // 4) Road hierarchy — strict painter's-order stack at y = 0.0 (depthTest: false,
  //    depthWrite: false). ALL kerbs draw at RENDER_ORDER.roadKerbs BEFORE ALL
  //    asphalt (13..23), so kerbs never slice across junctions and disc caps never
  //    Z-fight adjacent quads!
  const osmRoadsGroup = new THREE.Group();
  osmRoadsGroup.name = 'OsmRoads';
  const masterplanRoadsGroup = new THREE.Group();
  masterplanRoadsGroup.name = 'MasterplanAndDeveloperRoads';
  group.add(osmRoadsGroup, masterplanRoadsGroup);

  const MINOR_SERVICE_TYPES = new Set(['driveway', 'parking_aisle', 'drive-through']);
  const roadStyles = {
    trunk: { width: 11.5, color: 0x565e66, kerb: 2.2, kerbColor: 0xd8d6cf, dash: [4.0, 5.0, 0.25, 0xe4e6e3] },
    primary: { width: 9.2, color: 0x626a72, kerb: 2.2, kerbColor: 0xd8d6cf, dash: [4.0, 5.0, 0.25, 0xe4e6e3] },
    secondary: { width: 8.0, color: 0x737b83, kerb: 2.0, kerbColor: 0xdad8d0, dash: [4.0, 5.0, 0.22, 0xe4e6e3] },
    tertiary: { width: 6.8, color: 0x828a92, kerb: 1.8, kerbColor: 0xdcdad2 },
    residential: { width: 5.5, color: 0x8e959c, devColor: 0x7d868e, kerb: 1.8, kerbColor: 0xe0ded7 },
    service: { width: 3.5, color: 0xa4a9ad },
    service_minor: { width: 2.6, color: 0xb7bcbe },
    construction: { width: 5.0, color: 0xc2a378 },
    planned_primary: { width: 7.4, color: 0xa4947c, kerb: 2.0, kerbColor: 0xe4dccb, dash: [3.5, 4.5, 0.30, 0xf2eadc] },
    planned_residential: { width: 5.2, color: 0xb0a38e, kerb: 1.8, kerbColor: 0xe4dccb, dash: [3.5, 4.5, 0.30, 0xf2eadc] },
    path: { width: 2.0, color: 0xcfc7b5 },
  };

  function makeRoadBuckets() {
    return Object.fromEntries(
      Object.keys(roadStyles).map((k) => [k, { kerb: [], asphalt: [], dash: [] }])
    );
  }
  const osmBuckets = makeRoadBuckets();
  const planBuckets = makeRoadBuckets();

  for (const rd of context.roads || []) {
    const styleKey = (rd.cls === 'service' && MINOR_SERVICE_TYPES.has(rd.svc)) ? 'service_minor' : rd.cls;
    const st = roadStyles[styleKey];
    if (!st) continue;
    const isPlan = rd.source === 'developer_site_plan' || rd.source === 'masterplan_2025';
    const b = (isPlan ? planBuckets : osmBuckets)[styleKey];
    if (st.kerb) {
      const kg = makeRibbon(rd.pts, st.width + st.kerb, 0.0, true);
      if (kg) b.kerb.push(kg);
    }
    const ag = makeRibbon(rd.pts, st.width, 0.0, true);
    if (ag) b.asphalt.push(ag);
    if (st.dash) {
      const [dl, gl, dw] = st.dash;
      const dg = makeDashedRibbon(rd.pts, dw, 0.0, dl, gl);
      if (dg) b.dash.push(dg);
    }
  }

  const roadMeshes = [];
  const allRoadMeshes = [];
  function flushRoadBuckets(buckets, targetGroup, isPlanGroup) {
    for (const [cls, lists] of Object.entries(buckets)) {
      const st = roadStyles[cls];
      const clsOrder = RENDER_ORDER.roadClass[cls] ?? RENDER_ORDER.roadAsphaltBase;
      if (lists.kerb.length) {
        const km = new THREE.Mesh(
          mergeGeometries(lists.kerb, false),
          new THREE.MeshStandardMaterial({
            color: st.kerbColor,
            roughness: 0.94,
            depthTest: false,
            depthWrite: false,
          })
        );
        km.renderOrder = RENDER_ORDER.roadKerbs;
        km.receiveShadow = true;
        targetGroup.add(km);
        allRoadMeshes.push({ mesh: km, baseOrder: RENDER_ORDER.roadKerbs, onTopOffset: 0 });
      }
      if (lists.asphalt.length) {
        const col = isPlanGroup && st.devColor ? st.devColor : st.color;
        const am = new THREE.Mesh(
          mergeGeometries(lists.asphalt, false),
          new THREE.MeshStandardMaterial({
            color: col,
            roughness: 0.90,
            depthTest: false,
            depthWrite: false,
          })
        );
        am.renderOrder = clsOrder;
        am.receiveShadow = true;
        targetGroup.add(am);
        roadMeshes.push({ mesh: am, cls, baseColor: col });
        allRoadMeshes.push({ mesh: am, baseOrder: clsOrder, onTopOffset: 1 + (clsOrder - RENDER_ORDER.roadAsphaltBase) * 0.05 });
      }
      if (lists.dash.length) {
        const dm = new THREE.Mesh(
          mergeGeometries(lists.dash, false),
          new THREE.MeshStandardMaterial({
            color: st.dash[3],
            roughness: 0.85,
            depthTest: false,
            depthWrite: false,
          })
        );
        dm.renderOrder = RENDER_ORDER.roadDash;
        dm.receiveShadow = true;
        targetGroup.add(dm);
        allRoadMeshes.push({ mesh: dm, baseOrder: RENDER_ORDER.roadDash, onTopOffset: 3 });
      }
    }
  }
  flushRoadBuckets(osmBuckets, osmRoadsGroup, false);
  flushRoadBuckets(planBuckets, masterplanRoadsGroup, true);

  // 5) Midland Main Line railway corridor (strict painter's order at y = 0.0)
  const railBallast = [];
  const railTrack = [];
  for (const rw of context.railways || []) {
    const b = makeRibbon(rw.pts, 8.8, 0.0, true);
    if (b) railBallast.push(b);
    const t = makeRibbon(rw.pts, 1.8, 0.0, true);
    if (t) railTrack.push(t);
  }
  if (railBallast.length) {
    const bm = new THREE.Mesh(
      mergeGeometries(railBallast, false),
      new THREE.MeshStandardMaterial({ color: 0x9b948b, roughness: 0.96, depthTest: false, depthWrite: false })
    );
    bm.renderOrder = RENDER_ORDER.railBallast;
    bm.receiveShadow = true;
    group.add(bm);
  }
  if (railTrack.length) {
    const tm = new THREE.Mesh(
      mergeGeometries(railTrack, false),
      new THREE.MeshStandardMaterial({ color: 0x4b5156, roughness: 0.65, metalness: 0.45, depthTest: false, depthWrite: false })
    );
    tm.renderOrder = RENDER_ORDER.railTrack;
    group.add(tm);
  }

  // 6) Merged OSM Buildings (Future Build-out only — superseded footprints already dropped in pipeline)
  const osmBaseGroup = new THREE.Group();
  osmBaseGroup.name = 'OsmBuildingsBase';
  group.add(osmBaseGroup);

  function makeBuildingBuckets() {
    return {
      resWarm: [],
      resLight: [],
      resBrick: [],
      roofSlate: [],
      roofClay: [],
      school: [],
      industrial: [],
      commercial: [],
      garage: [],
      construction: [],
    };
  }
  const baseBuckets = makeBuildingBuckets();

  for (const b of context.buildings || []) {
    const buckets = baseBuckets;
    if (b.k === 'construction') {
      const geo = makeExtrudedPoly(b.pts, Math.max(3.6, b.h));
      if (geo) buckets.construction.push(geo);
      continue;
    }
    if (b.k === 'garage') {
      if (ringArea(b.pts) < 18.0) continue;
      const geo = makeExtrudedPoly(b.pts, Math.min(3.1, b.h));
      if (geo) buckets.garage.push(geo);
      continue;
    }
    if (b.k === 'industrial') {
      const geo = makeExtrudedPoly(b.pts, b.h);
      if (geo) buckets.industrial.push(geo);
      continue;
    }
    if (b.k === 'school') {
      const geo = makeExtrudedPoly(b.pts, b.h);
      if (geo) buckets.school.push(geo);
      continue;
    }
    if (b.k === 'commercial' || b.k === 'retail') {
      const geo = makeExtrudedPoly(b.pts, b.h);
      if (geo) buckets.commercial.push(geo);
      continue;
    }

    const eaveY = Math.max(3.2, b.h - 1.55);
    const rCap = makeRoofCap(b.pts, eaveY, Math.min(2.0, 1.35 + (hashId(b.id) % 5) * 0.12));
    const wallH = rCap ? eaveY - 0.04 : b.h;
    const wallGeo = makeExtrudedPoly(b.pts, wallH);
    const hVal = hashId(b.id) % 3;
    if (wallGeo) {
      if (hVal === 0) buckets.resWarm.push(wallGeo);
      else if (hVal === 1) buckets.resLight.push(wallGeo);
      else buckets.resBrick.push(wallGeo);
    }
    if (rCap) {
      if ((hashId(b.id) & 1) === 0) buckets.roofSlate.push(rCap);
      else buckets.roofClay.push(rCap);
    }
  }

  const matDefs = {
    resWarm: { color: 0xede6d9, roughness: 0.86 },
    resLight: { color: 0xf4f0e8, roughness: 0.84 },
    resBrick: { color: 0xe0cbb8, roughness: 0.88 },
    roofSlate: { color: 0x5d646c, roughness: 0.78 },
    roofClay: { color: 0x8f6f5e, roughness: 0.82 },
    school: { color: 0xdfd7c6, roughness: 0.80 },
    industrial: { color: 0xd9dfe4, roughness: 0.72 },
    commercial: { color: 0xd2d6d8, roughness: 0.76 },
    garage: { color: 0xe5e1d9, roughness: 0.92 },
    construction: { color: 0xd99a4e, roughness: 0.75, transparent: true, opacity: 0.72 },
  };

  const naturalColors = {};
  const allBuildingEntries = [];

  function flushBuildingBuckets(buckets, targetGroup, suffix) {
    for (const [key, list] of Object.entries(buckets)) {
      if (!list.length) continue;
      const def = matDefs[key];
      const mat = new THREE.MeshStandardMaterial({
        color: def.color,
        roughness: def.roughness,
        transparent: Boolean(def.transparent),
        opacity: def.opacity ?? 1.0,
      });
      const mesh = new THREE.Mesh(mergeGeometries(list, false), mat);
      mesh.castShadow = key !== 'garage';
      mesh.receiveShadow = true;
      mesh.renderOrder = RENDER_ORDER.buildings;
      mesh.name = `TownBuildings_${key}${suffix}`;
      targetGroup.add(mesh);
      allBuildingEntries.push({ key, mesh });
      naturalColors[key] = def.color;
    }
  }
  flushBuildingBuckets(baseBuckets, osmBaseGroup, '');

  // 7) Instanced architectural trees placed strictly inside OSM wood/park polygons,
  //    skipping any spot within 18 m of a true site-plan tree or private garden
  const siteTreeAnchors = [];
  if (siteDetails) {
    for (const tr of siteDetails.trees || []) {
      siteTreeAnchors.push([tr.x, tr.z]);
    }
    for (const gd of siteDetails.gardens || []) {
      if (gd.pts?.length) {
        const cx = gd.pts.reduce((s, p) => s + p[0], 0) / gd.pts.length;
        const cz = gd.pts.reduce((s, p) => s + p[1], 0) / gd.pts.length;
        siteTreeAnchors.push([cx, cz]);
      }
    }
  }
  const nearSitePlanDetail = (px, pz) => {
    for (let i = 0; i < siteTreeAnchors.length; i++) {
      const a = siteTreeAnchors[i];
      const dx = px - a[0];
      const dz = pz - a[1];
      if (dx * dx + dz * dz < 324) return true; // 18 m radius
    }
    return false;
  };

  const rng = mulberry32(20261222);
  const treeMatrices = [];
  const trunkMatrices = [];
  const dummy = new THREE.Object3D();

  const treeZones = (context.greens || []).filter((g) => g.kind === 'wood' || g.kind === 'park');
  const MAX_TREES = 680;
  for (const z of treeZones) {
    if (treeMatrices.length >= MAX_TREES) break;
    let minX = Infinity, maxX = -Infinity, minZ = Infinity, maxZ = -Infinity;
    for (const [x, zp] of z.pts) {
      if (x < minX) minX = x;
      if (x > maxX) maxX = x;
      if (zp < minZ) minZ = zp;
      if (zp > maxZ) maxZ = zp;
    }
    const approxArea = (maxX - minX) * (maxZ - minZ);
    const density = z.kind === 'wood' ? 0.0018 : 0.00045;
    const target = Math.min(z.kind === 'wood' ? 55 : 22, Math.max(2, Math.round(approxArea * density)));
    let placed = 0;
    let tries = 0;
    while (placed < target && tries < target * 6 && treeMatrices.length < MAX_TREES) {
      tries += 1;
      const x = minX + rng() * (maxX - minX);
      const zp = minZ + rng() * (maxZ - minZ);
      if (!pointInPoly(x, zp, z.pts)) continue;
      if (siteTreeAnchors.length && nearSitePlanDetail(x, zp)) continue;
      const scale = 0.72 + rng() * 0.75;
      const rot = rng() * Math.PI * 2;
      dummy.position.set(x, 3.6 * scale, zp);
      dummy.rotation.set(0, rot, 0);
      dummy.scale.set(scale * 2.5, scale * 3.1, scale * 2.5);
      dummy.updateMatrix();
      treeMatrices.push(dummy.matrix.clone());

      dummy.position.set(x, 1.3 * scale, zp);
      dummy.scale.set(scale * 0.36, scale * 2.6, scale * 0.36);
      dummy.updateMatrix();
      trunkMatrices.push(dummy.matrix.clone());
      placed += 1;
    }
  }

  if (treeMatrices.length) {
    const canopyGeo = new THREE.IcosahedronGeometry(1, 1);
    const canopyMat = new THREE.MeshStandardMaterial({ color: 0x6f8f66, roughness: 0.92 });
    const canopies = new THREE.InstancedMesh(canopyGeo, canopyMat, treeMatrices.length);
    canopies.castShadow = true;
    canopies.receiveShadow = true;
    canopies.renderOrder = RENDER_ORDER.buildings;
    const palette = [0x6d8e63, 0x7b9a6d, 0x5f7f58, 0x869e6d];
    const tmpCol = new THREE.Color();
    treeMatrices.forEach((m, i) => {
      canopies.setMatrixAt(i, m);
      tmpCol.setHex(palette[i % palette.length]);
      canopies.setColorAt(i, tmpCol);
    });
    canopies.instanceMatrix.needsUpdate = true;
    if (canopies.instanceColor) canopies.instanceColor.needsUpdate = true;
    group.add(canopies);

    const trunkGeo = new THREE.CylinderGeometry(0.65, 1, 1, 6);
    const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6d5846, roughness: 0.95 });
    const trunks = new THREE.InstancedMesh(trunkGeo, trunkMat, trunkMatrices.length);
    trunks.renderOrder = RENDER_ORDER.buildings;
    trunkMatrices.forEach((m, i) => trunks.setMatrixAt(i, m));
    trunks.instanceMatrix.needsUpdate = true;
    group.add(trunks);
  }

  /**
   * Subtle contextual dimming in analytical overlay modes so interactive
   * Willow Grove plots pop crisply against town massing.
   */
  function setVisualMode(mode) {
    const muted = mode !== 'natural' && mode !== 'developer' && mode !== 'price';
    for (const { key, mesh } of allBuildingEntries) {
      if (key === 'construction') {
        mesh.material.color.setHex(mode === 'construction' ? 0xd97724 : mode === 'planning' ? 0x7d868c : naturalColors[key]);
        continue;
      }
      if (!muted) {
        mesh.material.color.setHex(naturalColors[key]);
        mesh.material.opacity = buildingsFaded ? Math.min(matDefs[key].opacity ?? 1.0, 0.28) : (matDefs[key].opacity ?? 1.0);
      } else {
        const tint = key.startsWith('roof') ? 0xbcc1bf : 0xe8eae6;
        mesh.material.color.setHex(tint);
      }
    }
    // Keep roads crisp and legible across analytical overlay modes
    for (const rm of roadMeshes) {
      if (!muted) {
        rm.mesh.material.color.setHex(rm.baseColor);
      } else if (rm.cls === 'planned_primary' || rm.cls === 'planned_residential') {
        rm.mesh.material.color.setHex(0x8d8272);
      } else if (rm.cls === 'path') {
        rm.mesh.material.color.setHex(0xb8b3a6);
      } else {
        rm.mesh.material.color.copy(new THREE.Color(rm.baseColor)).lerp(new THREE.Color(0x464d52), 0.15);
      }
    }
  }

  let buildingsFaded = false;
  let masterplanToggle = true;

  function setMasterplanRoadsVisible(visible) {
    masterplanToggle = Boolean(visible);
    masterplanRoadsGroup.visible = masterplanToggle;
  }

  function setRoadsOnTop(on) {
    const enabled = Boolean(on);
    for (const { mesh, baseOrder, onTopOffset } of allRoadMeshes) {
      mesh.material.transparent = enabled;
      mesh.material.opacity = enabled ? 0.99 : 1.0;
      mesh.material.depthTest = false;
      mesh.material.depthWrite = false;
      mesh.renderOrder = enabled ? RENDER_ORDER.roadsOnTop + onTopOffset : baseOrder;
      mesh.material.needsUpdate = true;
    }
  }

  function setBuildingFade(faded) {
    buildingsFaded = Boolean(faded);
    allBuildingEntries.forEach(({ key, mesh }, i) => {
      const baseOp = matDefs[key].opacity ?? 1.0;
      const targetOp = buildingsFaded ? Math.min(baseOp, 0.28) : baseOp;
      mesh.material.transparent = targetOp < 1.0;
      mesh.material.opacity = targetOp;
      mesh.material.depthWrite = !buildingsFaded;
      mesh.renderOrder = buildingsFaded ? RENDER_ORDER.fadedBuildingsBase + i : RENDER_ORDER.buildings;
      mesh.material.needsUpdate = true;
    });
  }

  return { group, setVisualMode, setMasterplanRoadsVisible, setBuildingFade, setRoadsOnTop };
}
