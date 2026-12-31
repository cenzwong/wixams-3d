/**
 * Single source of truth for Wixams Future Build-out vertical elevation and
 * strict painter's-order `renderOrder` stack.
 *
 * Opaque flat ground layers sit at y = 0.0 with depthTest: false, depthWrite: false
 * so coplanar road kerbs, junctions, disc caps, greens, and water NEVER Z-fight
 * or flicker at any camera distance or angle.
 *
 * Transparent overlays (zone/parcel tints, outlines, rings, site-plan rasters)
 * draw strictly after opaque 3D buildings with depthTest: true, depthWrite: false.
 */
export const LAYER_Y = {
  ground: 0.0,
  zoneFill: 0.18,
  parcelFill: 0.22,
  zoneLine: 0.35,
  parcelLine: 0.40,
  rings: 0.48,
  sitePlan: 0.60,
  sitePlanFrame: 0.66,
};

export const RENDER_ORDER = {
  skyDome: -10,
  ground: 0,
  greenGrass: 1,
  greenPark: 2,
  greenWood: 3,
  greenPitch: 4,
  sitePublicGreen: 4.5,
  waterLine: 5,
  waterPoly: 6,
  sitePondBank: 6.2,
  sitePond: 6.5,
  siteGarden: 7,
  sitePatio: 8,
  sitePlayPad: 8.5,
  siteFootpath: 9,
  siteDriveway: 10,
  heroPads: 11,
  roadKerbs: 12,
  roadAsphaltBase: 13,
  roadClass: {
    path: 13,
    service_minor: 14,
    service: 15,
    construction: 16,
    planned_residential: 17,
    residential: 18,
    planned_primary: 19,
    tertiary: 20,
    secondary: 21,
    primary: 22,
    trunk: 23,
  },
  roadDash: 24,
  railBallast: 25,
  railTrack: 26,
  gardenStructures: 29.5,
  buildings: 30,
  zoneFill: 40,
  parcelFill: 42,
  zoneLine: 45,
  parcelLine: 46,
  rings: 48,
  sitePlanBase: 50,
  roadsOnTop: 65,
  sitePlanFrames: 75,
  fadedBuildingsBase: 100,
};
