// DON'T MELT - tuning constants. No DOM or renderer imports in src/core (portable to a native shell).
export const HALF_W = 2.5;            // playable half width of the counter
export const MODULE_LEN = 24;         // length of one kitchen module
export const DOOR_IN = 10;            // the freezer door stands this far into the last module
export const REST = 8.5;              // the ice comes to rest this far behind the door
export const KITCHENS = ['A', 'B', 'C', 'D', 'E'];
export const doorAt = n => n * MODULE_LEN + DOOR_IN;       // a course of n kitchen modules plus the freezer
// speed and melting along a course; an endless course approaches its limits instead of reaching them
const ramp = (d, c) => c.door === Infinity ? 1 - Math.exp(-Math.max(0, d) / c.reach) : Math.min(1, Math.max(0, d / c.door));
export const speedAt = (d, c) => c.v0 + (c.v1 - c.v0) * ramp(d, c);
export const meltAt = (d, c) => c.melt0 + (c.melt1 - c.melt0) * ramp(d, c);
export const iceSize = m => 1.22 * (0.26 + 0.74 * Math.cbrt(Math.max(0, m)));   // visual edge length
export const iceRadius = m => 0.40 * iceSize(m);                                // forgiving collision radius
export const HURT = { pan: .115, fire: .135, knife: .13, coil: .42, steam: .62, wave: .62, pour: .60, minHit: .035 };   // solid hazards: per hit; soft ones: per second
export const PICKUP_GAIN = .032, NEAR_GAIN = .008, SHIELD_TIME = 4.2, BOOST_TIME = 1.7, BOOST = 1.38;
// the course of the first prototype: three kitchens, sixty seconds. Daily runs use it.
export const CLASSIC = { v0: 6.2, v1: 8.7, melt0: .0108, melt1: .0195, limit: 60, modules: 16 };
