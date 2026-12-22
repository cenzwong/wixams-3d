import * as THREE from 'three';
import { latLonToScene } from '../data/projection.js';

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
 * Renders source-grounded KML village boundaries, proposed future schemes
 * (with unmistakable dashed lines!), and optional local authority boundary split.
 */
export function buildZoneLayer(zonesGeoJson) {
  const group = new THREE.Group();
  group.name = 'ZoneLayer';

  const villageGroup = new THREE.Group();
  const proposedGroup = new THREE.Group();
  const authorityGroup = new THREE.Group();
  group.add(villageGroup, proposedGroup, authorityGroup);

  const pickables = [];
  const entries = new Map();

  for (const feature of zonesGeoJson?.features || []) {
    const props = feature.properties;
    const ring = feature.geometry?.coordinates?.[0];
    if (!ring || ring.length < 3) continue;

    const pts = ring.map(([lon, lat]) => latLonToScene(lat, lon));
    const cat = props.category;
    const colors = CATEGORY_COLORS[cat] || CATEGORY_COLORS.village;
    const isProposed = Boolean(props.isProposed);
    const isLA = cat === 'local_authority';
    const targetParent = isLA ? authorityGroup : isProposed ? proposedGroup : villageGroup;

    // Perimeter line
    const yLine = isLA ? 1.1 : isProposed ? 0.85 : cat === 'village' ? 0.72 : 0.48;
    const linePts = pts.map((p) => new THREE.Vector3(p.x, yLine, p.z));
    const lineGeo = new THREE.BufferGeometry().setFromPoints(linePts);

    let line;
    if (isProposed || isLA) {
      const lineMat = new THREE.LineDashedMaterial({
        color: colors.line,
        dashSize: isLA ? 30 : 18,
        gapSize: isLA ? 16 : 11,
        transparent: true,
        opacity: isLA ? 0.82 : 0.92,
      });
      line = new THREE.Line(lineGeo, lineMat);
      line.computeLineDistances();
    } else {
      const lineMat = new THREE.LineBasicMaterial({
        color: colors.line,
        transparent: true,
        opacity: cat === 'village' ? 0.72 : 0.35,
      });
      line = new THREE.Line(lineGeo, lineMat);
    }
    targetParent.add(line);

    // Subtle ground fill for proposed areas and hover/selected highlights
    const shape = new THREE.Shape();
    shape.moveTo(pts[0].x, -pts[0].z);
    for (let i = 1; i < pts.length; i++) {
      shape.lineTo(pts[i].x, -pts[i].z);
    }
    shape.closePath();
    const fillGeo = new THREE.ShapeGeometry(shape);
    fillGeo.rotateX(-Math.PI / 2);

    const baseOpacity = isProposed ? 0.14 : 0.0;
    const fillMat = new THREE.MeshBasicMaterial({
      color: colors.fill,
      transparent: true,
      opacity: baseOpacity,
      depthWrite: false,
      polygonOffset: true,
      polygonOffsetFactor: -4,
      polygonOffsetUnits: -4,
    });
    const fill = new THREE.Mesh(fillGeo, fillMat);
    fill.position.y = isProposed ? 0.38 : 0.25;
    fill.userData = { zoneFeature: feature, zoneId: props.id };
    if (!isLA && cat !== 'open_space') {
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

  authorityGroup.visible = false;

  let selectedId = null;
  let hoveredId = null;

  function refreshStyles() {
    for (const [id, e] of entries.entries()) {
      if (e.isLA) continue;
      if (id === selectedId) {
        e.fill.material.opacity = e.isProposed ? 0.28 : 0.15;
        e.line.material.opacity = 1.0;
      } else if (id === hoveredId) {
        e.fill.material.opacity = e.isProposed ? 0.22 : 0.10;
        e.line.material.opacity = 0.95;
      } else {
        e.fill.material.opacity = e.baseOpacity;
        e.line.material.opacity = e.baseLineOpacity;
      }
    }
  }

  return {
    group,
    pickables,
    entries,
    setVisibility({ boundaries = true, proposed = true, authority = false }) {
      villageGroup.visible = boundaries;
      proposedGroup.visible = proposed;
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
  };
}
