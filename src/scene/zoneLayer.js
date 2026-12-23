import * as THREE from 'three';
import { latLonToScene } from '../data/projection.js';
import { DEVELOPER_STYLES } from '../data/filters.js';
import { LAYER_Y, RENDER_ORDER } from './layerStack.js';

const CATEGORY_COLORS = {
  village: { line: 0x23493f, fill: 0x23493f },
  infrastructure: { line: 0xb87624, fill: 0xc4832b },
  commercial: { line: 0x5c6f7e, fill: 0x6b7f8e },
  proposed: { line: 0xc4832b, fill: 0xd89b49 },
  wider_development: { line: 0x4e7a6d, fill: 0x4e7a6d },
  school: { line: 0x3f6e8c, fill: 0x4c8fb0 },
  open_space: { line: 0x568255, fill: 0x6fa16d },
  local_authority: { line: 0x6c4d8f, fill: 0x6c4d8f },
};

/**
 * Renders clean village boundaries, proposed future schemes (dashed),
 * clickable softly-tinted Developer Parcel zones (with crisp outlines), and
 * optional council boundary split. Strictly layered via LAYER_Y / RENDER_ORDER
 * with zero polygonOffset collisions.
 */
export function buildZoneLayer(zonesGeoJson, developerParcels = []) {
  const group = new THREE.Group();
  group.name = 'ZoneLayer';

  const villageGroup = new THREE.Group();
  const proposedGroup = new THREE.Group();
  const authorityGroup = new THREE.Group();
  const parcelsGroup = new THREE.Group();
  parcelsGroup.name = 'DeveloperParcelOutlines';
  group.add(villageGroup, proposedGroup, authorityGroup, parcelsGroup);

  const pickables = [];
  const entries = new Map();
  const parcelEntries = new Map();

  for (const feature of zonesGeoJson?.features || []) {
    const props = feature.properties;
    const cat = props.category;
    if (cat === 'open_space' || cat === 'school') continue;

    const ring = feature.geometry?.coordinates?.[0];
    if (!ring || ring.length < 3) continue;

    const pts = ring.map(([lon, lat]) => latLonToScene(lat, lon));
    const colors = CATEGORY_COLORS[cat] || CATEGORY_COLORS.village;
    const isProposed = Boolean(props.isProposed);
    const isLA = cat === 'local_authority';
    const targetParent = isLA ? authorityGroup : isProposed ? proposedGroup : villageGroup;

    const yLine = isLA ? LAYER_Y.zoneLine + 0.14 : isProposed ? LAYER_Y.zoneLine + 0.04 : LAYER_Y.zoneLine;
    const linePts = pts.map((p) => new THREE.Vector3(p.x, yLine, p.z));
    const lineGeo = new THREE.BufferGeometry().setFromPoints(linePts);

    let line;
    if (isProposed || isLA) {
      const lineMat = new THREE.LineDashedMaterial({
        color: colors.line,
        dashSize: isLA ? 30 : 18,
        gapSize: isLA ? 16 : 11,
        transparent: true,
        opacity: isLA ? 0.82 : 0.72,
        depthWrite: false,
      });
      line = new THREE.Line(lineGeo, lineMat);
      line.computeLineDistances();
    } else {
      const lineMat = new THREE.LineBasicMaterial({
        color: colors.line,
        transparent: true,
        opacity: cat === 'village' ? 0.42 : 0.25,
        depthWrite: false,
      });
      line = new THREE.Line(lineGeo, lineMat);
    }
    line.renderOrder = RENDER_ORDER.zoneLine;
    targetParent.add(line);

    const shape = new THREE.Shape();
    shape.moveTo(pts[0].x, -pts[0].z);
    for (let i = 1; i < pts.length; i++) {
      shape.lineTo(pts[i].x, -pts[i].z);
    }
    shape.closePath();
    const fillGeo = new THREE.ShapeGeometry(shape);
    fillGeo.rotateX(-Math.PI / 2);

    const baseOpacity = isProposed ? 0.08 : 0.0;
    const fillMat = new THREE.MeshBasicMaterial({
      color: colors.fill,
      transparent: true,
      opacity: baseOpacity,
      depthWrite: false,
    });
    const fill = new THREE.Mesh(fillGeo, fillMat);
    fill.position.y = LAYER_Y.zoneFill;
    fill.renderOrder = RENDER_ORDER.zoneFill;
    fill.visible = baseOpacity > 0;
    fill.userData = { zoneFeature: feature, zoneId: props.id };
    if (!isLA) {
      pickables.push(fill);
    }
    targetParent.add(fill);

    entries.set(props.id, {
      feature,
      line,
      fill,
      baseOpacity,
      baseLineOpacity: line.material.opacity,
      isProposed,
      isLA,
    });
  }

  // Clickable, softly tinted Developer Parcel Zones
  for (const pr of developerParcels || []) {
    if (!pr.pts || pr.pts.length < 3) continue;
    const devKey = pr.developer === 'Tilia & Hopkins' ? 'Tilia Homes' : pr.developer;
    const colHex = DEVELOPER_STYLES[devKey]?.hex || 0x3a6cac;

    // Soft developer-tinted ground fill
    const shape = new THREE.Shape();
    shape.moveTo(pr.pts[0][0], -pr.pts[0][1]);
    for (let i = 1; i < pr.pts.length; i++) {
      shape.lineTo(pr.pts[i][0], -pr.pts[i][1]);
    }
    shape.closePath();
    const fillGeo = new THREE.ShapeGeometry(shape);
    fillGeo.rotateX(-Math.PI / 2);
    const baseFillOp = pr.isProposed ? 0.14 : 0.13;
    const fillMat = new THREE.MeshBasicMaterial({
      color: colHex,
      transparent: true,
      opacity: baseFillOp,
      depthWrite: false,
    });
    const fill = new THREE.Mesh(fillGeo, fillMat);
    fill.position.y = LAYER_Y.parcelFill;
    fill.renderOrder = RENDER_ORDER.parcelFill;
    fill.userData = { parcel: pr, parcelId: pr.id };
    parcelsGroup.add(fill);
    pickables.push(fill);

    // Crisp developer outline
    const linePts = pr.pts.map(([x, z]) => new THREE.Vector3(x, LAYER_Y.parcelLine, z));
    const lineGeo = new THREE.BufferGeometry().setFromPoints(linePts);
    const lineMat = pr.isProposed
      ? new THREE.LineDashedMaterial({
          color: colHex,
          dashSize: 10,
          gapSize: 6,
          transparent: true,
          opacity: 0.90,
          depthWrite: false,
        })
      : new THREE.LineBasicMaterial({
          color: colHex,
          transparent: true,
          opacity: 0.85,
          depthWrite: false,
        });
    const line = new THREE.Line(lineGeo, lineMat);
    if (pr.isProposed) line.computeLineDistances();
    line.renderOrder = RENDER_ORDER.parcelLine;
    parcelsGroup.add(line);

    parcelEntries.set(pr.id, {
      parcel: pr,
      fill,
      line,
      baseFillOp,
      baseLineOp: lineMat.opacity,
    });
  }

  authorityGroup.visible = false;

  let selectedId = null;
  let hoveredId = null;
  let selectedParcelId = null;
  let hoveredParcelId = null;

  function refreshStyles() {
    for (const [id, e] of entries.entries()) {
      if (e.isLA) continue;
      if (id === selectedId) {
        e.fill.material.opacity = e.isProposed ? 0.20 : 0.12;
        e.fill.visible = true;
        e.line.material.opacity = 0.95;
      } else if (hoveredId === id) {
        e.fill.material.opacity = e.isProposed ? 0.14 : 0.07;
        e.fill.visible = true;
        e.line.material.opacity = 0.88;
      } else {
        e.fill.material.opacity = e.baseOpacity;
        e.fill.visible = e.baseOpacity > 0;
        e.line.material.opacity = e.baseLineOpacity;
      }
    }
    for (const [id, e] of parcelEntries.entries()) {
      if (id === selectedParcelId) {
        e.fill.material.opacity = 0.28;
        e.line.material.opacity = 1.0;
      } else if (id === hoveredParcelId) {
        e.fill.material.opacity = 0.22;
        e.line.material.opacity = 0.96;
      } else {
        e.fill.material.opacity = e.baseFillOp;
        e.line.material.opacity = e.baseLineOp;
      }
    }
  }

  return {
    group,
    pickables,
    entries,
    parcelEntries,
    setVisibility({ boundaries = true, proposed = true, parcels = true, authority = false }) {
      villageGroup.visible = boundaries;
      proposedGroup.visible = proposed;
      parcelsGroup.visible = parcels;
      authorityGroup.visible = authority;
    },
    setSelected(id) {
      selectedId = id;
      refreshStyles();
    },
    setHovered(id) {
      if (hoveredId === id) return;
      hoveredId = id;
      refreshStyles();
    },
    setSelectedParcel(id) {
      selectedParcelId = id;
      refreshStyles();
    },
    setHoveredParcel(id) {
      if (hoveredParcelId === id) return;
      hoveredParcelId = id;
      refreshStyles();
    },
  };
}
