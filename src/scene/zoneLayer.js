import * as THREE from 'three';
import { latLonToScene } from '../data/projection.js';
import { DEVELOPER_STYLES } from '../data/filters.js';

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
 * developer parcel outlines (toggleable), and optional council boundary split.
 * Noisy internal open_space KML wireframes are suppressed for a cleaner 3D view.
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

  for (const feature of zonesGeoJson?.features || []) {
    const props = feature.properties;
    const cat = props.category;
    // Skip internal open_space / school wireframes to keep the 3D masterplan clean
    if (cat === 'open_space' || cat === 'school') continue;

    const ring = feature.geometry?.coordinates?.[0];
    if (!ring || ring.length < 3) continue;

    const pts = ring.map(([lon, lat]) => latLonToScene(lat, lon));
    const colors = CATEGORY_COLORS[cat] || CATEGORY_COLORS.village;
    const isProposed = Boolean(props.isProposed);
    const isLA = cat === 'local_authority';
    const targetParent = isLA ? authorityGroup : isProposed ? proposedGroup : villageGroup;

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
        opacity: isLA ? 0.82 : 0.78,
      });
      line = new THREE.Line(lineGeo, lineMat);
      line.computeLineDistances();
    } else {
      const lineMat = new THREE.LineBasicMaterial({
        color: colors.line,
        transparent: true,
        opacity: cat === 'village' ? 0.48 : 0.25,
      });
      line = new THREE.Line(lineGeo, lineMat);
    }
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
      polygonOffset: true,
      polygonOffsetFactor: -1,
      polygonOffsetUnits: -1,
    });
    const fill = new THREE.Mesh(fillGeo, fillMat);
    fill.position.y = isProposed ? 0.12 : 0.10;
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

  // Developer parcel outlines (Tilia & Hopkins, Abbey, Taylor Wimpey, Vistry, Bellway, DWH)
  for (const pr of developerParcels || []) {
    if (!pr.pts || pr.pts.length < 3) continue;
    const devKey = pr.developer === 'Tilia & Hopkins' ? 'Tilia Homes' : pr.developer;
    const colHex = DEVELOPER_STYLES[devKey]?.hex || 0x3a6cac;
    const linePts = pr.pts.map(([x, z]) => new THREE.Vector3(x, 0.92, z));
    const lineGeo = new THREE.BufferGeometry().setFromPoints(linePts);
    const lineMat = new THREE.LineDashedMaterial({
      color: colHex,
      dashSize: 10,
      gapSize: 6,
      transparent: true,
      opacity: 0.78,
    });
    const line = new THREE.Line(lineGeo, lineMat);
    line.computeLineDistances();
    parcelsGroup.add(line);
  }

  authorityGroup.visible = false;

  let selectedId = null;
  let hoveredId = null;

  function refreshStyles() {
    for (const [id, e] of entries.entries()) {
      if (e.isLA) continue;
      if (id === selectedId) {
        e.fill.material.opacity = e.isProposed ? 0.20 : 0.12;
        e.line.material.opacity = 0.95;
      } else if (hoveredId === id) {
        e.fill.material.opacity = e.isProposed ? 0.14 : 0.07;
        e.line.material.opacity = 0.88;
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
  };
}
