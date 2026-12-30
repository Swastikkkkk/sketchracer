// Handling help for the player's car. It only edits the controls, so the physics underneath stays the same for everyone.
import { clamp, lerp } from './noise.js';
// pull: how much of the bend the car takes by itself. lock: share of the useful angle a held key reaches. rate: key speed. grip, sc: extra tyre grip and stability. brake: help with braking. hs, bh: extra grip at speed and under braking
export const HANDLING = { easy: { label: 'Easy', pull: .85, lock: .74, rate: .62, cap: .68, grip: 1.15, sc: 1.35, brake: 1, idle: .6, edge: 1, hs: .45, bh: .4 }, sport: { label: 'Sport', pull: .38, lock: .9, rate: .85, cap: .85, grip: 1.05, sc: 1, brake: 0, idle: .3, edge: .5, hs: .25, bh: .25 }, sim: { label: 'Sim', pull: 0, lock: 1, rate: 1, cap: 1, grip: 1, sc: null, brake: 0, edge: 0, hs: 0, bh: 0 } };
const N = {};
export const MOUSE = { ...HANDLING.easy, pull: 1.05, lock: 1, turn: 1.1, pace: .93, brake: 1, idle: 1 };
export class Assist {
  constructor() { this.h = 0; this.r = 0; }
  // I: controls to edit. H: one of HANDLING. V: speed the bend ahead allows, per track sample. key: raw direction from keys or touch
  apply(I, c, H, V, dt, free) {
    const t = c.t, a = Math.max(0, c.vf); c.hs = free ? 0 : H.hs * (t.city ? 1 : .6); c.bh = free ? 0 : H.bh; if (!H.pull && !H.brake) return;
    // Keys are on or off, hands are not: a press answers at once but gently, and only a key held on builds up to the full angle
    if (!I.analog && t.city) { const k = I.key ?? Math.sign(Math.round(I.steer)), m = Math.abs(this.h), up = k * this.h >= 0 && k !== 0, fast = clamp(a / 30, 0, 1), rate = !up ? 4.5 + 2 * (k !== 0) : m < .24 ? 3.6 : lerp(1.6, 1.15, fast) * H.rate / .62; this.h += clamp(k - this.h, -rate * dt, rate * dt); I.steer = this.h * lerp(1, H.cap, fast); }
    else if (!I.analog) { const k = I.steer, up = Math.abs(k) > Math.abs(this.h) && k * this.h >= 0; this.h += clamp(k - this.h, -(up ? 2.7 * H.rate : 7) * dt, (up ? 2.7 * H.rate : 7) * dt); I.steer = this.h * (.55 + .45 * Math.abs(this.h)); }
    let u = I.steer, r = 0; if (I.mouse) H = MOUSE;
    // with the mouse the car heads for the pointer: the further to the side, the tighter the turn, eased off as speed rises
    if (I.mouse && a > 2 && !free) { const g = I.steer; u = clamp(Math.atan2(2 * c.wb * Math.sin(g * MOUSE.turn), 8 + a * .62) * (1 + a * a / 2600) / c.maxSteer(a), -1, 1); }
    if (t.lx && a > 4 && c.s != null && !free) { // aim along the road at the car's own place across it, easing back when it nears the edge
      const L = 7 + a * .62, n = t.n, j = Math.floor(((c.s + L) / t.step) % n + n) % n, hw = t.hw[j], d = clamp(c.d, -hw + 1.6, hw - 1.6) * (Math.abs(c.d) > hw - 1.5 ? .8 : 1), x = t.x[j] + t.tz[j] * d - c.p[0], z = t.z[j] - t.tx[j] * d - c.p[2], R = c.R, lx = x * R[0] + z * R[6], lz = x * R[2] + z * R[8];
      const i = c.hint, dp = c.d + (c.v[0] * t.tz[i] - c.v[2] * t.tx[i]) * .75, over = Math.abs(dp) - hw + 1.5; if (H.edge && over > 0 && u * dp > 0) u *= 1 - H.edge * clamp(over / 1.8, 0, .95); // no steering off the road by holding a key too long
      if (lz > 0) r = clamp(Math.atan2(2 * c.wb * lx, lx * lx + lz * lz) * (1 + a * a / 2600) / c.maxSteer(a), -.9, .9); }
    if (t.city && !free && a > 3 && c.R[4] > .8) { // in the city: settle along the street the car is already following, and round its gentle bends
      const R = c.R, l = Math.hypot(R[2], R[8]) || 1, fx = R[2] / l, fz = R[8] / l, L = 5 + a * .55, n = t.along(c.p[0] + fx * L, c.p[2] + fz * L, fx, fz, N); if (n) { const e = Math.atan2(n.tx * fz - n.tz * fx, n.tx * fx + n.tz * fz), over = n.d - n.side; let w = e; if (over > 0) w += clamp(over * .05, 0, .16) * n.sg; r = clamp((w * .9 / (1 + a * .012) - c.w[1] * .10) * 2 * c.wb / L * (1 + a * a / 2600) / c.maxSteer(a) * 1.6, -.6, .6); } }
    // hands off the wheel the help dies away within a second: the car is driven by the player, not by itself
    if (Math.abs(u) > .05) this.held = 1; else this.held = Math.max(H.idle ?? 1, (this.held ?? 1) - dt * .8); r *= this.held;
    this.r = lerp(this.r, r, Math.min(1, dt * 9)); const agree = u * this.r > 0 ? 1 : .35; // steering against the bend is the driver's call
    I.steer = clamp(u * H.lock + this.r * H.pull * (Math.abs(u) < .05 ? 1 : agree) * (1 - .25 * Math.abs(u)), -1, 1);
    // a key held into a fast corner on full power only pushes the car wide, so the assist lifts, then brushes the brakes, until the front tyres bite again
    if ((!I.analog || I.mouse) && !free && a > 14 && I.hand < .1) { const W = c.wh, f = (Math.abs(W[0].sa) / W[0].ap + Math.abs(W[1].sa) / W[1].ap) / 2, x = clamp((f - .8) * 3, 0, 1) * clamp((Math.abs(u) - .6) * 3, 0, 1) * clamp((a - 14) / 10, 0, 1); this.lift = lerp(this.lift || 0, x, Math.min(1, dt * 8)); I.throttle *= 1 - this.lift * .9; if (t.city) I.brake = Math.max(I.brake, this.lift * .3 * H.pull); } else this.lift = 0;
    if (H.brake && V && a > 12 && !free && I.hand < .1) { const n = t.n, q = (s) => V[Math.floor(((c.s + s) / t.step) % n + n) % n], lim = Math.min(q(a * .12), q(a * .3), q(a * .5)) * (H.pace || .985), o = a / lim - 1; if (o > 0) { I.throttle = Math.min(I.throttle, clamp(1 - o * 14, 0, 1)); I.brake = Math.max(I.brake, clamp((o - .02) * 7, 0, .9)); this.on = o > .03; } else this.on = false; } else this.on = false;
  }
}
