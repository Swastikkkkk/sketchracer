// The nitro bottle. No three.js in here: the server opens it too when it drives a daily lap again
import { clamp } from './noise.js';
export const BURN = 4.2, FILL = 40; // seconds to empty it, and to fill it by driving
// one bottle per car. want: the button. Returns true on the frame it lights
export function bottle(e, want, dt) {
  const c = e.car, N = e.nos ||= { tank: 1, on: false, pop: 0, big: 0, dry: false }; if (!want) N.dry = false; const ok = want && !N.dry && c.gear > 0 && c.throttle + (c.shiftT > 0 ? 1 : 0) > .05 && c.brakeIn < .3 && N.tank > (N.on ? 0 : .06), lit = ok && !N.on; N.on = ok;
  if (ok) { N.tank = Math.max(0, N.tank - dt / BURN); if (!N.tank) N.dry = true; } else if (c.speed > 5) N.tank = Math.min(1, N.tank + dt / FILL * ((c.slipMax || 0) > .5 && c.speed > 10 ? 2 : 1));
  c.nos = clamp((c.nos || 0) + (ok ? dt * 9 : -dt * 6), 0, 1); return lit;
}
