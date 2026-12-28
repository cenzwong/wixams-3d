import * as THREE from 'three';
import {latLonToScene} from '../data/projection.js';

export const CAMERA_PRESETS = {
  town: {
    label: 'Town View',
    target: [-260, 0, -40],
    offset: [160, 1420, 1520],
  },
  'v1-lakeview': {
    label: 'Lakeview (V1)',
    target: [680, 0, -640],
    offset: [260, 480, 520],
  },
  'v2-willow-grove': {
    label: 'Willow Grove (V2)',
    target: [-120, 0, 80],
    offset: [230, 580, 640],
  },
  'willow-grove-31': {
    label: 'Parcel 3.1 (Barratt)',
    target: [-175, 0, 355],
    offset: [130, 195, 225],
  },
  'plot-476': {
    label: 'Plot 476 · Norbury',
    target: [-135.9, 0, 343.6],
    offset: [56, 44, 34],
  },
  'v3-cromwell-place': {
    label: 'Cromwell Place (V3)',
    target: [-430, 0, -140],
    offset: [-260, 560, 620],
  },
  'greenway-view': {
    label: 'Greenway View',
    target: [-590, 0, 175],
    offset: [-200, 320, 360],
  },
  'tilia-greenway-view': {
    label: 'Greenway View (Tilia Homes)',
    target: [-585, 0, 130],
    offset: [-140, 260, 300],
  },
  'hopkins-greenway-view': {
    label: 'Greenway View (Hopkins Homes)',
    target: [-615, 0, 245],
    offset: [-180, 260, 300],
  },
  'royal-gardens': {
    label: 'Royal Gardens (Abbey Homes)',
    target: [-480, 0, -325],
    offset: [-160, 260, 290],
  },
  'parcel-32': {
    label: 'Parcel 3.2 (Vistry / Amplius)',
    target: [-430, 0, -540],
    offset: [-160, 220, 260],
  },
  'cromwell-place-tw': {
    label: 'Cromwell Place (Taylor Wimpey)',
    target: [-285, 0, -455],
    offset: [170, 300, 340],
  },
  'brook-meadows': {
    label: 'Brook Meadows (Bellway)',
    target: [-935, 0, -15],
    offset: [-190, 250, 290],
  },
  'v4-harrowden-green': {
    label: 'Harrowden Green (V4)',
    target: [-820, 0, 140],
    offset: [-320, 460, 500],
  },
  'town-centre': {
    label: 'Town Centre (Proposed)',
    target: [-310, 0, -50],
    offset: [120, 260, 290],
  },
  'station-quarter': {
    label: 'Station Quarter (2030)',
    target: [-890, 0, -305],
    offset: [-210, 310, 340],
  },
  'wider-proposals': {
    label: 'Wider Proposals',
    target: [-150, 0, 960],
    offset: [120, 760, 980],
  },
};

/**
 * Smooth cubic-eased camera flight controller supporting both 3D Perspective
 * and 2D Orthographic top-down camera modes.
 */
// Extent fits must allow for portrait viewports as well as landscape.
export function extentViewScale(aspect) {
  return Number.isFinite(aspect) && aspect > 0 ? Math.max(1, 1 / aspect) : 1;
}

export function zoneExtent(feature) {
  const geometry = feature?.geometry;
  const polygons = geometry?.type === 'Polygon' ? [geometry.coordinates] :
    geometry?.type === 'MultiPolygon' ? geometry.coordinates : [];
  const points = polygons.flatMap(polygon => polygon[0] || [])
    .filter(([lon,lat]) => Number.isFinite(lon) && Number.isFinite(lat))
    .map(([lon,lat]) => latLonToScene(lat,lon));
  if (!points.length) return null;
  const xs=points.map(p=>p.x), zs=points.map(p=>p.z);
  const left=Math.min(...xs), right=Math.max(...xs), top=Math.min(...zs), bottom=Math.max(...zs);
  return {center:[(left+right)/2,(top+bottom)/2],spanM:Math.max(right-left,bottom-top)*1.45};
}

export function createCameraRig(engine) {
  const { controls, perspCamera, orthoCamera } = engine;
  let anim = null;

  function flyTo({ target, offset, duration = 0.85, orthoHalfH = null }) {
    const startTarget = controls.target.clone();
    const endTarget = new THREE.Vector3(target[0], 0, target[2] ?? target[1]);

    if (engine.getCameraMode() === '2d') {
      const fovTan = Math.tan(THREE.MathUtils.degToRad(perspCamera.fov * 0.5));
      const offsetVec = new THREE.Vector3(offset[0], offset[1], offset[2]);
      const targetHalfH = orthoHalfH != null
        ? orthoHalfH
        : Math.max(28, Math.min(1700, offsetVec.length() * fovTan * 0.92));
      const curHalfH = (orthoCamera.top - orthoCamera.bottom) * 0.5;
      const endZoom = Math.max(controls.minZoom || 0.25, Math.min(controls.maxZoom || 18, curHalfH / targetHalfH));
      anim = {
        mode: '2d',
        startTarget,
        endTarget,
        startZoom: orthoCamera.zoom,
        endZoom,
        elapsed: 0,
        duration,
      };
      return;
    }

    const startPos = perspCamera.position.clone();
    const endPos = endTarget.clone().add(new THREE.Vector3(offset[0], offset[1], offset[2]));
    anim = {
      mode: '3d',
      startTarget,
      startPos,
      endTarget,
      endPos,
      elapsed: 0,
      duration,
    };
  }

  function flyToPreset(presetId, duration = 0.9) {
    const p = CAMERA_PRESETS[presetId] || CAMERA_PRESETS.town;
    flyTo({ target: p.target, offset: p.offset, duration });
    return p;
  }

  function focusPlot(plot, { distance = 68, close = false } = {}) {
    const rad = ((plot.orientationDeg ?? 107) * Math.PI) / 180;
    const fx = Math.sin(rad);
    const fz = -Math.cos(rad);
    const d = close ? 46 : distance;
    const elev = close ? 36 : 52;
    flyTo({
      target: [plot.x, 0, plot.z],
      offset: [fx * d + 16, elev, fz * d + 14],
      orthoHalfH: close ? 36 : 55,
      duration: 0.78,
    });
  }

  function focusZone(feature) {
    const extent = zoneExtent(feature);
    if (extent) focusExtent(extent);
    else if (CAMERA_PRESETS[feature?.properties?.id]) flyToPreset(feature.properties.id);
  }

  function focusExtent({ center, spanM }, duration = 0.8) {
    const span = Math.max(120, Math.min(3400, spanM || 400));
    const fitted = span * extentViewScale(perspCamera.aspect);
    flyTo({
      target: [center[0], 0, center[1]],
      offset: [fitted * 0.16, fitted * 1.15, fitted * 0.72],
      orthoHalfH: fitted * 0.62,
      duration,
    });
  }

  function alignNorth() {
    if (engine.getCameraMode() === '2d') {
      orthoCamera.up.set(0, 0, -1);
      orthoCamera.lookAt(controls.target.x, 0, controls.target.z);
      return;
    }
    const dist = perspCamera.position.distanceTo(controls.target);
    const polar = controls.getPolarAngle();
    const sinP = Math.sin(polar);
    const cosP = Math.cos(polar);
    flyTo({
      target: [controls.target.x, 0, controls.target.z],
      offset: [0, dist * cosP, dist * sinP],
      duration: 0.55,
    });
  }

  function cancel() {
    anim = null;
  }

  function tick(dt) {
    if (!anim) return false;
    anim.elapsed += dt;
    const t = Math.min(1, anim.elapsed / anim.duration);
    const e = 1 - Math.pow(1 - t, 3);
    controls.target.lerpVectors(anim.startTarget, anim.endTarget, e);
    if (anim.mode === '2d') {
      orthoCamera.position.x = controls.target.x;
      orthoCamera.position.z = controls.target.z;
      orthoCamera.zoom = anim.startZoom + (anim.endZoom - anim.startZoom) * e;
      orthoCamera.updateProjectionMatrix();
    } else {
      perspCamera.position.lerpVectors(anim.startPos, anim.endPos, e);
    }
    if (t >= 1) anim = null;
    return true;
  }

  function getCompassDegrees() {
    if (engine.getCameraMode() === '2d') return 0;
    const dx = perspCamera.position.x - controls.target.x;
    const dz = perspCamera.position.z - controls.target.z;
    const az = Math.atan2(dx, dz);
    return (-az * 180) / Math.PI;
  }

  return {
    flyTo,
    flyToPreset,
    focusPlot,
    focusZone,
    focusExtent,
    alignNorth,
    cancel,
    tick,
    getCompassDegrees,
  };
}
