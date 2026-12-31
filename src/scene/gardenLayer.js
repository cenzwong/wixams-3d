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

export function makeFlatPoly(pts, y = 0) {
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

function makeRibbon(pts, width, y = 0.0, addCaps = true) {
  if (!pts || pts.length < 2) return null;
  const hw = width * 0.5;
  const positions = [];
  const normals = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const [x0, z0] = pts[i];
    const [x1, z1] = pts[i + 1];
    const dx = x1 - x0;
    const dz = z1 - z0;
    const len = Math.hypot(dx, dz);
    if (len < 0.05) continue;
    const nx = (-dz / len) * hw;
    const nz = (dx / len) * hw;
    positions.push(
      x0 + nx, y, z0 + nz,  x1 + nx, y, z1 + nz,  x0 - nx, y, z0 - nz,
      x0 - nx, y, z0 - nz,  x1 + nx, y, z1 + nz,  x1 - nx, y, z1 - nz
    );
    for (let k = 0; k < 6; k++) normals.push(0, 1, 0);
  }
  if (!positions.length) return null;
  if (addCaps) {
    for (const [px, pz] of pts) {
      pushDiscCap(positions, normals, px, pz, hw, y, 6);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(positions, 3));
  geo.setAttribute('normal', new THREE.Float32BufferAttribute(normals, 3));
  return geo;
}

function makeOrientedBox(cx, cy, cz, len, height, thick, angleY) {
  const g = new THREE.BoxGeometry(len, height, thick);
  if (angleY) g.rotateY(angleY);
  g.translate(cx, cy, cz);
  return prepForMerge(g);
}

function makeWallSegment(p0, p1, height, thick, yBase = 0) {
  const dx = p1[0] - p0[0];
  const dz = p1[1] - p0[1];
  const len = Math.hypot(dx, dz);
  if (len < 0.15) return null;
  const cx = (p0[0] + p1[0]) * 0.5;
  const cz = (p0[1] + p1[1]) * 0.5;
  const angleY = -Math.atan2(dz, dx);
  return makeOrientedBox(cx, yBase + height * 0.5, cz, len, height, thick, angleY);
}

function buildMultiLobeCanopyGeo(lobes) {
  const parts = [];
  for (const [x, y, z, sx, sy, sz, detail] of lobes) {
    const g = new THREE.IcosahedronGeometry(1, detail);
    g.scale(sx, sy, sz);
    g.translate(x, y, z);
    parts.push(prepForMerge(g));
  }
  return mergeGeometries(parts, false);
}

function hashIdx(i) {
  let h = (i * 2654435761) >>> 0;
  return h;
}

/**
 * Renders true site-plan-derived gardens, public open spaces, attenuation ponds,
 * park footpaths, block-paved driveways, rear patios, indicative plot edges, 1.8 m brick
 * screen walls with coping, low play-area rails, hedges, timber footbridges,
 * play equipment, garden-square plazas, and 3-archetype instanced site-plan trees.
 *
 * Uses mergeGeometries + InstancedMesh (< 20 draw calls total).
 */
export function buildGardenLayer(siteDetails = null) {
  const group = new THREE.Group();
  group.name = 'SiteDetailsGardenLayer';

  const flatGroup = new THREE.Group();
  flatGroup.name = 'SiteDetailsFlatGround';
  const structuresGroup = new THREE.Group();
  structuresGroup.name = 'SiteDetails3DStructures';
  const finePostsGroup = new THREE.Group();
  finePostsGroup.name = 'SiteDetailsFinePosts';
  const treesGroup = new THREE.Group();
  treesGroup.name = 'SiteDetailsTrees';

  group.add(flatGroup, structuresGroup, treesGroup);
  const fences = new THREE.Group();
  const posts = new THREE.Group();
  fences.name = 'IndicativeBoundaries';
  fences.visible = false;
  fences.add(posts);
  structuresGroup.add(finePostsGroup, fences);

  if (!siteDetails) {
    return {
      group,
      setVisible(v) { group.visible = Boolean(v); },
      setCompareFade() {},
      updateLOD() {},
    };
  }

  const flatMats = [];
  const privateGardenMeshes = [];
  function addFlatMesh(geos, color, order, { roughness = 0.94, metalness = 0.0, baseOpacity = 1.0 } = {}) {
    if (!geos.length) return null;
    const merged = mergeGeometries(geos, false);
    if (!merged) return null;
    const mat = new THREE.MeshStandardMaterial({
      color,
      roughness,
      metalness,
      transparent: baseOpacity < 1.0,
      opacity: baseOpacity,
      depthTest: false,
      depthWrite: false,
    });
    const m = new THREE.Mesh(merged, mat);
    m.renderOrder = order;
    m.receiveShadow = true;
    flatGroup.add(m);
    flatMats.push({ mat, baseOpacity });
    return m;
  }

  // ---------------------------------------------------------------------------
  // 1) Flat Ground Layers (y = 0.0, strict painter's order below roadKerbs)
  // ---------------------------------------------------------------------------
  const pubPos = [];
  const pubMeadow = [];
  for (const pg of siteDetails.publicGreens || []) {
    const geo = makeFlatPoly(pg.pts, 0.0);
    if (!geo) continue;
    if (pg.kind === 'meadow' || pg.kind === 'verge') pubMeadow.push(geo);
    else pubPos.push(geo);
  }
  addFlatMesh(pubMeadow, 0xc0d2a2, RENDER_ORDER.sitePublicGreen, { roughness: 0.96 });
  addFlatMesh(pubPos, 0xb2ca96, RENDER_ORDER.sitePublicGreen + 0.1, { roughness: 0.95 });

  // Ponds: vegetated outer bank + reflective water interior
  const pondBankGeos = [];
  const pondWaterGeos = [];
  for (const pd of siteDetails.ponds || []) {
    if (!pd.pts || pd.pts.length < 3) continue;
    const wGeo = makeFlatPoly(pd.pts, 0.0);
    if (wGeo) pondWaterGeos.push(wGeo);
    // Vegetated reed margin band following pond edge
    const ring = [...pd.pts, pd.pts[0]];
    const bGeo = makeRibbon(ring, 2.2, 0.0, true);
    if (bGeo) pondBankGeos.push(bGeo);
  }
  addFlatMesh(pondBankGeos, 0x7d9764, RENDER_ORDER.sitePondBank, { roughness: 0.95 });
  addFlatMesh(pondWaterGeos, 0x5c93a6, RENDER_ORDER.sitePond, { roughness: 0.22, metalness: 0.14 });

  // Private plot gardens in 3 subtle natural lawn tones so neighboring plots read distinctly
  const gBuckets = [[], [], []];
  for (const gd of siteDetails.gardens || []) {
    const geo = makeFlatPoly(gd.pts, 0.0);
    if (geo) gBuckets[(gd.tone ?? 0) % 3].push(geo);
  }
  privateGardenMeshes.push(
    addFlatMesh(gBuckets[0], 0x9fc07e, RENDER_ORDER.siteGarden, { roughness: 0.95 }),
    addFlatMesh(gBuckets[1], 0xa8c787, RENDER_ORDER.siteGarden + 0.05, { roughness: 0.95 }),
    addFlatMesh(gBuckets[2], 0x96b876, RENDER_ORDER.siteGarden + 0.1, { roughness: 0.95 }),
  );
  for (const mesh of privateGardenMeshes) if (mesh) mesh.visible = false;

  // Rear patios
  const patioGeos = [];
  for (const pt of siteDetails.patios || []) {
    const geo = makeFlatPoly(pt.pts, 0.0);
    if (geo) patioGeos.push(geo);
  }
  addFlatMesh(patioGeos, 0xd8d0c0, RENDER_ORDER.sitePatio, { roughness: 0.92 });

  // Play area safety mulch / square focal pads
  const playPadGeos = [];
  for (const pa of siteDetails.playAreas || []) {
    const geo = makeFlatPoly(pa.pts, 0.0);
    if (geo) playPadGeos.push(geo);
  }
  addFlatMesh(playPadGeos, 0xccb998, RENDER_ORDER.sitePlayPad, { roughness: 0.95 });

  // Park footpaths & formal garden square walks
  const pathGeos = [];
  for (const fp of siteDetails.footpaths || []) {
    const geo = makeRibbon(fp.pts, fp.width || 2.1, 0.0, true);
    if (geo) pathGeos.push(geo);
  }
  addFlatMesh(pathGeos, 0xded5c1, RENDER_ORDER.siteFootpath, { roughness: 0.95 });

  // Block-paved driveways, parking courts & retail plaza
  const driveGeos = [];
  const plazaGeos = [];
  for (const dr of siteDetails.driveways || []) {
    const geo = makeFlatPoly(dr.pts, 0.0);
    if (!geo) continue;
    if (dr.kind === 'plaza') plazaGeos.push(geo);
    else driveGeos.push(geo);
  }
  addFlatMesh(driveGeos, 0xa89b8d, RENDER_ORDER.siteDriveway, { roughness: 0.91 });
  addFlatMesh(plazaGeos, 0xd6cfc2, RENDER_ORDER.siteDriveway + 0.1, { roughness: 0.90 });

  // ---------------------------------------------------------------------------
  // 2) 3D Garden Boundaries, Walls, Hedges, Footbridges & Play Furniture
  // ---------------------------------------------------------------------------
  const indicativeEdgeGeos = [];
  const timberPostGeos = [];
  const brickWallGeos = [];
  const brickCapGeos = [];
  const lowRailGeos = [];

  for (const f of siteDetails.fences || []) {
    const p0 = f.p0;
    const p1 = f.p1;
    const dx = p1[0] - p0[0];
    const dz = p1[1] - p0[1];
    const len = Math.hypot(dx, dz);
    if (len < 0.5) continue;

    if (f.kind === 'brick_wall') {
      const w = makeWallSegment(p0, p1, 1.82, 0.24, 0.0);
      const c = makeWallSegment(p0, p1, 0.09, 0.30, 1.82);
      if (w) brickWallGeos.push(w);
      if (c) brickCapGeos.push(c);
    } else if (f.kind === 'low_rail') {
      const r1 = makeWallSegment(p0, p1, 0.10, 0.08, 0.45);
      const r2 = makeWallSegment(p0, p1, 0.10, 0.08, 0.92);
      if (r1) lowRailGeos.push(r1);
      if (r2) lowRailGeos.push(r2);
      const steps = Math.max(1, Math.round(len / 2.2));
      for (let k = 0; k <= steps; k++) {
        const t = k / steps;
        timberPostGeos.push(makeOrientedBox(p0[0] + dx * t, 0.52, p0[1] + dz * t, 0.12, 1.04, 0.12, 0));
      }
    } else {
      // Garden edges come from indicative plan traces. Show a ground-level,
      // broken line instead of inventing a fence material, height or posts.
      const dash = 0.8;
      const gap = 0.65;
      const count = Math.max(1, Math.floor(len / (dash + gap)));
      for (let k = 0; k < count; k++) {
        const start = Math.min(1, k * (dash + gap) / len);
        const end = Math.min(1, (k * (dash + gap) + dash) / len);
        if (end <= start) continue;
        const mid = (start + end) * 0.5;
        indicativeEdgeGeos.push(makeOrientedBox(
          p0[0] + dx * mid, 0.035, p0[1] + dz * mid,
          len * (end - start), 0.035, 0.08, -Math.atan2(dz, dx)
        ));
      }
    }
  }

  function addSolidMesh(geos, color, targetGroup, { roughness = 0.88, castShadow = true } = {}) {
    if (!geos.length) return null;
    const merged = mergeGeometries(geos, false);
    if (!merged) return null;
    const mesh = new THREE.Mesh(
      merged,
      new THREE.MeshStandardMaterial({ color, roughness })
    );
    mesh.castShadow = castShadow;
    mesh.receiveShadow = true;
    mesh.renderOrder = RENDER_ORDER.gardenStructures;
    targetGroup.add(mesh);
    return mesh;
  }

  addSolidMesh(indicativeEdgeGeos, 0x647a5b, fences, { roughness: 0.90, castShadow: false });
  addSolidMesh(brickWallGeos, 0xbd9475, fences, { roughness: 0.86 });
  addSolidMesh(brickCapGeos, 0xded6c8, fences, { roughness: 0.82 });
  addSolidMesh(lowRailGeos, 0x9b7c5a, fences, { roughness: 0.90 });
  addSolidMesh(timberPostGeos, 0x6f573f, posts, { roughness: 0.92, castShadow: false });

  // Illustrative planting inside matched lawn polygons. Keep the planting
  // away from the boundary and skip narrow or irregular corners.
  const beds = [], leaves = [], blooms = [];
  for (const garden of siteDetails.gardens) {
    if (!garden.plotId || garden.plotId === 'V2-BARRATT-476' || garden.areaM2 < 24) continue;
    const pts = garden.pts;
    const inside = (x,z) => {
      let odd = false;
      for (let i=0,j=pts.length-1; i<pts.length; j=i++) {
        const [a,b]=pts[i], [c,d]=pts[j];
        if ((b>z)!==(d>z) && x<a+(z-b)*(c-a)/(d-b)) odd=!odd;
      }
      return odd;
    };
    for (let i=0; i<pts.length; i++) {
      const [a,b]=pts[i], [c,d]=pts[(i+1)%pts.length];
      const length=Math.hypot(c-a,d-b);
      if (length < 3) continue;
      const u=(c-a)/length,v=(d-b)/length;
      const side=inside((a+c)/2-v*0.6,(b+d)/2+u*0.6)?1:-1;
      const x=(a+c)/2-side*v*0.6,z=(b+d)/2+side*u*0.6;
      if (![-1,0,1].every(t=>[-0.38,0,0.38].every(w=>inside(x+t*u-w*v,z+t*v+w*u)))) continue;
      beds.push(makeOrientedBox(x,0.14,z,1.92,0.28,0.66,-Math.atan2(v,u)));
      for (const t of [-0.6,0,0.6]) {
        const y=t===0?0.57:0.44;
        leaves.push(prepForMerge(new THREE.IcosahedronGeometry(0.34,0).translate(x+t*u,y,z+t*v)));
        blooms.push(prepForMerge(new THREE.IcosahedronGeometry(0.11,0).translate(x+t*u,y+0.27,z+t*v)));
      }
      break;
    }
  }
  addSolidMesh(beds,0x935d41,finePostsGroup);
  addSolidMesh(leaves,0x45794c,finePostsGroup);
  addSolidMesh(blooms,0xe7b76e,finePostsGroup,{castShadow:false});

  // 3D Landscaped Hedges
  const hedgeGeos = [];
  for (const h of siteDetails.hedges || []) {
    const pts = h.pts || [];
    const width = h.width || 0.9;
    const height = h.height || 1.05;
    for (let i = 0; i < pts.length - 1; i++) {
      const seg = makeWallSegment(pts[i], pts[i + 1], height, width, 0.0);
      if (seg) hedgeGeos.push(seg);
    }
  }
  addSolidMesh(hedgeGeos, 0x4f7245, structuresGroup, { roughness: 0.95 });

  // 3D Timber Footbridges (DWH R7 Town Park & OS5 Swale)
  const bridgeDeckGeos = [];
  const bridgeRailGeos = [];
  for (const br of siteDetails.bridges || []) {
    const [x0, z0] = br.p0;
    const [x1, z1] = br.p1;
    const dx = x1 - x0;
    const dz = z1 - z0;
    const len = Math.hypot(dx, dz);
    if (len < 1.0) continue;
    const w = br.width || 2.3;
    const cx = (x0 + x1) * 0.5;
    const cz = (z0 + z1) * 0.5;
    const ang = -Math.atan2(dz, dx);
    const nx = (-dz / len) * (w * 0.48);
    const nz = (dx / len) * (w * 0.48);

    bridgeDeckGeos.push(makeOrientedBox(cx, 0.24, cz, len + 0.6, 0.22, w, ang));
    for (const sgn of [-1, 1]) {
      const a = [x0 + nx * sgn, z0 + nz * sgn];
      const b = [x1 + nx * sgn, z1 + nz * sgn];
      const rTop = makeWallSegment(a, b, 0.10, 0.10, 1.06);
      const rMid = makeWallSegment(a, b, 0.08, 0.08, 0.66);
      if (rTop) bridgeRailGeos.push(rTop);
      if (rMid) bridgeRailGeos.push(rMid);
      const nPosts = Math.max(2, Math.round(len / 2.2));
      for (let k = 0; k <= nPosts; k++) {
        const t = k / nPosts;
        bridgeRailGeos.push(makeOrientedBox(a[0] + dx * t, 0.66, a[1] + dz * t, 0.14, 1.05, 0.14, 0));
      }
    }
  }
  addSolidMesh(bridgeDeckGeos, 0xa2815d, structuresGroup, { roughness: 0.88 });
  addSolidMesh(bridgeRailGeos, 0x6c533b, structuresGroup, { roughness: 0.88 });

  // 3D Play Areas & Garden Square Focal Plazas
  const equipTimberGeos = [];
  const equipAccentGeos = [];
  const planterStoneGeos = [];
  const planterFoliageGeos = [];

  for (const pa of siteDetails.playAreas || []) {
    const cx = pa.cx;
    const cz = pa.cz;
    if (pa.kind === 'leap' || pa.kind === 'sneap') {
      // Climbing tower + pitched roof
      equipTimberGeos.push(makeOrientedBox(cx - 2.2, 1.4, cz, 2.2, 2.8, 2.2, 0.2));
      const roof = new THREE.ConeGeometry(1.9, 1.15, 4);
      roof.rotateY(Math.PI / 4 + 0.2);
      roof.translate(cx - 2.2, 3.35, cz);
      equipAccentGeos.push(prepForMerge(roof));
      // Slide chute
      const slide = makeOrientedBox(cx - 0.1, 1.05, cz + 0.35, 2.7, 0.22, 0.72, 0.2);
      equipAccentGeos.push(slide);
      // Swing beam & A-frame legs
      equipTimberGeos.push(makeOrientedBox(cx + 3.4, 2.25, cz - 1.2, 3.4, 0.18, 0.18, 0.0));
      equipTimberGeos.push(makeOrientedBox(cx + 1.8, 1.15, cz - 1.2, 0.16, 2.35, 0.16, 0.0));
      equipTimberGeos.push(makeOrientedBox(cx + 5.0, 1.15, cz - 1.2, 0.16, 2.35, 0.16, 0.0));
      // Park benches
      for (const [bx, bz, ba] of [[cx - 5.2, cz + 3.0, 0], [cx + 4.8, cz + 3.2, 0.4]]) {
        equipTimberGeos.push(makeOrientedBox(bx, 0.45, bz, 1.9, 0.16, 0.55, ba));
        equipTimberGeos.push(makeOrientedBox(bx, 0.78, bz - 0.22, 1.9, 0.32, 0.10, ba));
      }
    } else if (pa.kind === 'square_focal') {
      // Circular stone planter ring + ornamental foliage + 4 perimeter benches
      const ring = new THREE.CylinderGeometry(3.2, 3.4, 0.52, 16);
      ring.translate(cx, 0.26, cz);
      planterStoneGeos.push(prepForMerge(ring));
      const shrub = new THREE.CylinderGeometry(2.7, 2.9, 0.45, 14);
      shrub.translate(cx, 0.62, cz);
      planterFoliageGeos.push(prepForMerge(shrub));
      for (let k = 0; k < 4; k++) {
        const a = (k / 4) * Math.PI * 2 + Math.PI / 4;
        const bx = cx + Math.cos(a) * 5.2;
        const bz = cz + Math.sin(a) * 5.2;
        equipTimberGeos.push(makeOrientedBox(bx, 0.44, bz, 1.9, 0.14, 0.52, -a + Math.PI / 2));
      }
    }
  }
  addSolidMesh(equipTimberGeos, 0x8d6c4d, finePostsGroup, { roughness: 0.88 });
  addSolidMesh(equipAccentGeos, 0x3b7261, finePostsGroup, { roughness: 0.65 });
  addSolidMesh(planterStoneGeos, 0xd8d2c6, finePostsGroup, { roughness: 0.84 });
  addSolidMesh(planterFoliageGeos, 0x5c804e, finePostsGroup, { roughness: 0.94 });

  // ---------------------------------------------------------------------------
  // 3) True Site-Plan Instanced Trees (3 Architectural Species)
  // ---------------------------------------------------------------------------
  const buckets = {
    broadleaf: [],
    street: [],
    blossom: [],
  };
  for (const tr of siteDetails.trees || []) {
    const sp = buckets[tr.species] ? tr.species : 'broadleaf';
    buckets[sp].push(tr);
  }

  const dummy = new THREE.Object3D();
  const tmpCol = new THREE.Color();

  const speciesDefs = {
    broadleaf: {
      canopyGeo: buildMultiLobeCanopyGeo([
        [0, 1.0, 0, 0.95, 0.82, 0.95, 1],
        [0.42, 0.85, 0.25, 0.65, 0.62, 0.62, 1],
        [-0.38, 0.92, -0.22, 0.62, 0.60, 0.66, 1],
      ]),
      trunkGeo: new THREE.CylinderGeometry(0.11, 0.18, 1.0, 6),
      trunkColor: 0x6a5443,
      palette: [0x618356, 0x6f9260, 0x55764c, 0x7a9866],
      trunkH: 0.95,
      canopyY: 1.45,
      canopyScaleY: 0.95,
    },
    street: {
      canopyGeo: buildMultiLobeCanopyGeo([
        [0, 0.9, 0, 0.72, 1.05, 0.72, 1],
        [0, 1.55, 0, 0.48, 0.72, 0.48, 1],
      ]),
      trunkGeo: new THREE.CylinderGeometry(0.08, 0.13, 1.0, 6),
      trunkColor: 0x8f8274,
      palette: [0x6e9162, 0x7c9c6b, 0x64845a],
      trunkH: 1.05,
      canopyY: 1.42,
      canopyScaleY: 1.05,
    },
    blossom: {
      canopyGeo: buildMultiLobeCanopyGeo([
        [0, 0.95, 0, 0.90, 0.72, 0.90, 1],
        [0.34, 0.88, -0.2, 0.56, 0.52, 0.56, 1],
      ]),
      trunkGeo: new THREE.CylinderGeometry(0.09, 0.14, 1.0, 6),
      trunkColor: 0x5b4638,
      palette: [0xe6c1c9, 0xedcfd6, 0xe8d9d5],
      trunkH: 0.88,
      canopyY: 1.32,
      canopyScaleY: 0.85,
    },
  };

  for (const [sp, list] of Object.entries(buckets)) {
    if (!list.length) continue;
    const def = speciesDefs[sp];
    const cMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.90 });
    const cMesh = new THREE.InstancedMesh(def.canopyGeo, cMat, list.length);
    cMesh.castShadow = true;
    cMesh.receiveShadow = true;
    cMesh.renderOrder = RENDER_ORDER.gardenStructures;

    const tMat = new THREE.MeshStandardMaterial({ color: def.trunkColor, roughness: 0.95 });
    const tMesh = new THREE.InstancedMesh(def.trunkGeo, tMat, list.length);
    tMesh.renderOrder = RENDER_ORDER.gardenStructures;

    list.forEach((tr, i) => {
      const r = Math.max(1.6, Math.min(6.0, tr.r || 2.8));
      const h = hashIdx(i + Math.round(tr.x * 7 + tr.z * 13));
      const rot = ((h % 360) * Math.PI) / 180;
      const yScale = r * def.canopyScaleY;

      dummy.position.set(tr.x, r * def.canopyY, tr.z);
      dummy.rotation.set(0, rot, 0);
      dummy.scale.set(r, yScale, r);
      dummy.updateMatrix();
      cMesh.setMatrixAt(i, dummy.matrix);
      tmpCol.setHex(def.palette[h % def.palette.length]);
      cMesh.setColorAt(i, tmpCol);

      const th = r * def.trunkH * 1.35;
      dummy.position.set(tr.x, th * 0.5, tr.z);
      dummy.scale.set(r * 0.72, th, r * 0.72);
      dummy.updateMatrix();
      tMesh.setMatrixAt(i, dummy.matrix);
    });
    cMesh.instanceMatrix.needsUpdate = true;
    if (cMesh.instanceColor) cMesh.instanceColor.needsUpdate = true;
    tMesh.instanceMatrix.needsUpdate = true;
    treesGroup.add(cMesh, tMesh);
  }

  let layerEnabled = true;
  let compareFaded = false;

  function applyVisibility() {
    group.visible = layerEnabled;
    if (!layerEnabled) return;
    treesGroup.visible = !compareFaded;
    structuresGroup.visible = !compareFaded;
    for (const { mat, baseOpacity } of flatMats) {
      const op = compareFaded ? baseOpacity * 0.22 : baseOpacity;
      mat.transparent = op < 1.0;
      mat.opacity = op;
      mat.needsUpdate = true;
    }
  }

  return {
    group,
    setBoundaries(v) {
      const visible = Boolean(v);
      fences.visible = visible;
      for (const mesh of privateGardenMeshes) if (mesh) mesh.visible = visible;
    },
    boundariesVisible() { return group.visible && fences.visible; },
    setVisible(v) {
      layerEnabled = Boolean(v);
      applyVisibility();
    },
    setCompareFade(faded) {
      compareFaded = Boolean(faded);
      applyVisibility();
    },
    updateLOD(cameraDist) {
      if (!layerEnabled || compareFaded) return;
      posts.visible = finePostsGroup.visible = cameraDist < 550;
      structuresGroup.visible = cameraDist < 1100;
    },
  };
}
