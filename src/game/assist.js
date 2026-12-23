// Handling help for the player's car. It only edits the controls, so the physics underneath stays the same for everyone.
import { clamp, lerp } from './noise.js';
// pull: how much of the bend the car takes by itself. lock: share of the useful angle a held key reaches. rate: key speed. grip, sc: extra tyre grip and stability. brake: help with braking
export const HANDLING = { easy: { label: 'Easy', pull: .85, lock: .74, rate: .62, grip: 1.15, sc: 1.35, brake: 1, edge: 1 }, sport: { label: 'Sport', pull: .38, lock: .9, rate: .85, grip: 1.05, sc: 1, brake: 0, edge: .5 }, sim: { label: 'Sim', pull: 0, lock: 1, rate: 1, grip: 1, sc: null, brake: 0, edge: 0 } };
export class Assist {
  constructor() { this.h = 0; this.r = 0; }
  // I: controls to edit. H: one of HANDLING. V: speed the bend ahead allows, per track sample. key: raw direction from keys or touch
  apply(I, c, H, V, dt, free) {
    const t = c.t, a = Math.max(0, c.vf); if (!H.pull && !H.brake) return;
    if (!I.analog) { const k = I.steer, up = Math.abs(k) > Math.abs(this.h) && k * this.h >= 0; this.h += clamp(k - this.h, -(up ? 2.7 * H.rate : 7) * dt, (up ? 2.7 * H.rate : 7) * dt); I.steer = this.h * (.55 + .45 * Math.abs(this.h)); }
    let u = I.steer, r = 0;
    if (t.lx && a > 4 && c.s != null && !free) { // aim along the road at the car's own place across it, easing back when it nears the edge
      const L = 7 + a * .62, n = t.n, j = Math.floor(((c.s + L) / t.step) % n + n) % n, hw = t.hw[j], d = clamp(c.d, -hw + 1.6, hw - 1.6) * (Math.abs(c.d) > hw - 1.5 ? .8 : 1), x = t.x[j] + t.tz[j] * d - c.p[0], z = t.z[j] - t.tx[j] * d - c.p[2], R = c.R, lx = x * R[0] + z * R[6], lz = x * R[2] + z * R[8];
      const i = c.hint, dp = c.d + (c.v[0] * t.tz[i] - c.v[2] * t.tx[i]) * .75, over = Math.abs(dp) - hw + 1.5; if (H.edge && over > 0 && u * dp > 0) u *= 1 - H.edge * clamp(over / 1.8, 0, .95); // no steering off the road by holding a key too long
      if (lz > 0) r = clamp(Math.atan2(2 * c.wb * lx, lx * lx + lz * lz) * (1 + a * a / 2600) / c.maxSteer(a), -.9, .9); }
    this.r = lerp(this.r, r, Math.min(1, dt * 9)); const agree = u * this.r > 0 ? 1 : .35; // steering against the bend is the driver's call
    I.steer = clamp(u * H.lock + this.r * H.pull * (Math.abs(u) < .05 ? 1 : agree) * (1 - .25 * Math.abs(u)), -1, 1);
    if (H.brake && V && a > 12 && !free && I.hand < .1) { const n = t.n, q = (s) => V[Math.floor(((c.s + s) / t.step) % n + n) % n], lim = Math.min(q(a * .12), q(a * .3), q(a * .5)) * .985, o = a / lim - 1; if (o > 0) { I.throttle = Math.min(I.throttle, clamp(1 - o * 14, 0, 1)); I.brake = Math.max(I.brake, clamp((o - .02) * 7, 0, .9)); this.on = o > .03; } else this.on = false; } else this.on = false;
  }
}
