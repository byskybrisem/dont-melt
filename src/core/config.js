// DON'T MELT - tuning constants. No DOM or renderer imports in src/core (portable to a native shell).
export const HALF_W = 2.5;            // playable half width of the counter
export const DOOR = 394;              // distance to the freezer door
export const END = 402.5;             // resting place inside the freezer
export const TIME_LIMIT = 60;
export const V0 = 6.2, V1 = 8.7;      // forward speed at start / at the door
export const MODULE_LEN = 24;
export const ZONES = [{ to: 120, id: 'A' }, { to: 264, id: 'B' }, { to: 384, id: 'C' }, { to: 999, id: 'F' }];
// a trailing '-' means mirrored
export const SEQUENCE = ['A1', 'A2', 'A1-', 'A2-', 'A1', 'B1', 'B2', 'B1-', 'B2-', 'B1', 'B2', 'C1', 'C2', 'C1-', 'C2-', 'C1', 'F'];
export const speedAt = d => V0 + (V1 - V0) * Math.min(1, Math.max(0, d / DOOR));
export const iceSize = m => 1.22 * (0.26 + 0.74 * Math.cbrt(Math.max(0, m)));   // visual edge length
export const iceRadius = m => 0.40 * iceSize(m);                                // forgiving collision radius
export const MELT = { base0: 0.0108, base1: 0.0195, pan: 0.115, fire: 0.135, coil: 0.42, steam: 0.62, wave: 0.62, minHit: 0.035 };
export const PICKUP_GAIN = 0.032, NEAR_GAIN = 0.008;
