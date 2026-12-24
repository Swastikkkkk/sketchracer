// Driver model: follows the racing line and a per-car speed profile with the same car the player has.
import { clamp, lerp } from './noise.js';
export class Driver {
  constructor(car, skill = 1, seed = 0) { this.c = car; this.skill = skill; this.off = 0; this.seed = seed; this.stuck = 0; this.back = 0; this.phase = seed * 7.3; this.st = 0; this.resets = 0; this.new = true; this.retune(); }
  // speed plan for the grip of the day; redone whenever the surface changes
  retune() { const c = this.c, S = c.spec; this.gm = c.gripMul; this.v = this.v0 = c.t.speedProfile(this.skill * this.skill * 1.03 * S.grip * this.gm, S.power, S); }
  think(dt, cars, time) {
    const c = this.c, t = c.t, n = t.n, I = c.input, S = c.spec, sp = Math.max(0, c.vf), L = t.length, R = c.R; if (c.s == null) { t.surface(c.p[0], c.p[2], c.hint, c.o); c.s = c.o.s; c.d = c.o.d; c.lim = c.o.lim; } if (this.gm !== c.gripMul || this.v !== this.v0) this.retune();
    if (this.new) { this.new = false; this.off = clamp(c.d - t.line[c.hint], -9, 9); } I.analog = true; I.hand = 0; const h = c.hint, hw = t.hw[h];
    // ---- recovery: nosed into something -> back out; hopeless -> put back on the road
    const face = R[2] * t.tx[h] + R[8] * t.tz[h];
    if (c.speed < 2 && this.asked > .2) this.stuck += dt; else if (c.speed > 5) this.stuck = 0; if (this.stuck > 1.4 && this.back <= 0 && this.tries !== 1) { this.back = 1.5; this.tries = 1; this.stuck = 0; } if (c.speed > 12) this.tries = 0;
    this.lost = (face < -.1 || Math.abs(c.d) > hw + 9) && c.speed < 14 ? (this.lost || 0) + dt : 0; if (this.stuck > 2.4 || c.flip > 1.5 || this.lost > 4) { this.stuck = this.lost = this.back = this.tries = 0; this.resets++; const near = cars.some((b) => b !== c && Math.abs(b.s - c.s) < 7); c.place(c.s - (near ? 9 : 0), t.line[h], 10); return; }
    if (this.back > 0) { this.back -= dt; this.asked = 0; const side = Math.sign(R[2] * t.tz[h] - R[8] * t.tx[h] || 1); I.throttle = 0; I.brake = .8; I.steer = side * .8; if (c.vf < -6) I.brake = 0; return; }
    // ---- traffic: pass on the roomier side, keep a gap when there is none, leave space alongside
    let want = 0, cap = 99; const li = t.line[h];
    for (const b of cars) { if (b === c || b.s == null) continue; let ds = b.s - c.s; if (ds > L / 2) ds -= L; if (ds < -L / 2) ds += L; const dl = b.d - c.d, ad = Math.abs(dl), cl = c.vf - b.vf, len = c.dim.halfLen + b.dim.halfLen;
      if (ds > len * .85 && ds < len + 5 + Math.max(0, cl) * 1.5 + sp * .22 && ad < 2.8) { const room = hw - 1.25, gl = room - b.d, gr = b.d + room, side = ad > .7 ? -Math.sign(dl) : gl > gr ? 1 : -1, use = (side > 0 ? gl : gr) > 2.35 ? side : -side, tgt = clamp(b.d + use * (cl > 9 ? 3.1 : 2.6), -room, room); if (cl > -2) want = tgt - li; if (ad < 2.3) cap = Math.min(cap, Math.max(0, b.vf) + Math.sqrt(2 * 4 * Math.max(0, ds - len - 1.2))); }
      else if (Math.abs(ds) < len + .6 && ad < 2.9) want = (this.off + li > c.d ? c.d - li : this.off) - Math.sign(dl || 1) * (2.9 - ad) * 1.1; }
    let wait = false; if (Math.abs(c.d) > hw - .4 && sp < this.v[h] * .7) for (const b of cars) if (b !== c && b.vf - sp > 6) { let ds = c.s - b.s; if (ds < 0) ds += L; if (ds > 0 && ds < 8 + (b.vf - sp) * 3) wait = true; } // off the pace at the edge: wait for a gap before rejoining
    // off the grid everyone holds his own lane until the car is rolling, then folds into the line at a few degrees, never across the others' noses
    this.go = Math.min(9, (this.go ?? (sp > 15 ? 9 : 0)) + dt * (sp > 3)); const calm = clamp((this.go - 1.6) / 4, 0, 1), rate = want ? Math.min(4.5, sp * .13) * (.35 + .65 * calm) : Math.min(1.8, sp * .06) * calm; this.off += clamp(clamp(want, -9, 9) - this.off, -dt * rate, dt * rate);
    // ---- steering: pure pursuit on the offset line, plus the slip angle the tyres need at this cornering load
    const look = 4.5 + sp * .30, i = Math.floor((c.s + look) / t.step) % n, room = t.hw[i] - 1.05, launch = clamp(sp / 9, .25, 1), d = wait ? clamp(c.d, -t.bR[i] + 1.6, t.bL[i] - 1.6) : clamp(t.line[i] + this.off + .18 * calm * Math.sin(time * .37 + this.phase), -room, room), tx = t.x[i] + t.tz[i] * d - c.p[0], tz = t.z[i] - t.tx[i] * d - c.p[2], lx = tx * R[0] + tz * R[6], lz = tx * R[2] + tz * R[8], L2 = lx * lx + lz * lz, k = 2 * lx / L2;
    const ay = k * sp * sp, us = (S.tyre.ap[0] - S.tyre.ap[1] + .012) * clamp(ay / (S.grip * 11), -1.2, 1.2), slide = sp > 6 ? Math.atan2(c.vs - c.w[1] * c.dim.rear, sp) : 0, yaw = sp > 6 ? (k * sp - c.w[1]) * .045 : 0, big = clamp(Math.abs(slide) - .07, 0, .5) * Math.sign(slide), need = Math.atan(c.wb * k) + us + yaw + big * .7; let st = clamp(need / c.maxSteer(sp), -1, 1); if (lz < 0) st = Math.sign(lx) || 1; if (this.go < 4 && lz > 0) st = clamp(st, -.22 * launch, .22 * launch); this.st += clamp(st - this.st, -dt * 9, dt * 9); I.steer = this.st;
    // ---- speed: brake for the plan just ahead, squeeze the throttle back in as the wheel comes off lock
    const f = (c.s + sp * .10) / t.step, j = Math.floor(f) % n, u = f - Math.floor(f); let vt = Math.min(lerp(this.v[j], this.v[(j + 1) % n], u), cap); const wide = Math.abs(c.d) - hw; if (wide > .4) vt = Math.min(vt, wide > 3 ? 18 : Math.max(24, vt * .86)); if (face < .5) vt = Math.min(vt, 8); if (Math.abs(slide) > .22) vt = Math.min(vt, sp);
    const e = vt - sp, ahead = this.v[Math.floor((c.s + sp * .6) / t.step) % n] - this.v[j]; let thr = e > 0 ? clamp(.28 + e * .6 + Math.max(0, ahead) * .1, 0, 1) : clamp(.28 + e * .35, 0, 1); const lat = Math.abs(c.latG) / (S.grip * 1.12 * c.gripMul + .3 * sp * sp * S.aero.cla / S.mass * .2); if (S.rwd === 1 || lat > .9) thr *= clamp(1.45 - lat * .75, .3, 1); I.throttle = thr * clamp(1.6 - Math.abs(slide) * 5, .1, 1); I.brake = e < -.6 ? clamp(-(e + .6) * .30, 0, 1) : 0; if (I.brake > 0) I.throttle = 0; this.asked = I.throttle;
  }
}
