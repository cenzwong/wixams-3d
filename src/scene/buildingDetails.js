import { isReviewedGarden } from '../data/reviewedLandscape.js';
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
import { RENDER_ORDER } from './layerStack.js';

function prepForMerge(geo) {
  const g = geo.index ? geo.toNonIndexed() : geo.clone();
  if (!g.attributes.normal) g.computeVertexNormals();
  for (const key of Object.keys(g.attributes)) {
    if (key !== 'position' && key !== 'normal') {
      g.deleteAttribute(key);
    }
  }
  return g;
}

function hashId(id) {
  let h = 2166136261;
  const s = String(id || '');
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}

function polyCentroid(pts) {
  let cx = 0;
  let cz = 0;
  for (const [x, z] of pts) {
    cx += x;
    cz += z;
  }
  return [cx / pts.length, cz / pts.length];
}

function distPtSeg(px, pz, ax, az, bx, bz) {
  const dx = bx - ax;
  const dz = bz - az;
  const l2 = dx * dx + dz * dz;
  if (l2 < 1e-8) return Math.hypot(px - ax, pz - az);
  const t = Math.max(0, Math.min(1, ((px - ax) * dx + (pz - az) * dz) / l2));
  return Math.hypot(px - (ax + t * dx), pz - (az + t * dz));
}

function addWallQuad(list, cx, cy, cz, w, h, nx, nz) {
  const g = new THREE.PlaneGeometry(w, h);
  const angleY = Math.atan2(nx, nz);
  g.rotateY(angleY);
  g.translate(cx, cy, cz);
  list.push(prepForMerge(g));
}

function addWallBox(list, cx, cy, cz, w, h, d, angleY) {
  const g = new THREE.BoxGeometry(w, h, d);
  if (angleY) g.rotateY(angleY);
  g.translate(cx, cy, cz);
  list.push(prepForMerge(g));
}

/**
 * Generates batched architectural facade details across all non-hero, non-proposed
 * Wixams developer plots (~6 merged draw calls total):
 *   - Window frames & reflective glass panes (multi-storey spaced, never on party walls)
 *   - Heritage front doors & projecting porch canopies on front (road-facing) wall
 *   - Wide garage doors on Garage footprints
 *   - Brick chimney stacks with terracotta pots on ~35% of houses
 *   - Roof dormers on 2.5- and 3-storey houses
 *
 * Automatically hides when cameraDist >= 680 m, when Source Site Plans compareFade
 * is active, or when plot filters dim unmatched houses.
 */
export function buildBuildingDetailsLayer(allPlots = [], { context = null, siteDetails = null } = {}) {
  const group = new THREE.Group();
  group.name = 'ArchitecturalBuildingDetails';

  const frameGeos = [];
  const glassGeos = [];
  const doorDarkGeos = [];
  const canopyGeos = [];
  const garageDoorGeos = [];
  const chimneyGeos = [];
  const chimneyPotGeos = [];

  // 1) Index garden centroids by plotId for true rear-facade detection
  const gardenByPlot = new Map();
  for (const gd of siteDetails?.gardens || []) {
    if (isReviewedGarden(gd) && gd.plotId && gd.pts?.length >= 3) {
      gardenByPlot.set(gd.plotId, polyCentroid(gd.pts));
    }
  }

  // 2) Spatial grid of all plot edge midpoints to detect party walls (never add windows on party walls!)
  const CELL = 20;
  const edgeGrid = new Map();
  const insertEdge = (mx, mz, plotId) => {
    const key = `${Math.floor(mx / CELL)},${Math.floor(mz / CELL)}`;
    if (!edgeGrid.has(key)) edgeGrid.set(key, []);
    edgeGrid.get(key).push([mx, mz, plotId]);
  };
  const isPartyWall = (mx, mz, plotId) => {
    const gx = Math.floor(mx / CELL);
    const gz = Math.floor(mz / CELL);
    for (let dx = -1; dx <= 1; dx++) {
      for (let dz = -1; dz <= 1; dz++) {
        const list = edgeGrid.get(`${gx + dx},${gz + dz}`);
        if (!list) continue;
        for (let i = 0; i < list.length; i++) {
          const e = list[i];
          if (e[2] === plotId) continue;
          if (Math.hypot(mx - e[0], mz - e[1]) < 0.95) return true;
        }
      }
    }
    return false;
  };
  for (const p of allPlots) {
    const fp = p.footprint;
    if (!fp || fp.length < 3 || p.isProposed) continue;
    for (let i = 0; i < fp.length; i++) {
      const a = fp[i];
      const b = fp[(i + 1) % fp.length];
      insertEdge((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, p.id);
    }
  }

  // 3) Spatial grid of vehicular roads for front-facade fallback
  const VEH = new Set(['trunk', 'primary', 'secondary', 'tertiary', 'residential', 'service', 'construction', 'planned_primary', 'planned_residential']);
  const roadGrid = new Map();
  const RCELL = 40;
  for (const rd of context?.roads || []) {
    if (!VEH.has(rd.cls) || !rd.pts?.length) continue;
    for (let i = 0; i < rd.pts.length - 1; i++) {
      const a = rd.pts[i];
      const b = rd.pts[i + 1];
      const mx = (a[0] + b[0]) * 0.5;
      const mz = (a[1] + b[1]) * 0.5;
      const key = `${Math.floor(mx / RCELL)},${Math.floor(mz / RCELL)}`;
      if (!roadGrid.has(key)) roadGrid.set(key, []);
      roadGrid.get(key).push([a, b]);
    }
  }
  const distToNearestRoad = (px, pz) => {
    const gx = Math.floor(px / RCELL);
    const gz = Math.floor(pz / RCELL);
    let best = Infinity;
    for (let dx = -1; dx <= 1; dx++) {
      for (let dz = -1; dz <= 1; dz++) {
        const list = roadGrid.get(`${gx + dx},${gz + dz}`);
        if (!list) continue;
        for (let i = 0; i < list.length; i++) {
          const [a, b] = list[i];
          const d = distPtSeg(px, pz, a[0], a[1], b[0], b[1]);
          if (d < best) best = d;
        }
      }
    }
    return best;
  };

  // 4) Build architectural facade geometry for every eligible plot
  for (const plot of allPlots) {
    if (plot.roadConflict || plot.id === 'V2-BARRATT-475' || plot.isHero || plot.id === 'V2-BARRATT-476' || plot.isProposed) continue;
    const fp = plot.footprint;
    if (!fp || fp.length < 3 || fp.length > 8) continue;

    const isApt = plot.propertyType === 'Apartments';
    const isGarage = plot.propertyType === 'Garage';
    const totalH = isGarage
      ? Math.min(3.4, plot.heightM || 3.2)
      : isApt
        ? Math.max(9.6, plot.heightM || 10.2)
        : (plot.heightM || 7.6);
    const roofCapH = isApt ? 0.42 : isGarage ? 0.92 : 2.15;
    const eaveH = isApt ? totalH - roofCapH : Math.max(isGarage ? 2.25 : 3.7, totalH - roofCapH);
    const [cx, cz] = polyCentroid(fp);
    const h = hashId(plot.id);

    // Build edge records with outward unit normal
    const edges = [];
    for (let i = 0; i < fp.length; i++) {
      const a = fp[i];
      const b = fp[(i + 1) % fp.length];
      const ex = b[0] - a[0];
      const ez = b[1] - a[1];
      const len = Math.hypot(ex, ez);
      if (len < 1.8) continue;
      const mx = (a[0] + b[0]) * 0.5;
      const mz = (a[1] + b[1]) * 0.5;
      let nx = -ez / len;
      let nz = ex / len;
      if ((mx - cx) * nx + (mz - cz) * nz < 0) {
        nx = -nx;
        nz = -nz;
      }
      const angleY = -Math.atan2(ez, ex);
      const party = isPartyWall(mx, mz, plot.id);
      const rdDist = distToNearestRoad(mx, mz);
      edges.push({ a, b, ex, ez, len, mx, mz, nx, nz, angleY, party, rdDist });
    }
    if (!edges.length) continue;

    // Identify front & rear wall indices
    const openEdges = edges.filter((e) => !e.party);
    if (!openEdges.length) continue;

    let rearEdge = null;
    let frontEdge = null;
    const gCent = gardenByPlot.get(plot.id);
    if (gCent && !isGarage) {
      let bestDot = -2;
      for (const e of openEdges) {
        const vx = gCent[0] - e.mx;
        const vz = gCent[1] - e.mz;
        const vlen = Math.hypot(vx, vz) || 1;
        const dot = (vx * e.nx + vz * e.nz) / vlen;
        if (dot > bestDot) {
          bestDot = dot;
          rearEdge = e;
        }
      }
    }
    if (rearEdge) {
      let bestOpp = -2;
      for (const e of openEdges) {
        if (e === rearEdge) continue;
        const dot = -(e.nx * rearEdge.nx + e.nz * rearEdge.nz);
        if (dot > bestOpp) {
          bestOpp = dot;
          frontEdge = e;
        }
      }
    } else {
      frontEdge = openEdges.reduce((best, cur) => (cur.rdDist < best.rdDist ? cur : best));
      rearEdge = openEdges.find((e) => e !== frontEdge && -(e.nx * frontEdge.nx + e.nz * frontEdge.nz) > 0.6) || null;
    }

    if (isGarage) {
      if (frontEdge && frontEdge.len >= 2.6) {
        const ox = frontEdge.mx + frontEdge.nx * 0.05;
        const oz = frontEdge.mz + frontEdge.nz * 0.05;
        const gw = Math.min(2.35, frontEdge.len - 0.55);
        addWallQuad(frameGeos, ox, 1.08, oz, gw + 0.18, 2.18, frontEdge.nx, frontEdge.nz);
        addWallQuad(garageDoorGeos, ox + frontEdge.nx * 0.02, 1.05, oz + frontEdge.nz * 0.02, gw, 2.05, frontEdge.nx, frontEdge.nz);
      }
      continue;
    }

    // Storeys & window row heights
    const storeys = isApt
      ? Math.max(3, Math.min(4, Math.round(eaveH / 2.85)))
      : (plot.storeys && plot.storeys >= 2.5 ? 2 : Math.max(1, Math.min(3, Math.round(plot.storeys || (eaveH / 2.7)))));
    const hasDormer = !isApt && ((plot.storeys && plot.storeys >= 2.5) || eaveH >= 6.4);
    const rowYs = [];
    for (let s = 0; s < storeys; s++) {
      const floorH = eaveH / storeys;
      const wy = s * floorH + floorH * 0.54;
      if (wy + 0.55 < eaveH) rowYs.push(wy);
    }

    for (const e of openEdges) {
      const isFront = e === frontEdge;
      const isRear = e === rearEdge;
      if (!isFront && !isRear && e.len < 4.8) continue;

      const baySpacing = isApt ? 3.1 : 2.85;
      const usableLen = e.len - 1.3;
      const nBays = isFront || isRear
        ? Math.max(1, Math.min(isApt ? 8 : 6, Math.floor(usableLen / baySpacing) + 1))
        : (e.len >= 5.5 ? 1 : 0);
      if (nBays <= 0) continue;

      const ux = e.ex / e.len;
      const uz = e.ez / e.len;
      const doorBay = isFront && !isApt ? (nBays >= 2 ? ((h & 1) ? 0 : nBays - 1) : 0) : -1;

      for (let b = 0; b < nBays; b++) {
        const frac = nBays === 1 ? 0 : (b / (nBays - 1) - 0.5) * Math.max(0.5, usableLen * 0.82);
        const bx = e.mx + ux * frac;
        const bz = e.mz + uz * frac;
        const ox = bx + e.nx * 0.05;
        const oz = bz + e.nz * 0.05;

        for (let r = 0; r < rowYs.length; r++) {
          const wy = rowYs[r];
          // Ground-floor front entrance door + porch canopy
          if (r === 0 && b === doorBay && isFront && !isApt) {
            addWallQuad(frameGeos, ox, 1.08, oz, 1.12, 2.18, e.nx, e.nz);
            addWallQuad(doorDarkGeos, ox + e.nx * 0.02, 1.05, oz + e.nz * 0.02, 0.96, 2.08, e.nx, e.nz);
            // Glazed transom, letter plate and recessed doorstep.
            addWallQuad(glassGeos, ox+e.nx*0.04, 1.74, oz+e.nz*0.04, 0.66, 0.38, e.nx, e.nz);
            addWallQuad(frameGeos, ox+e.nx*0.04, 0.86, oz+e.nz*0.04, 0.31, 0.07, e.nx, e.nz);
            addWallBox(frameGeos, bx+e.nx*0.25, 0.06, bz+e.nz*0.25, 1.2, 0.12, 0.52, e.angleY);
            addWallBox(canopyGeos, bx + e.nx * 0.34, 2.26, bz + e.nz * 0.34, 1.42, 0.14, 0.68, e.angleY);
            continue;
          }
          if (isRear && !isApt && r === 0 && b === 0 && e.len > 4.5 && e.len / nBays > 2.1) {
            addWallQuad(frameGeos, ox, 1.1, oz, 1.98, 2.2, e.nx, e.nz);
            addWallQuad(glassGeos, ox+e.nx*0.02, 1.1, oz+e.nz*0.02, 1.82, 2.04, e.nx, e.nz);
            addWallQuad(frameGeos, ox+e.nx*0.04, 1.1, oz+e.nz*0.04, 0.08, 2.04, e.nx, e.nz);
            continue;
          }
          const winW = isApt ? 1.18 : 1.12;
          const winH = r === 0 && isRear && !isApt ? 1.55 : 1.24;
          addWallQuad(frameGeos, ox, wy, oz, winW + 0.14, winH + 0.14, e.nx, e.nz);
          // Illustrative front elevation joinery, batched into the existing frame mesh.
          if (!isRear && !isApt) {
            addWallQuad(frameGeos, ox + e.nx * 0.045, wy, oz + e.nz * 0.045,
              0.055, winH, e.nx, e.nz);
            if (r === 0) addWallBox(frameGeos, ox + e.nx * 0.075,
              wy - winH / 2 - 0.06, oz + e.nz * 0.075, winW + 0.22, 0.09, 0.18, e.angleY);
          }
          addWallQuad(glassGeos, ox + e.nx * 0.02, wy, oz + e.nz * 0.02, winW, winH, e.nx, e.nz);
        }
      }

      // Dormer / roof window recessed into front roof slope of 2.5- / 3-storey houses
      let isSlopeEdge = true;
      if (fp.length === 4) {
        const e0 = Math.hypot(fp[1][0] - fp[0][0], fp[1][1] - fp[0][1]);
        const e1 = Math.hypot(fp[2][0] - fp[1][0], fp[2][1] - fp[1][1]);
        const e2 = Math.hypot(fp[3][0] - fp[2][0], fp[3][1] - fp[2][1]);
        const e3 = Math.hypot(fp[0][0] - fp[3][0], fp[0][1] - fp[3][1]);
        const lenA = (e0 + e2) * 0.5;
        const lenB = (e1 + e3) * 0.5;
        isSlopeEdge = Math.abs(lenA - lenB) < 0.8 || e.len >= Math.min(lenA, lenB) * 0.95;
      }
      if (isFront && hasDormer && e.len >= 4.0 && isSlopeEdge) {
        const boxDepth = 1.15;
        const inset = 0.62;
        const dx = e.mx - e.nx * inset;
        const dz = e.mz - e.nz * inset;
        const dy = eaveH + roofCapH * 0.42;
        addWallBox(frameGeos, dx, dy, dz, 1.12, 1.06, boxDepth, e.angleY);
        addWallQuad(
          glassGeos,
          dx + e.nx * (boxDepth * 0.5 + 0.02),
          dy,
          dz + e.nz * (boxDepth * 0.5 + 0.02),
          0.78,
          0.74,
          e.nx,
          e.nz
        );
        addWallBox(canopyGeos, dx, dy + 0.58, dz, 1.28, 0.14, boxDepth + 0.14, e.angleY);
      }
    }

    // Brick chimney stack + terracotta pot on ~35% of houses
    if (!isApt && (h % 3 === 0) && fp.length === 4) {
      const e0 = Math.hypot(fp[1][0] - fp[0][0], fp[1][1] - fp[0][1]);
      const e1 = Math.hypot(fp[2][0] - fp[1][0], fp[2][1] - fp[1][1]);
      const e2 = Math.hypot(fp[3][0] - fp[2][0], fp[3][1] - fp[2][1]);
      const e3 = Math.hypot(fp[0][0] - fp[3][0], fp[0][1] - fp[3][1]);
      const lenA = (e0 + e2) * 0.5;
      const lenB = (e1 + e3) * 0.5;
      const along01 = lenA >= lenB;
      const ldx = along01 ? fp[1][0] - fp[0][0] : fp[2][0] - fp[1][0];
      const ldz = along01 ? fp[1][1] - fp[0][1] : fp[2][1] - fp[1][1];
      const longLen = Math.hypot(ldx, ldz) || 1.0;
      const lx = ldx / longLen;
      const lz = ldz / longLen;
      const sx = -lz;
      const sz = lx;
      const chx = cx + lx * (longLen * 0.22) + sx * 0.25;
      const chz = cz + lz * (longLen * 0.22) + sz * 0.25;
      const chH = roofCapH * 0.95 + 0.85;
      const chy = eaveH + roofCapH * 0.55;
      addWallBox(chimneyGeos, chx, chy, chz, 0.58, chH, 0.58, 0);
      const pot = new THREE.CylinderGeometry(0.11, 0.14, 0.36, 7);
      pot.translate(chx, chy + chH * 0.5 + 0.18, chz);
      chimneyPotGeos.push(prepForMerge(pot));
    }
  }

  function addMerged(geos, matOpts, name) {
    if (!geos.length) return;
    const merged = mergeGeometries(geos, false);
    if (!merged) return;
    const mesh = new THREE.Mesh(merged, new THREE.MeshStandardMaterial(matOpts));
    mesh.renderOrder = RENDER_ORDER.buildings + 0.2;
    mesh.receiveShadow = true;
    mesh.name = name;
    group.add(mesh);
  }

  addMerged(frameGeos, { color: 0xf4f1ea, roughness: 0.62 }, 'ArchDetail_Frames');
  addMerged(glassGeos, { color: 0x567387, roughness: 0.20, metalness: 0.30 }, 'ArchDetail_Glass');
  addMerged(doorDarkGeos, { color: 0x26483e, roughness: 0.58 }, 'ArchDetail_FrontDoors');
  addMerged(canopyGeos, { color: 0x3f464d, roughness: 0.72 }, 'ArchDetail_PorchCanopies');
  addMerged(garageDoorGeos, { color: 0x5b6168, roughness: 0.68 }, 'ArchDetail_GarageDoors');
  addMerged(chimneyGeos, { color: 0x9b6e58, roughness: 0.88 }, 'ArchDetail_Chimneys');
  addMerged(chimneyPotGeos, { color: 0xb46248, roughness: 0.84 }, 'ArchDetail_ChimneyPots');

  let enabled = true;
  let faded = false;
  let filtered = false;
  let inRange = true;

  function syncVis() {
    group.visible = enabled && !faded && !filtered && inRange;
  }

  return {
    group,
    setEnabled(v) {
      enabled = Boolean(v);
      syncVis();
    },
    setFade(v) {
      faded = Boolean(v);
      syncVis();
    },
    setFiltered(v) {
      filtered = Boolean(v);
      syncVis();
    },
    updateLOD(cameraDist) {
      const next = cameraDist < 680;
      if (next !== inRange) {
        inRange = next;
        syncVis();
      }
    },
  };
}
