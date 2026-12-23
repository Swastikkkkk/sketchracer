// Driver model: follows the racing line and speed profile with the same car physics the player has.
import { clamp, lerp } from './noise.js';
export class Driver {
  constructor(car, skill = 1, seed = 0) { this.c = car; this.skill = skill; this.off = 0; this.offT = 0; this.seed = seed; this.stuck = 0; this.v = car.t.speedProfile(skill * skill * car.spec.grip, car.spec.power); this.phase = seed * 7.3; }
  think(dt, cars, time) {
    const c = this.c, t = c.t, n = t.n, I = c.input, sp = Math.max(0, c.vf); if (c.s == null) { t.surface(c.p[0], c.p[2], c.hint, c.o); c.s = c.o.s; c.d = c.o.d; c.lim = c.o.lim; }
    // traffic: pick a side when closing on someone
    let want = 0, ease = 1; for (const b of cars) { if (b === c) continue; let ds = b.s - c.s; if (ds > t.length / 2) ds -= t.length; if (ds < -t.length / 2) ds += t.length; const dl = b.d - c.d; const cl = c.vf - b.vf;
      if (ds > 0 && ds < 10 + Math.max(0, cl) * 1.7 && Math.abs(dl) < 2.7) { const room = t.hw[c.hint]; const side = b.d > 0 ? -1 : 1; const tgt = clamp(b.d + side * 2.9, -room + 1.2, room - 1.2); want = tgt - t.line[c.hint]; if (ds < 7.5 && Math.abs(dl) < 2.1) ease = Math.min(ease, clamp(1 - (7.5 - ds) * .05 - Math.max(0, cl) * .05, .3, 1)); }
      else if (Math.abs(ds) < 5.2 && Math.abs(dl) < 3.4) want += -Math.sign(dl || 1) * (3.4 - Math.abs(dl)); }
    this.off = lerp(this.off, clamp(want, -9, 9), 1 - Math.exp(-dt * (want ? 2.2 : .8)));
    const look = 5 + sp * .34, i = Math.floor((c.s + look) / t.step) % n, room = t.hw[i] - 1.15, d = clamp(t.line[i] + this.off + .25 * Math.sin(time * .37 + this.phase), -room, room); const tx = t.x[i] + t.tz[i] * d - c.p[0], tz = t.z[i] - t.tx[i] * d - c.p[2]; const R = c.R; const lx = tx * R[0] + tz * R[6], lz = tx * R[2] + tz * R[8], L2 = lx * lx + lz * lz;
    const wb = 2.8, need = Math.atan2(2 * wb * lx, L2) * (1 + sp * sp / 2600); const maxS = Math.min(0.56, 0.115 + wb * 11.5 * c.spec.grip / Math.max(25, sp * sp)); let st = clamp(need / maxS, -1, 1); I.analog = true; I.steer = st;
    const j = Math.floor((c.s + sp * .12 + 2) / t.step) % n; let vt = this.v[j] * ease; if (Math.abs(c.d) > t.hw[c.hint] + .3) vt = Math.min(vt, 30); const e = vt - sp; I.throttle = e > 0 ? clamp(e * .55 + .25, 0, 1) : e > -.5 ? .15 : 0; I.brake = e < -.7 ? clamp(-e * .22, 0, 1) : 0; const la = Math.abs(st) > .9 ? .6 : 1; I.throttle *= la; I.hand = 0;
    if (sp < 2 && I.throttle > .2) this.stuck += dt; else this.stuck = 0; if (this.stuck > 3 || c.flip > 1.5) { this.stuck = 0; c.place(c.s, t.line[c.hint], 12); }
  }
}
