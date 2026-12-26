import * as THREE from 'three';
import { getPlotStyleForMode, DEVELOPER_STYLES } from '../data/filters.js';
import { LAYER_Y, RENDER_ORDER } from './layerStack.js';

function makeFootprintExtrusion(pts, height, yBase = 0) {
  const shape = new THREE.Shape();
  shape.moveTo(pts[0][0], -pts[0][1]);
  for (let i = 1; i < pts.length; i++) {
    shape.lineTo(pts[i][0], -pts[i][1]);
  }
  shape.closePath();
  const geo = new THREE.ExtrudeGeometry(shape, { depth: height, bevelEnabled: false, curveSegments: 1 });
  geo.rotateX(-Math.PI / 2);
  if (yBase) geo.translate(0, yBase, 0);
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

function makeFootprintRoof(rawPts, eaveY, capH = 1.95, { isGarage = false, gableEnds = false } = {}) {
  if (!isConvexRing(rawPts)) return null;
  const pts = normalizeCcwXZ(rawPts);
  const n = pts.length;
  let cx = 0;
  let cz = 0;
  for (const [x, z] of pts) {
    cx += x;
    cz += z;
  }
  cx /= n;
  cz /= n;

  // For 4-vertex rectangular footprints: build a true pitched gable or hipped-to-ridge roof
  // (sharp ridge line along the long axis instead of a flat 0.56x tabletop!)
  if (n === 4) {
    const e0 = Math.hypot(pts[1][0] - pts[0][0], pts[1][1] - pts[0][1]);
    const e1 = Math.hypot(pts[2][0] - pts[1][0], pts[2][1] - pts[1][1]);
    const e2 = Math.hypot(pts[3][0] - pts[2][0], pts[3][1] - pts[2][1]);
    const e3 = Math.hypot(pts[0][0] - pts[3][0], pts[0][1] - pts[3][1]);
    const lenA = (e0 + e2) * 0.5;
    const lenB = (e1 + e3) * 0.5;
    const oScale = isGarage ? 1.025 : 1.032;
    const eave = pts.map(([x, z]) => [cx + (x - cx) * oScale, cz + (z - cz) * oScale]);

    // Choose long axis pair: 0-1 & 2-3 if lenA >= lenB, else 1-2 & 3-0
    const along01 = lenA >= lenB;
    const a0 = along01 ? eave[0] : eave[1];
    const a1 = along01 ? eave[1] : eave[2];
    const b0 = along01 ? eave[2] : eave[3];
    const b1 = along01 ? eave[3] : eave[0];
    // End midpoints along the long axis
    const mStart = [(a0[0] + b1[0]) * 0.5, (a0[1] + b1[1]) * 0.5];
    const mEnd = [(a1[0] + b0[0]) * 0.5, (a1[1] + b0[1]) * 0.5];
    const ridgePull = (gableEnds || isGarage) ? 0.0 : Math.min(0.24, Math.max(0.10, (Math.min(lenA, lenB) * 0.42) / Math.max(1.0, Math.max(lenA, lenB))));
    const r0 = [mStart[0] + (mEnd[0] - mStart[0]) * ridgePull, mStart[1] + (mEnd[1] - mStart[1]) * ridgePull];
    const r1 = [mEnd[0] + (mStart[0] - mEnd[0]) * ridgePull, mEnd[1] + (mStart[1] - mEnd[1]) * ridgePull];
    const ry = eaveY + capH;

    const pos = [
      // Front slope (a0 -> a1 -> r1 -> r0)
      a0[0], eaveY, a0[1],  a1[0], eaveY, a1[1],  r1[0], ry, r1[1],
      a0[0], eaveY, a0[1],  r1[0], ry, r1[1],     r0[0], ry, r0[1],
      // Rear slope (b0 -> b1 -> r0 -> r1)
      b0[0], eaveY, b0[1],  b1[0], eaveY, b1[1],  r0[0], ry, r0[1],
      b0[0], eaveY, b0[1],  r0[0], ry, r0[1],     r1[0], ry, r1[1],
      // End hip / gable triangles
      b1[0], eaveY, b1[1],  a0[0], eaveY, a0[1],  r0[0], ry, r0[1],
      a1[0], eaveY, a1[1],  b0[0], eaveY, b0[1],  r1[0], ry, r1[1],
    ];
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
    geo.computeVertexNormals();
    return geo;
  }

  // Non-rectangular 3/5/6-vertex convex footprints: tighter pitched hipped cap
  const eave = pts.map(([x, z]) => [cx + (x - cx) * 1.028, cz + (z - cz) * 1.028]);
  const inset = pts.map(([x, z]) => [cx + (x - cx) * 0.25, cz + (z - cz) * 0.25]);
  const pos = [];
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
  return geo;
}

function makeApartmentParapet(rawPts, topY, parapetH = 0.42) {
  if (!rawPts || rawPts.length < 3) return null;
  const pts = normalizeCcwXZ(rawPts);
  const n = pts.length;
  let cx = 0;
  let cz = 0;
  for (const [x, z] of pts) {
    cx += x;
    cz += z;
  }
  cx /= n;
  cz /= n;
  const inner = pts.map(([x, z]) => [cx + (x - cx) * 0.90, cz + (z - cz) * 0.90]);
  const pos = [];
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const [x0, z0] = pts[i];
    const [x1, z1] = pts[j];
    const [ix0, iz0] = inner[i];
    const [ix1, iz1] = inner[j];
    const y0 = topY;
    const y1 = topY + parapetH;
    // Outer wall
    pos.push(x0, y0, z0, x1, y0, z1, x1, y1, z1, x0, y0, z0, x1, y1, z1, x0, y1, z0);
    // Top coping rim
    pos.push(x0, y1, z0, x1, y1, z1, ix1, y1, iz1, x0, y1, z0, ix1, y1, iz1, ix0, y1, iz0);
    // Inner wall
    pos.push(ix1, y0, iz1, ix0, y0, iz0, ix0, y1, iz0, ix1, y0, iz1, ix0, y1, iz0, ix1, y1, iz1);
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.computeVertexNormals();
  return geo;
}

function hashPlotId(id) {
  let h = 2166136261;
  const s = String(id || '');
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

const NATURAL_WALL_PALETTE = [0xe3d2b9, 0xcfa68f, 0xf0ebe1, 0xe6dac7, 0xd8c3a8];
const NATURAL_ROOF_PALETTE = [0x464d55, 0x555b62, 0x8c6252, 0x725b4e, 0x4e545b];

/**
 * Builds the bespoke, recognisable 3-storey Norbury exterior for Plot 476:
 * - Structural footprint 4.06 m × 9.00 m facing 107° ESE toward Alder Street
 * - Buff-brick walls, dark slate pitched roof, front dormer, front door & glazing
 * - Rear garden pad (WNW) + tandem parking driveway strip on South side
 */
function buildNorburyHero(plot, { hasTrueGarden = false } = {}) {
  const g = new THREE.Group();
  g.position.set(plot.x, 0, plot.z);
  const rad = ((plot.orientationDeg ?? 107) * Math.PI) / 180;
  g.rotation.y = Math.PI - rad;

  const neighbour = plot.id === 'V2-BARRATT-475';
  const W = 4.06;
  const D = 9.00;
  const eaveH = 6.55;
  const ridgeH = 2.85;

  const wallMat = new THREE.MeshStandardMaterial({ color: 0xdec28e, roughness: 0.84 });
  if (!neighbour) {
    // Two staggered courses. Scale each face in metres and mipmap for town view.
    const pixels = new Uint8Array(48 * 32 * 4);
    for (let y = 0; y < 32; y++) {
      for (let x = 0; x < 48; x++) {
        const joint = y % 16 < 2 || (x + (y < 16 ? 24 : 0)) % 48 < 2;
        pixels.set(joint ? [184, 188, 203, 255] : [255, 255, 255, 255], (y*48+x)*4);
      }
    }
    const map = new THREE.DataTexture(pixels, 48, 32);
    map.wrapS = map.wrapT = THREE.RepeatWrapping;
    map.generateMipmaps = true;
    map.minFilter = THREE.LinearMipmapLinearFilter;
    map.magFilter = THREE.LinearFilter;
    map.needsUpdate = true;
    wallMat.map = map;
  }
  const roofMat = new THREE.MeshStandardMaterial({ color: 0x3a3f46, roughness: 0.72 });
  const trimMat = new THREE.MeshStandardMaterial({ color: neighbour ? 0xf4f1ea : 0x90989d, roughness: 0.6 });
  const glassMat = new THREE.MeshStandardMaterial({ color: 0x628094, roughness: 0.2, metalness: 0.25 });
  const doorMat = new THREE.MeshStandardMaterial({ color: neighbour ? 0x23493f : 0xfaf9f5, roughness: 0.55 });

  const body = new THREE.Mesh(new THREE.BoxGeometry(W, eaveH, D), wallMat);
  const { uv, normal } = body.geometry.attributes;
  for (let i = 0; i < uv.count; i++) {
    const width = normal.getX(i) ? D : W;
    uv.setXY(i, uv.getX(i)*width/0.225, uv.getY(i)*eaveH/0.15);
  }
  body.position.y = eaveH * 0.5;
  body.castShadow = true;
  body.receiveShadow = true;
  g.add(body);

  const shape = new THREE.Shape();
  shape.moveTo(-D / 2 - 0.2, 0);
  shape.lineTo(0, ridgeH);
  shape.lineTo(D / 2 + 0.2, 0);
  shape.closePath();
  const roofGeo = new THREE.ExtrudeGeometry(shape, { depth: W + 0.16, bevelEnabled: false });
  roofGeo.rotateY(Math.PI / 2);
  roofGeo.translate(-(W + 0.16) / 2, eaveH - 0.05, 0);
  const roof = new THREE.Mesh(roofGeo, roofMat);
  roof.castShadow = true;
  roof.receiveShadow = true;
  g.add(roof);

  // Illustrative two-panel array on the rear pitch.
  const pv = new THREE.MeshStandardMaterial({color:0x203445, metalness:0.32, roughness:0.28});
  for (const x of neighbour ? [] : [-0.58, 0.58]) {
    const panel = new THREE.Mesh(new THREE.BoxGeometry(1.08, 0.065, 1.78), pv);
    panel.rotation.x = -Math.atan2(ridgeH, D/2+0.2);
    panel.position.set(x, eaveH+ridgeH*0.5+0.06, -(D/2+0.2)*0.5);
    panel.name = 'indicative-pv';
    panel.visible = false;
    g.add(panel);
  }
  const dormer = new THREE.Mesh(new THREE.BoxGeometry(1.35, 1.45, 1.6), neighbour ? wallMat : new THREE.MeshStandardMaterial({color: 0x474b4f}));
  dormer.position.set(-0.90, eaveH + 1.05, D * 0.22);
  dormer.castShadow = true;
  g.add(dormer);
  const dormerCap = new THREE.Mesh(new THREE.BoxGeometry(1.52, 0.2, 1.85), roofMat);
  dormerCap.position.set(-0.90, eaveH + 1.82, D * 0.22);
  g.add(dormerCap);

  const door = new THREE.Mesh(new THREE.BoxGeometry(0.95, 2.08, 0.14), doorMat);
  door.position.set(0.60, 1.04, D / 2 + 0.04);
  g.add(door);
  const canopy = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.16, 0.72), roofMat);
  canopy.position.set(0.60, 2.25, D / 2 + 0.34);
  g.add(canopy);

  const winPositions = [
    [0, 1.11, -D/2-0.075, 2.14, 2.05],
    [-0.92, 4.15, -D/2-0.075, 1.02, 1.25],
    [0.92, 4.15, -D/2-0.075, 1.02, 1.25],
    [-0.90, 1.35, D / 2 + 0.04, 1.35, 1.3],
    [-0.90, 4.15, D / 2 + 0.04, 1.05, 1.25],
    [0.85, 4.15, D / 2 + 0.04, 1.05, 1.25],
    [-0.90, eaveH + 1.05, D * 0.22 + 0.82, 0.9, 0.9],
  ];
  for (const [x, y, z, w, h] of winPositions) {
    const frame = new THREE.Mesh(new THREE.BoxGeometry(w + 0.14, h + 0.14, 0.1), trimMat);
    frame.position.set(x, y, z - Math.sign(z)*0.02);
    g.add(frame);
    const pane = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.12), glassMat);
    pane.position.set(x, y, z);
    g.add(pane);
  }

  // Compact rainwater goods, door glazing, doorstep and window bars.
  function trim(x,y,z,w,h,d,material) {
    const mesh = new THREE.Mesh(new THREE.BoxGeometry(w,h,d),material);
    mesh.position.set(x,y,z);
    g.add(mesh);
  }
  for (const [x,y,z,w,h] of winPositions) {
    trim(x,y,z+Math.sign(z)*0.075,0.05,h,0.04,trimMat);
    trim(x,y+h*0.21,z+Math.sign(z)*0.075,w,0.045,0.04,trimMat);
    trim(x,y-h/2-0.07,z+Math.sign(z)*0.06,w+0.22,0.09,0.19,trimMat);
  }
  trim(0.60,1.68,D/2+0.13,0.66,0.43,0.04,glassMat);
  trim(0.60,0.9,D/2+0.13,0.31,0.07,0.04,trimMat);
  trim(0.60,0.07,D/2+0.29,1.28,0.14,0.60,trimMat);
  trim(0,eaveH-0.10,D/2+0.15,W,0.14,0.16,roofMat);
  trim(-W/2+0.08,eaveH/2,D/2+0.10,0.09,eaveH,0.1,roofMat);
  // Facade submeshes must draw after the depth-disabled road surfaces.
  g.traverse(child => { if (child.isMesh) child.renderOrder = RENDER_ORDER.buildings; });
  const padMeshes = [];
  if (neighbour) {
    g.scale.x = -1;
    return { group:g, body, roof, baseWall:0xc49370, baseRoof:0x3a3f46, padMeshes };
  }
  if (!hasTrueGarden) {
    const gardenMat = new THREE.MeshStandardMaterial({ color: 0xa2c286, roughness: 0.96, depthTest: false, depthWrite: false });
    const garden = new THREE.Mesh(new THREE.PlaneGeometry(W + 3.2, 9.0), gardenMat);
    garden.rotation.x = -Math.PI / 2;
    garden.position.set(-0.35, 0.0, -D / 2 - 4.5);
    garden.renderOrder = RENDER_ORDER.heroPads;
    garden.receiveShadow = true;
    g.add(garden);
    padMeshes.push(garden);
  }

  const driveMat = new THREE.MeshStandardMaterial({ color: 0x999d9f, roughness: 0.94, depthTest: false, depthWrite: false });
  const drive = new THREE.Mesh(new THREE.PlaneGeometry(2.7, 11.0), driveMat);
  drive.rotation.x = -Math.PI / 2;
  drive.position.set(-(W / 2 + 1.45), 0.0, 0.8);
  drive.renderOrder = RENDER_ORDER.heroPads;
  drive.receiveShadow = true;
  g.add(drive);
  padMeshes.push(drive);

  const stripeMat = new THREE.MeshBasicMaterial({ color: 0xe4dccb, depthTest: false, depthWrite: false });
  for (const bz of [-4.4, 0.85, 6.1]) {
    const line = new THREE.Mesh(new THREE.PlaneGeometry(2.55, 0.08), stripeMat);
    line.rotation.x = -Math.PI / 2;
    line.position.set(-(W / 2 + 1.45), 0.0, bz);
    line.renderOrder = RENDER_ORDER.heroPads + 0.1;
    g.add(line);
    padMeshes.push(line);
  }

  const walkMat = new THREE.MeshStandardMaterial({ color: 0xd5cec0, roughness: 0.95, depthTest: false, depthWrite: false });
  const walk = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 3.8), walkMat);
  walk.rotation.x = -Math.PI / 2;
  walk.position.set(0.60, 0.0, D / 2 + 1.9);
  walk.renderOrder = RENDER_ORDER.heroPads;
  walk.receiveShadow = true;
  g.add(walk);
  padMeshes.push(walk);

  const beaconGeo = new THREE.RingGeometry(6.8, 7.6, 40);
  beaconGeo.rotateX(-Math.PI / 2);
  const beaconMat = new THREE.MeshBasicMaterial({
    color: 0x23493f,
    transparent: true,
    opacity: 0.80,
    depthWrite: false,
    side: THREE.DoubleSide,
  });
  const beacon = new THREE.Mesh(beaconGeo, beaconMat);
  beacon.position.y = LAYER_Y.rings;
  beacon.renderOrder = RENDER_ORDER.rings;
  beacon.name = "Plot476Beacon";
  g.add(beacon);

  return { group: g, body, roof, beacon, baseWall: 0xdec28e, baseRoof: 0x3a3f46, wallMat, roofMat, padMeshes };
}

/**
 * Renders all interactive Wixams plots across ALL developers (Barratt, David Wilson,
 * Tilia, Hopkins, Abbey, Taylor Wimpey, Vistry/Amplius, Bellway, Proposed Town Centre).
 * Uses shared pooled materials for crisp, fast rendering (~890+ plots) with clean
 * alabaster massing for planned/not-yet-built houses and zero messy ground pads.
 */
export function buildPlotLayer(allPlots = [], { siteDetails = null } = {}) {
  const group = new THREE.Group();
  group.name = 'WixamsPlotLayer';

  const plotsWithTrueGarden = new Set();
  for (const gd of siteDetails?.gardens || []) {
    if (gd.plotId) plotsWithTrueGarden.add(gd.plotId);
  }

  const entries = new Map();
  const pickables = [];
  const heroPads = [];
  let plotOrderIdx = 0;

  // Shared material pool keyed by (hex, roughness, transparent, opacity, emissive)
  const matPool = new Map();
  function getMat(hex, roughness = 0.82, opacity = 1.0, emissive = 0x000000, emIntensity = 0) {
    const key = `${hex}_${roughness}_${opacity}_${emissive}_${emIntensity}`;
    if (!matPool.has(key)) {
      matPool.set(key, new THREE.MeshStandardMaterial({
        color: hex,
        roughness,
        transparent: opacity < 1.0,
        opacity,
        emissive,
        emissiveIntensity: emIntensity,
      }));
    }
    return matPool.get(key);
  }

  const selRingGeo = new THREE.RingGeometry(6.0, 6.8, 36);
  selRingGeo.rotateX(-Math.PI / 2);
  const selRing = new THREE.Mesh(
    selRingGeo,
    new THREE.MeshBasicMaterial({ color: 0x1d6f56, transparent: true, opacity: 0.95, side: THREE.DoubleSide, depthWrite: false })
  );
  selRing.position.y = LAYER_Y.rings + 0.02;
  selRing.renderOrder = RENDER_ORDER.rings + 0.1;
  selRing.visible = false;
  group.add(selRing);

  const hoverRingGeo = new THREE.RingGeometry(5.5, 6.1, 36);
  hoverRingGeo.rotateX(-Math.PI / 2);
  const hoverRing = new THREE.Mesh(
    hoverRingGeo,
    new THREE.MeshBasicMaterial({ color: 0xd98a22, transparent: true, opacity: 0.88, side: THREE.DoubleSide, depthWrite: false })
  );
  hoverRing.position.y = LAYER_Y.rings;
  hoverRing.renderOrder = RENDER_ORDER.rings;
  hoverRing.visible = false;
  group.add(hoverRing);

  for (const plot of allPlots) {
    const isHero = Boolean(plot.isHero || plot.id === 'V2-BARRATT-476');
    const isOsm = plot.geometryAccuracy === 'osm_footprint_matched';
    const isProposed = Boolean(plot.isProposed);
    const isPlanned = plot.constructionStatus === 'planned' || isProposed;

    let bodyMesh;
    let roofMesh = null;
    let baseWall;
    let baseRoof;
    let baseOpacity = 1.0;

    if (isHero || plot.id === "V2-BARRATT-475") {
      const hero = buildNorburyHero(plot, { hasTrueGarden: plotsWithTrueGarden.has(plot.id) });
      group.add(hero.group);
      bodyMesh = hero.body;
      roofMesh = hero.roof;
      bodyMesh.renderOrder = RENDER_ORDER.buildings;
      roofMesh.renderOrder = RENDER_ORDER.buildings;
      baseWall = hero.baseWall;
      baseRoof = hero.baseRoof;
      heroPads.push(...hero.padMeshes);
      hero.body.userData = { plotId: plot.id, plot };
      hero.roof.userData = { plotId: plot.id, plot };
      pickables.push(hero.body, hero.roof);
    } else {
      const pts = plot.footprint;
      if (!pts || pts.length < 3) continue;
      const isApt = plot.propertyType === 'Apartments';
      const isGarage = plot.propertyType === 'Garage';
      const totalH = isGarage
        ? Math.min(3.4, plot.heightM || 3.2)
        : isApt
          ? Math.max(9.6, plot.heightM || 10.2)
          : (plot.heightM || 7.6);
      const roofCapH = isProposed ? 0 : isApt ? 0.42 : isGarage ? 0.92 : 2.15;
      const eaveH = isProposed ? totalH : isApt ? totalH - roofCapH : Math.max(isGarage ? 2.25 : 3.7, totalH - roofCapH);
      const hHash = hashPlotId(plot.houseType || plot.id);
      const useGable = isGarage || (hHash & 1) === 0;
      const roofGeo = plot.roadConflict || isProposed
        ? null
        : isApt
          ? makeApartmentParapet(pts, eaveH, roofCapH)
          : makeFootprintRoof(pts, eaveH, roofCapH, { isGarage, gableEnds: useGable });
      const wallH = roofGeo ? eaveH - 0.03 : totalH;
      const wallGeo = makeFootprintExtrusion(pts, plot.roadConflict ? 0.04 : wallH, plot.roadConflict ? 0.28 : 0);

      const pHash = hashPlotId(plot.id);
      if (isProposed) {
        baseWall = 0xf4e4cb;
        baseRoof = 0xd48224;
        baseOpacity = 0.88;
      } else if (plot.geometryConfidence === 'inferred_schematic') {
        baseWall = 0xdce1e4;
        baseRoof = 0x8a9196;
        baseOpacity = 1.0;
      } else if (isPlanned) {
        const devHex = DEVELOPER_STYLES[plot.developer]?.hex || 0x7892a8;
        baseWall = isApt ? 0xeef1f3 : isGarage ? 0xe2e3e1 : NATURAL_WALL_PALETTE[pHash % NATURAL_WALL_PALETTE.length];
        baseRoof = isApt ? 0x6f757c : new THREE.Color(NATURAL_ROOF_PALETTE[(pHash >>> 2) % NATURAL_ROOF_PALETTE.length]).lerp(new THREE.Color(devHex), 0.14).getHex();
        baseOpacity = 1.0;
      } else if (isOsm) {
        baseWall = NATURAL_WALL_PALETTE[pHash % NATURAL_WALL_PALETTE.length];
        baseRoof = isApt ? 0x697078 : NATURAL_ROOF_PALETTE[(pHash >>> 3) % NATURAL_ROOF_PALETTE.length];
      } else {
        baseWall = NATURAL_WALL_PALETTE[pHash % NATURAL_WALL_PALETTE.length];
        baseRoof = isApt ? 0x6d747b : NATURAL_ROOF_PALETTE[(pHash >>> 3) % NATURAL_ROOF_PALETTE.length];
      }

      bodyMesh = new THREE.Mesh(wallGeo, plot.roadConflict ? getMat(0xf59e0b, 0.9, 0.36) : getMat(baseWall, isPlanned ? 0.78 : 0.84, baseOpacity));
      bodyMesh.castShadow = !plot.roadConflict && !isProposed;
      bodyMesh.receiveShadow = true;
      bodyMesh.renderOrder = RENDER_ORDER.buildings;
      bodyMesh.userData = { plotId: plot.id, plot };
      group.add(bodyMesh);
      pickables.push(bodyMesh);

      if (roofGeo) {
        roofMesh = new THREE.Mesh(roofGeo, getMat(baseRoof, 0.78, baseOpacity));
        roofMesh.castShadow = true;
        roofMesh.receiveShadow = true;
        roofMesh.renderOrder = RENDER_ORDER.buildings;
        roofMesh.userData = { plotId: plot.id, plot };
        group.add(roofMesh);
        pickables.push(roofMesh);
      }
    }

    entries.set(plot.id, {
      plot,
      bodyMesh,
      roofMesh,
      baseWall,
      baseRoof,
      baseOpacity,
      isHero,
      isPlanned,
      isProposed,
      matched: true,
      orderIdx: plotOrderIdx++,
    });
  }

  let currentMode = 'developer';
  let selectedId = null;
  let hoveredId = null;
  let conceptualVisible = true;
  let buildingsFaded = false;

  function applyEntryAppearance(e) {
    const isSel = e.plot.id === selectedId;
    const isHov = e.plot.id === hoveredId;
    // Keep isPlanned strictly for styling; only hide isProposed conceptual massing when toggled off.
    // All approved planned buildings (e.g. DWH R6-R7 & R1a) stay visible in Future Build-out.
    const vis = isSel || !e.isProposed || conceptualVisible;
    e.bodyMesh.visible = vis;
    if (e.roofMesh) e.roofMesh.visible = vis;
    if (!vis) return;

    if (e.plot.roadConflict) {
      const opacity = isSel || isHov ? 0.65 : !e.matched || buildingsFaded ? 0.12 : 0.36;
      e.bodyMesh.material = getMat(0xf59e0b, 0.9, opacity);
      e.bodyMesh.renderOrder = RENDER_ORDER.fadedBuildingsBase + e.orderIdx;
      return;
    }

    if (!e.matched && !isSel) {
      const filteredOrder = RENDER_ORDER.fadedBuildingsBase + e.orderIdx;
      e.bodyMesh.renderOrder = filteredOrder;
      e.bodyMesh.material = getMat(0xcfd3d2, 0.88, 0.24);
      if (e.roofMesh) {
        e.roofMesh.renderOrder = filteredOrder;
        e.roofMesh.material = getMat(0xbac0bf, 0.88, 0.24);
      }
      return;
    }

    let wHex = e.baseWall;
    let rHex = e.baseRoof;
    let op = e.baseOpacity;

    if (currentMode !== 'natural' && !(currentMode === 'developer' && e.isHero)) {
      const style = getPlotStyleForMode(e.plot, currentMode);
      const col = new THREE.Color(style ? style.hex : 0x8d9196);
      wHex = col.clone().lerp(new THREE.Color(0xffffff), 0.14).getHex();
      rHex = col.clone().lerp(new THREE.Color(0x1f2422), 0.20).getHex();
      op = e.isProposed ? 0.88 : 1.0;
    }

    const isFadedNow = buildingsFaded && !isSel;
    if (isFadedNow) {
      op = Math.min(op, 0.32);
    }
    const meshOrder = isFadedNow ? RENDER_ORDER.fadedBuildingsBase + e.orderIdx : RENDER_ORDER.buildings;
    e.bodyMesh.renderOrder = meshOrder;
    if (e.roofMesh) e.roofMesh.renderOrder = meshOrder;

    const em = isSel ? 0x144734 : isHov ? 0x6b4510 : 0x000000;
    const emI = isSel ? 0.35 : isHov ? 0.28 : 0;

    if (e.isHero || e.plot.id === "V2-BARRATT-475") {
      e.bodyMesh.material.color.setHex(wHex);
      e.bodyMesh.material.transparent = op < 1.0;
      e.bodyMesh.material.opacity = op;
      e.bodyMesh.material.emissive.setHex(em);
      e.bodyMesh.material.emissiveIntensity = emI;
      e.bodyMesh.material.needsUpdate = true;
      if (e.roofMesh) {
        e.roofMesh.material.color.setHex(rHex);
        e.roofMesh.material.transparent = op < 1.0;
        e.roofMesh.material.opacity = op;
        e.roofMesh.material.emissive.setHex(em);
        e.roofMesh.material.emissiveIntensity = emI * 0.8;
        e.roofMesh.material.needsUpdate = true;
      }
      return;
    }

    e.bodyMesh.material = getMat(wHex, 0.82, op, em, emI);
    if (e.roofMesh) {
      e.roofMesh.material = getMat(rHex, 0.78, op, em, emI * 0.8);
    }
  }

  function refreshAll() {
    for (const e of entries.values()) applyEntryAppearance(e);
  }

  function updateRing(ring, id) {
    if (!id || !entries.has(id)) {
      ring.visible = false;
      return;
    }
    const e = entries.get(id);
    if (ring === selRing && e.isHero) {
      ring.visible = false;
      return;
    }
    const p = e.plot;
    ring.position.set(p.x, LAYER_Y.rings, p.z);
    const sc = Math.max(0.95, Math.min(2.6, Math.max(p.widthM || 6, p.depthM || 8) / 8.5));
    ring.scale.set(sc, sc, 1);
    ring.visible = true;
  }

  return {
    group,
    pickables,
    entries,
    setSolarPreview(visible) {
      entries.get('V2-BARRATT-476')?.bodyMesh.parent.children.forEach(mesh => {
        if (mesh.name === 'indicative-pv') mesh.visible = visible;
      });
    },
    setVisualMode(mode) {
      currentMode = mode;
      refreshAll();
    },
    setConceptualVisible(v) {
      conceptualVisible = Boolean(v);
      refreshAll();
    },
    setBuildingFade(faded) {
      buildingsFaded = Boolean(faded);
      refreshAll();
    },
    setMatchedIds(matchedSet) {
      for (const [id, e] of entries.entries()) {
        e.matched = matchedSet.has(id);
        applyEntryAppearance(e);
      }
    },
    setSelected(id) {
      const prev = selectedId;
      selectedId = id;
      if (prev && entries.has(prev)) applyEntryAppearance(entries.get(prev));
      if (id && entries.has(id)) applyEntryAppearance(entries.get(id));
      updateRing(selRing, id);
    },
    setHovered(id) {
      if (hoveredId === id) return;
      const prev = hoveredId;
      hoveredId = id;
      if (prev && entries.has(prev)) applyEntryAppearance(entries.get(prev));
      if (id && entries.has(id)) applyEntryAppearance(entries.get(id));
      updateRing(hoverRing, id);
    },
    updateLOD(cameraDist) {
      const showHeroPads = cameraDist < 420;
      for (const pad of heroPads) pad.visible = showHeroPads;
    },
  };
}
