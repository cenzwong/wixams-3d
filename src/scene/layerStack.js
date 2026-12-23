/**
 * Single source of truth for overlay vertical elevation and transparent renderOrder.
 *
 * Full ground-plane vertical stack (metres, Y-up):
 *   -0.15            Base countryside ground plane
 *    0.02 – 0.05     OSM & developer green spaces (grass, park, wood, pitch)
 *    0.075 – 0.08    Water streams & ponds
 *    0.10 – 0.12     Village / proposed zone tint fills
 *    <= 0.145        Hero plot driveway, garden & walkway pads
 *    0.175 – 0.365   Road kerbs, asphalt & dashed centrelines (incl. minor drives)
 *    0.38 – 0.45     Midland Main Line railway ballast & tracks
 *    0.56 – 0.60     Hover / selection / hero beacon rings
 *    0.75            Source site-plan raster quads (single plane; renderOrder sorted)
 *    0.80            Source site-plan alignment extent frames
 */
export const LAYER_Y = {
  sitePlan: 0.75,
  sitePlanFrame: 0.80,
};

export const RENDER_ORDER = {
  sitePlanBase: 10,
  roadsOnTop: 40,
  sitePlanFrames: 60,
  fadedBuildingsBase: 100,
};
