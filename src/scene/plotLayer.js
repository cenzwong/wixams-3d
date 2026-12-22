import * as THREE from 'three';
import { getPlotStyleForMode } from '../data/filters.js';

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

function makeFootprintRoof(pts, eaveY, capH = 1.65) {
  let cx = 0;
  let cz = 0;
  for (const [x, z] of pts) {
    cx += x;
    cz += z;
  }
  cx /= pts.length;
  cz /= pts.length;

  const n = pts.length;
  const inset = pts.map(([x, z]) => [cx + (x - cx) * 0.56, cz + (z - cz) * 0.56]);
  const pos = [];
  for (let i = 0; i < n; i++) {
    const j = (i + 1) % n;
    const [x0, z0] = pts[i];
    const [x1, z1] = pts[j];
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

/**
 * Builds the bespoke, recognisable 3-storey Norbury exterior for Plot 476:
 * - Structural footprint 4.06 m × 9.00 m facing 107° ESE toward Alder Street
 * - Buff-brick walls, dark slate pitched roof, front dormer, front door & glazing
 * - Rear garden pad (WNW) + tandem parking driveway strip on South side
 */
function buildNorburyHero(plot) {
  const g = new THREE.Group();
  g.position.set(plot.x, 0, plot.z);
  // Rotate so local +Z points along plot.orientationDeg (clockwise from North -Z)
  const rad = ((plot.orientationDeg ?? 107) * Math.PI) / 180;
  // Local +Z = (sin(theta), cos(theta)) -> to map to (sin(rad), -cos(rad)) use rotation.y = PI - rad
  g.rotation.y = Math.PI - rad;

  const W = 4.06;
  const D = 9.00;
  const eaveH = 6.55;
  const ridgeH = 2.85;

  const wallMat = new THREE.MeshStandardMaterial({ color: 0xdecbb0, roughness: 0.78 });
  const roofMat = new THREE.MeshStandardMaterial({ color: 0x3a3f46, roughness: 0.72 });
  const trimMat = new THREE.MeshStandardMaterial({ color: 0xf4f1ea, roughness: 0.6 });
  const glassMat = new THREE.MeshStandardMaterial({ color: 0x628094, roughness: 0.2, metalness: 0.25 });
  const doorMat = new THREE.MeshStandardMaterial({ color: 0x23493f, roughness: 0.55 });

  // Main house body
  const body = new THREE.Mesh(new THREE.BoxGeometry(W, eaveH, D), wallMat);
  body.position.y = eaveH * 0.5;
  body.castShadow = true;
  body.receiveShadow = true;
  g.add(body);

  // Pitched gable roof along X (ridge runs parallel to street, front slope faces +Z)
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

  // Small front dormer + gable window hint (aligned to Norbury 3D model, -X side)
  const dormer = new THREE.Mesh(new THREE.BoxGeometry(1.35, 1.45, 1.6), wallMat);
  dormer.position.set(-0.90, eaveH + 1.05, D * 0.22);
  dormer.castShadow = true;
  g.add(dormer);
  const dormerCap = new THREE.Mesh(new THREE.BoxGeometry(1.52, 0.2, 1.85), roofMat);
  dormerCap.position.set(-0.90, eaveH + 1.82, D * 0.22);
  g.add(dormerCap);

  // Front entrance door + canopy (+Z street facade, x=+0.60 matches norbury_model.js)
  const door = new THREE.Mesh(new THREE.BoxGeometry(0.95, 2.08, 0.14), doorMat);
  door.position.set(0.60, 1.04, D / 2 + 0.04);
  g.add(door);
  const canopy = new THREE.Mesh(new THREE.BoxGeometry(1.4, 0.16, 0.72), roofMat);
  canopy.position.set(0.60, 2.25, D / 2 + 0.34);
  g.add(canopy);

  // Front windows (ground + first + dormer)
  const winPositions = [
    [-0.90, 1.35, D / 2 + 0.04, 1.35, 1.3],
    [-0.90, 4.15, D / 2 + 0.04, 1.05, 1.25],
    [0.85, 4.15, D / 2 + 0.04, 1.05, 1.25],
    [-0.90, eaveH + 1.05, D * 0.22 + 0.82, 0.9, 0.9],
  ];
  for (const [x, y, z, w, h] of winPositions) {
    const frame = new THREE.Mesh(new THREE.BoxGeometry(w + 0.14, h + 0.14, 0.1), trimMat);
    frame.position.set(x, y, z - 0.02);
    g.add(frame);
    const pane = new THREE.Mesh(new THREE.BoxGeometry(w, h, 0.12), glassMat);
    pane.position.set(x, y, z);
    g.add(pane);
  }

  // Ground context: Rear garden (-Z, slightly wrapping -X) & Tandem driveway on SSW (-X) side
  // between Plot 476 and Plot 477, matching norbury_model.js and Barratt 3.1 (1B) site plan.
  const gardenMat = new THREE.MeshStandardMaterial({ color: 0x99bd7c, roughness: 0.96, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  const garden = new THREE.Mesh(new THREE.PlaneGeometry(W + 3.2, 9.0), gardenMat);
  garden.rotation.x = -Math.PI / 2;
  garden.position.set(-0.35, 0.11, -D / 2 - 4.5);
  garden.receiveShadow = true;
  g.add(garden);

  const driveMat = new THREE.MeshStandardMaterial({ color: 0x8f9294, roughness: 0.94, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  const drive = new THREE.Mesh(new THREE.PlaneGeometry(2.7, 11.0), driveMat);
  drive.rotation.x = -Math.PI / 2;
  drive.position.set(-(W / 2 + 1.45), 0.14, 0.8);
  drive.receiveShadow = true;
  g.add(drive);

  // Subtle tandem parking bay dividing lines matching norbury_model.js
  const stripeMat = new THREE.MeshBasicMaterial({ color: 0xe4dccb, polygonOffset: true, polygonOffsetFactor: -2 });
  const bayLines = [];
  for (const bz of [-4.4, 0.85, 6.1]) {
    const line = new THREE.Mesh(new THREE.PlaneGeometry(2.55, 0.08), stripeMat);
    line.rotation.x = -Math.PI / 2;
    line.position.set(-(W / 2 + 1.45), 0.145, bz);
    g.add(line);
    bayLines.push(line);
  }

  // Front paved walkway (+Z side) from front door toward Alder Street kerb
  const walkMat = new THREE.MeshStandardMaterial({ color: 0xd5cec0, roughness: 0.95, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1 });
  const walk = new THREE.Mesh(new THREE.PlaneGeometry(1.15, 3.8), walkMat);
  walk.rotation.x = -Math.PI / 2;
  walk.position.set(0.60, 0.14, D / 2 + 1.9);
  walk.receiveShadow = true;
  g.add(walk);

  // Subtle architectural beacon ring around Plot 476 (stays above road layer)
  const beaconGeo = new THREE.RingGeometry(6.8, 7.6, 40);
  beaconGeo.rotateX(-Math.PI / 2);
  const beaconMat = new THREE.MeshBasicMaterial({
    color: 0x23493f,
    transparent: true,
    opacity: 0.72,
    depthWrite: false,
    side: THREE.DoubleSide,
  });
  const beacon = new THREE.Mesh(beaconGeo, beaconMat);
  beacon.position.y = 0.56;
  g.add(beacon);

  return { group: g, body, roof, beacon, baseWall: 0xdecbb0, baseRoof: 0x3a3f46, wallMat, roofMat, padMeshes: [garden, drive, walk, ...bayLines] };
}

/**
 * Renders all interactive Barratt Willow Grove plots with instant status-mode
 * recolouring, independent filtering fade, hover/selection highlights, and LOD.
 */
export function buildPlotLayer(plotsData) {
  const group = new THREE.Group();
  group.name = 'WillowGrovePlotLayer';

  const plots = plotsData?.plots || [];
  const entries = new Map();
  const pickables = [];
  const detailPads = [];

  // Shared plot-selection and hover rings
  const selRingGeo = new THREE.RingGeometry(6.0, 6.8, 36);
  selRingGeo.rotateX(-Math.PI / 2);
  const selRing = new THREE.Mesh(
    selRingGeo,
    new THREE.MeshBasicMaterial({ color: 0x1d6f56, transparent: true, opacity: 0.95, side: THREE.DoubleSide, depthWrite: false })
  );
  selRing.position.y = 0.6;
  selRing.visible = false;
  group.add(selRing);

  const hoverRingGeo = new THREE.RingGeometry(5.5, 6.1, 36);
  hoverRingGeo.rotateX(-Math.PI / 2);
  const hoverRing = new THREE.Mesh(
    hoverRingGeo,
    new THREE.MeshBasicMaterial({ color: 0xd98a22, transparent: true, opacity: 0.85, side: THREE.DoubleSide, depthWrite: false })
  );
  hoverRing.position.y = 0.56;
  hoverRing.visible = false;
  group.add(hoverRing);

  for (const plot of plots) {
    const isHero = Boolean(plot.isHero || plot.id === 'V2-BARRATT-476');
    const isOsm = plot.geometryAccuracy === 'osm_footprint_matched';

    let wallMat;
    let roofMat;
    let bodyMesh;
    let roofMesh;
    let baseWall;
    let baseRoof;

    if (isHero) {
      const hero = buildNorburyHero(plot);
      group.add(hero.group);
      bodyMesh = hero.body;
      roofMesh = hero.roof;
      wallMat = hero.wallMat;
      roofMat = hero.roofMat;
      baseWall = hero.baseWall;
      baseRoof = hero.baseRoof;
      detailPads.push(...hero.padMeshes);
      hero.body.userData = { plotId: plot.id, plot };
      hero.roof.userData = { plotId: plot.id, plot };
      pickables.push(hero.body, hero.roof);
    } else {
      const pts = plot.footprint;
      if (!pts || pts.length < 3) continue;
      const eaveH = Math.max(3.6, (plot.heightM || 7.6) - 1.65);
      const wallGeo = makeFootprintExtrusion(pts, eaveH, 0.05);
      const roofGeo = makeFootprintRoof(pts, eaveH + 0.05, 1.65);

      baseWall = isOsm ? 0xe5d4bc : 0xdccbb4;
      baseRoof = isOsm ? 0x625852 : 0x8d5e4c;
      wallMat = new THREE.MeshStandardMaterial({ color: baseWall, roughness: 0.82 });
      roofMat = new THREE.MeshStandardMaterial({ color: baseRoof, roughness: 0.78 });

      bodyMesh = new THREE.Mesh(wallGeo, wallMat);
      bodyMesh.castShadow = true;
      bodyMesh.receiveShadow = true;
      bodyMesh.userData = { plotId: plot.id, plot };

      roofMesh = new THREE.Mesh(roofGeo, roofMat);
      roofMesh.castShadow = true;
      roofMesh.receiveShadow = true;
      roofMesh.userData = { plotId: plot.id, plot };

      group.add(bodyMesh, roofMesh);
      pickables.push(bodyMesh, roofMesh);

      // Lightweight parcel pad shown at closer zoom (LOD) — strictly below road pavements (>= 0.19)
      const padGeo = makeFootprintExtrusion(
        pts.map(([x, z]) => [plot.x + (x - plot.x) * 1.30, plot.z + (z - plot.z) * 1.30]),
        0.03,
        0.08
      );
      const padMat = new THREE.MeshStandardMaterial({
        color: isOsm ? 0xc2d1ae : 0xd8c9ae,
        roughness: 0.96,
        transparent: true,
        opacity: 0.55,
        polygonOffset: true,
        polygonOffsetFactor: -1,
        polygonOffsetUnits: -1,
      });
      const pad = new THREE.Mesh(padGeo, padMat);
      pad.receiveShadow = true;
      group.add(pad);
      detailPads.push(pad);

      // Subtle front driveway/access strip for non-OSM Parcel 3.1 plots oriented toward fronting street
      if (!isOsm && (plot.parcel === '3-1-1b' || plot.parcel === '3-1-2b')) {
        const rad = ((plot.orientationDeg ?? 107) * Math.PI) / 180;
        const fx = Math.sin(rad);
        const fz = -Math.cos(rad);
        const halfD = (plot.depthM || 8.6) * 0.5;
        const stripGeo = new THREE.PlaneGeometry(2.2, 4.2);
        stripGeo.rotateX(-Math.PI / 2);
        const stripMat = new THREE.MeshStandardMaterial({
          color: 0xaeb0ab,
          roughness: 0.94,
          transparent: true,
          opacity: 0.72,
          polygonOffset: true,
          polygonOffsetFactor: -1,
          polygonOffsetUnits: -1,
        });
        const strip = new THREE.Mesh(stripGeo, stripMat);
        strip.position.set(plot.x + fx * (halfD + 2.0), 0.115, plot.z + fz * (halfD + 2.0));
        strip.rotation.y = Math.PI - rad;
        strip.receiveShadow = true;
        group.add(strip);
        detailPads.push(strip);
      }
    }

    entries.set(plot.id, {
      plot,
      bodyMesh,
      roofMesh,
      wallMat,
      roofMat,
      baseWall,
      baseRoof,
      isHero,
      matched: true,
    });
  }

  let currentMode = 'natural';
  let selectedId = null;
  let hoveredId = null;

  function applyEntryAppearance(e) {
    const isSel = e.plot.id === selectedId;
    const isHov = e.plot.id === hoveredId;

    if (!e.matched && !isSel) {
      e.wallMat.color.setHex(0xc9cccb);
      e.roofMat.color.setHex(0xb4b8b8);
      e.wallMat.transparent = true;
      e.roofMat.transparent = true;
      e.wallMat.opacity = 0.28;
      e.roofMat.opacity = 0.28;
      e.wallMat.emissive.setHex(0x000000);
      e.roofMat.emissive.setHex(0x000000);
      return;
    }

    e.wallMat.transparent = false;
    e.roofMat.transparent = false;
    e.wallMat.opacity = 1.0;
    e.roofMat.opacity = 1.0;

    if (currentMode === 'natural') {
      e.wallMat.color.setHex(e.baseWall);
      e.roofMat.color.setHex(e.baseRoof);
    } else {
      const style = getPlotStyleForMode(e.plot, currentMode);
      const col = new THREE.Color(style ? style.hex : 0x8d9196);
      e.wallMat.color.copy(col).lerp(new THREE.Color(0xffffff), 0.14);
      e.roofMat.color.copy(col).lerp(new THREE.Color(0x1f2422), 0.16);
    }

    if (isSel) {
      e.wallMat.emissive.setHex(0x144734);
      e.roofMat.emissive.setHex(0x144734);
      e.wallMat.emissiveIntensity = 0.35;
      e.roofMat.emissiveIntensity = 0.28;
    } else if (isHov) {
      e.wallMat.emissive.setHex(0x6b4510);
      e.roofMat.emissive.setHex(0x6b4510);
      e.wallMat.emissiveIntensity = 0.28;
      e.roofMat.emissiveIntensity = 0.22;
    } else {
      e.wallMat.emissive.setHex(0x000000);
      e.roofMat.emissive.setHex(0x000000);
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
      ring.visible = false; // Hero Plot 476 already has its dedicated emerald beacon ring
      return;
    }
    const p = e.plot;
    ring.position.set(p.x, 0.58, p.z);
    const sc = Math.max(0.95, Math.min(2.1, Math.max(p.widthM || 6, p.depthM || 8) / 8.5));
    ring.scale.set(sc, sc, 1);
    ring.visible = true;
  }

  return {
    group,
    pickables,
    entries,
    setVisualMode(mode) {
      currentMode = mode;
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
      const showPads = cameraDist < 480;
      for (const pad of detailPads) {
        pad.visible = showPads;
      }
    },
  };
}
