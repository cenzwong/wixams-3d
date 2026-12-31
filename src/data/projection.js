// Shared local metre projection (must match scripts/build_data.py exactly)
export const ORIGIN_LAT = 52.08530;
export const ORIGIN_LON = -0.47180;
export const METRES_PER_DEG_LAT = 111268.0;
export const METRES_PER_DEG_LON = 111319.5 * Math.cos((ORIGIN_LAT * Math.PI) / 180);

/**
 * Convert WGS84 latitude/longitude into local Three.js metre coordinates.
 * +X = East, +Y = Up, -Z = North, +Z = South
 */
export function latLonToScene(lat, lon) {
  return {
    x: (lon - ORIGIN_LON) * METRES_PER_DEG_LON,
    z: -(lat - ORIGIN_LAT) * METRES_PER_DEG_LAT,
  };
}

/**
 * Convert local Three.js metre coordinates back to WGS84 latitude/longitude.
 */
export function sceneToLatLon(x, z) {
  return {
    lat: ORIGIN_LAT - z / METRES_PER_DEG_LAT,
    lon: ORIGIN_LON + x / METRES_PER_DEG_LON,
  };
}

export function formatCoords(lat, lon, decimals = 5) {
  const ns = lat >= 0 ? 'N' : 'S';
  const ew = lon >= 0 ? 'E' : 'W';
  return `${Math.abs(lat).toFixed(decimals)}°${ns}, ${Math.abs(lon).toFixed(decimals)}°${ew}`;
}
