import * as THREE from 'three';

export const CAMERA_PRESETS = {
  town: {
    label: 'Town View',
    target: [-170, 0, 20],
    offset: [210, 1280, 1460],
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
    target: [-135.9, 0, 348.1],
    offset: [56, 44, 34],
  },
  'v3-cromwell-place': {
    label: 'Cromwell Place (V3)',
    target: [-410, 0, -20],
    offset: [-260, 480, 540],
  },
  'v4-harrowden-green': {
    label: 'Harrowden Green (V4)',
    target: [-760, 0, 210],
    offset: [-320, 420, 460],
  },
  'town-centre': {
    label: 'Town Centre (Proposed)',
    target: [-325, 0, -25],
    offset: [140, 290, 320],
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
 * Smooth cubic-eased camera flight controller + North-alignment & compass azimuth.
 */
export function createCameraRig(camera, controls) {
  let anim = null;

  function flyTo({ target, offset, duration = 0.85 }) {
    const startTarget = controls.target.clone();
    const startPos = camera.position.clone();
    const endTarget = new THREE.Vector3(target[0], 0, target[2] ?? target[1]);
    const endPos = endTarget.clone().add(new THREE.Vector3(offset[0], offset[1], offset[2]));

    anim = {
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
      duration: 0.78,
    });
  }

  function focusZone(feature) {
    const [cx, cz] = feature.properties?.centroidXZ || [0, 0];
    const preset = CAMERA_PRESETS[feature.properties?.id];
    if (preset) {
      flyToPreset(feature.properties.id);
      return;
    }
    const ring = feature.geometry?.coordinates?.[0] || [];
    const span = Math.max(220, Math.min(900, ring.length * 10 + 180));
    flyTo({
      target: [cx, 0, cz],
      offset: [span * 0.35, span * 0.72, span * 0.82],
      duration: 0.85,
    });
  }

  function alignNorth() {
    const dist = camera.position.distanceTo(controls.target);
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
    // Ease out cubic
    const e = 1 - Math.pow(1 - t, 3);
    controls.target.lerpVectors(anim.startTarget, anim.endTarget, e);
    camera.position.lerpVectors(anim.startPos, anim.endPos, e);
    if (t >= 1) anim = null;
    return true;
  }

  /**
   * Returns clockwise rotation angle in degrees to point the compass needle North (-Z).
   */
  function getCompassDegrees() {
    const dx = camera.position.x - controls.target.x;
    const dz = camera.position.z - controls.target.z;
    const az = Math.atan2(dx, dz); // 0 when camera is South looking North
    return (-az * 180) / Math.PI;
  }

  return {
    flyTo,
    flyToPreset,
    focusPlot,
    focusZone,
    alignNorth,
    cancel,
    tick,
    getCompassDegrees,
  };
}
