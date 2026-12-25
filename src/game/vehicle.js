// Car model, fixed 240 Hz step. +z is forward, +x is the driver's left, y up; SI units throughout.
//  body      6-DOF rigid body, inertia from wheelbase split, height and layout
//  corners   sprung strut + unsprung hub on a tyre spring, anti-roll bars, bump stops, roll-centre and anti-dive links
//  tyres     Magic Formula on carcass deflection (relaxation length), so grip builds over distance and a parked car holds still
//  driveline engine with inertia, turbo, clutch, gears, centre and axle differentials; wheel speeds solved implicitly
//  aids      ABS, traction and stability control act only through brakes, throttle and a little steering
import * as DM from './dm.js';
import { clamp, lerp, smooth } from './noise.js'; import { CARS } from './cars.js';

export const DT = 1 / 240;
const hyp = (x, y, z = 0) => Math.sqrt(x * x + y * y + z * z);
const G = 9.81, RHO = 1.2, RAD = 9.5493, KT = 270000, CT = 350, MU = 42, SMAX = 4; // tyre spring N/m and damping, hub mass kg, largest stored slip (in peaks)
// friction multiplier, extra rolling resistance and slip stretch per surface: road, kerb, grass, gravel
const SMU = [1, .95, .64, .64], SRR = [.012, .016, .036, .07], SPK = [1, 1.05, 1.7, 2.2];
const table = (rows, end, n = 128) => { const a = new Float64Array(n + 2); for (let i = 0; i < n + 2; i++) { const r = i / n * end; let j = 1; while (j < rows.length - 1 && rows[j][0] < r) j++; const p = rows[j - 1], q = rows[j]; a[i] = lerp(p[1], q[1], clamp((r - p[0]) / (q[0] - p[0]), 0, 1)); } return a; };
// normalised tyre curve f(rho) / rho with f(1) = 1
const NC = 256, magic = (C) => { const B = DM.tan(Math.PI / 2 / C), a = new Float64Array(NC + 2); for (let i = 0; i < NC + 2; i++) { const r = Math.max(1e-4, i / NC * SMAX); a[i] = DM.sin(C * DM.atan(B * r)) / r; } return a; };
const O = {}, U = {}; // scratch surface queries

export class Vehicle {
  constructor(track, car = CARS[0]) {
    this.t = track; this.def = car; const S = this.spec = car.spec, D = this.dim = car.dim; const m = S.mass, wb = this.wb = D.front + D.rear;
    this.p = [0, 0, 0]; this.q = [0, 0, 0, 1]; this.v = [0, 0, 0]; this.w = [0, 0, 0]; this.R = new Float64Array(9); this.o = {}; this.pp = [0, 0, 0]; this.pq = [0, 0, 0, 1];
    this.restY = S.cg; // height of the origin above flat ground at rest
    // per corner: Fz0 static load N, k spring N/m, comp0 static compression m (hub sits exactly at wheel radius there), d0 static tyre squash m
    this.wh = [0, 1, 2, 3].map((i) => { const f = i < 2, x = f ? D.track : D.trackR ?? D.track, Fz0 = m * G / 2 * (f ? D.rear : D.front) / wb, wn = 2 * Math.PI * S.susp.hz[f ? 0 : 1], k = Fz0 / G * wn * wn, comp0 = Fz0 / k; return { x: (i % 2 ? -1 : 1) * x, z: f ? D.front : -D.rear, R: f ? D.radius : D.radiusR ?? D.radius, Fz0, k, cB: 2 * S.susp.bump * Fz0 / G * wn, cR: 2 * S.susp.reb * Fz0 / G * wn, comp0, d0: Fz0 / KT, share: (f ? 1 - S.rwd : S.rwd) / 2, mu0: S.tyre.mu[f ? 0 : 1], ap: S.tyre.ap[f ? 0 : 1], inertia: f ? 1.35 : 1.6,
      om: 0, comp: comp0, cv: 0, ang: 0, steer: 0, slip: 0, sr: 0, sa: 0, Fz: Fz0, type: 0, ground: true, gy: 0, hint: 0, load: Fz0, d: 0, uk: 0, ut: 0, fl: 0, ft: 0, bp: 1, T: S.tyre.opt - 12, bT: 150, wear: 0, gh: 0, pcv: comp0, pang: 0, pst: 0, vl: 0, vt: 0, ff: 0, D: 1, b: 0, brk: 0, esc: 0, dx: 0, dy: 0, dz: 0, sx: 0, sy: 0, sz: 0, nx: 0, ny: 1, nz: 0, cx: 0, cy: 0, cz: 0, up: 0, fk: 0, kp: .1, tp: .1 }; });
    this.Iy = m * D.front * D.rear * S.yawK; this.Ix = this.Iy * .94; this.Iz = m * (D.track * D.track * .42 + D.height * D.height * .05);
    this.TQ = table(S.eng.tq, S.eng.red * 1.1); this.tqK = 128 / (S.eng.red * 1.1); this.f = magic(S.tyre.C); this.peak = Math.max(...S.eng.tq.map((a) => a[1])); this.redline = S.eng.red; this.idle = S.eng.idle; this.top = S.gears.length;
    this.auto = true; this.abs = true; this.tc = 1; this.sc = 1; this.gripMul = 1; this.hs = this.bh = 0; this.gX = 1; /* driver help: extra grip that comes in with speed, and with the brake pedal */ this.powerMul = 1; this.wear = true;  this.hint = 0; this.ghost = false;
    this.input = { throttle: 0, brake: 0, steer: 0, hand: 0, up: false, down: false }; this.clear(); this.rot();
  }
  clear() { this.steer = 0; this.gear = 1; this.rpm = this.idle; this.shiftT = 0; this.sinceS = 9; this.lastS = 0; this.throttle = 0; this.brakeIn = 0; this.thrS = 0; this.brkS = 0; this.tcf = 1; this.tcx = 1; this.boost = 0; this.locked = false; this.speed = this.vf = this.vs = 0; this.off = 0; this.bump = 0; this.hit = 0; this.scrape = 0; this.cut = 0; this.flip = 0; this.revT = 0; this.wake = this.wkT = 0; this.aeroA = 0; this.nos = 0; this.grounded = 4; this.slipMax = 0; this.absOn = this.escOn = this.tcOn = false; this.latG = this.lonG = 0; this.bad = 0; }
  // put the car on the road at distance s, offset d, rolling at `speed`
  place(s, d, speed = 0) {
    const t = this.t, o = t.pos(s, d), W = this.wh, h = DM.atan2(o.tx, o.tz), pitch = -DM.atan(t.at(t.grade, o)), roll = DM.atan(t.at(t.bank, o)); this.clear(); this.p[0] = o.x; this.p[1] = o.y + this.restY + .004; this.p[2] = o.z;
    const cy = DM.cos(h / 2), sy = DM.sin(h / 2), cp = DM.cos(pitch / 2), sp = DM.sin(pitch / 2), cr = DM.cos(roll / 2), sr = DM.sin(roll / 2), ax = cy * sp, ay = sy * cp, az = -sy * sp, aw = cy * cp; this.q[0] = ax * cr + ay * sr; this.q[1] = ay * cr - ax * sr; this.q[2] = az * cr + aw * sr; this.q[3] = aw * cr - az * sr; this.rot();
    const R = this.R; for (let i = 0; i < 3; i++) { this.v[i] = R[i * 3 + 2] * speed; this.w[i] = 0; } this.hint = o.i; this.s = ((s % t.length) + t.length) % t.length; this.d = d; this.edge = Math.abs(d) - t.hw[o.i]; this.lim = d > 0 ? t.bL[o.i] : t.bR[o.i]; this.vf = this.speed = speed;
    for (const w of W) { w.om = speed / w.R; w.hint = o.i; w.comp = w.pcv = w.comp0; w.cv = w.uk = w.ut = w.fl = w.ft = w.slip = w.sr = w.sa = w.steer = w.esc = 0; w.bp = 1; w.Fz = w.load = w.Fz0; w.ground = true; const x = this.p[0] + R[0] * w.x + R[2] * w.z, z = this.p[2] + R[6] * w.x + R[8] * w.z; t.surface(x, z, w.hint, O); w.hint = O.hint; w.gh = w.gy = O.h; w.type = O.type; w.T = Math.max(w.T, this.spec.tyre.opt - 12); }
    if (speed > 8) { this.gear = this.top; for (let g = 1; g <= this.top; g++) if (this.rpmFor(g) < this.redline * .86) { this.gear = g; break; } this.rpm = clamp(this.rpmFor(this.gear), this.idle, this.redline); this.locked = true; } this.save();
  }
  ratio(g) { return (g < 0 ? -this.spec.rev : this.spec.gears[Math.max(1, g) - 1]) * this.spec.final; }
  rpmFor(g) { return Math.abs(this.vf) / this.wh[2].R * Math.abs(this.ratio(g)) * RAD; }
  rot() { const q = this.q, x = q[0], y = q[1], z = q[2], w = q[3], R = this.R; R[0] = 1 - 2 * (y * y + z * z); R[1] = 2 * (x * y - z * w); R[2] = 2 * (x * z + y * w); R[3] = 2 * (x * y + z * w); R[4] = 1 - 2 * (x * x + z * z); R[5] = 2 * (y * z - x * w); R[6] = 2 * (x * z - y * w); R[7] = 2 * (y * z + x * w); R[8] = 1 - 2 * (x * x + y * y); }
  save() { const { p, q, pp, pq, wh } = this; pp[0] = p[0]; pp[1] = p[1]; pp[2] = p[2]; pq[0] = q[0]; pq[1] = q[1]; pq[2] = q[2]; pq[3] = q[3]; for (let i = 0; i < 4; i++) { const w = wh[i]; w.pcv = w.comp; w.pang = w.ang; w.pst = w.steer; } }
  shift(d) { const g = this.gear < 0 && d > 0 ? 1 : this.gear + d < 1 ? -1 : Math.min(this.top, this.gear + d); if (g === this.gear || this.shiftT > 0) return; if (g < 0 && this.vf > 2.5) return; if (g > 0 && this.gear < 0 && this.vf < -2.5) return; if (d < 0 && g > 0 && this.rpmFor(g) > this.redline * 1.02) return; this.gear = g; this.shiftT = this.spec.shift * (d > 0 ? 1 : 1.2); this.sinceS = 0; this.lastS = d; this.shifted = d; this.locked = false; }
  // largest useful road-wheel angle at speed v: tyre peak plus what the corner itself needs
  maxSteer(v) { const S = this.spec; return Math.min(S.lock, S.tyre.ap[0] * 1.1 + this.wb * (S.grip * 11 * this.gripMul * this.gX + v * v * S.aero.cla * .5 / S.mass) / Math.max(18, v * v)); }
  steerWant(I, maxS) { return I.steer * maxS; }

  step(dt = DT) {
    const { p, v, w, R, spec: S, input: I, t, wh } = this, m = S.mass, E = S.eng;
    const lx = R[0], ly = R[3], lz = R[6], ux = R[1], uy = R[4], uz = R[7], fx = R[2], fy = R[5], fz = R[8];
    const vf = this.vf = v[0] * fx + v[1] * fy + v[2] * fz, vs = this.vs = v[0] * lx + v[1] * ly + v[2] * lz, sp = this.speed = hyp(v[0], v[1], v[2]), a = Math.abs(vf), wy = w[0] * ux + w[1] * uy + w[2] * uz;
    this.latG += (vf * wy / G - this.latG) * dt * 12;
    // ---- steering: demand is a share of the useful angle; past the rear tyres' peak the wheels are helped into the slide
    const maxS = this.maxSteer(a); let tgt = I.steer * maxS; const slideR = a > 5 && vf > 0 ? DM.atan2(vs - wy * this.dim.rear, a) : 0, dz = wh[2].ap * .75, over = slideR > dz ? slideR - dz : slideR < -dz ? slideR + dz : 0, help = I.analog ? .85 * this.sc : lerp(.62, .9, this.sc); 
    // hands: a yaw rate beyond what the tyres can sustain is met with less lock, as a driver's hands would
    const ySus = a > 6 && vf > 0 ? S.grip * 11 * this.gripMul * this.gX / a : 9, yEx = Math.abs(wy) > ySus ? wy - Math.sign(wy) * ySus : 0; tgt -= yEx * .1 * (I.analog ? this.sc : 1); tgt = clamp(tgt + over * help, -S.lock, S.lock);
    const rate = (I.analog ? 5.6 : 3.2) / (1 + a * .010) + Math.abs(over) * 6 * help; this.steer += clamp(tgt - this.steer, -rate * dt, rate * dt);
    // ---- pedals: keys are squeezed on, analog goes straight through
    let it = clamp(I.throttle, 0, 1), ib = clamp(I.brake, 0, 1), rev = this.gear < 0; const hand = clamp(I.hand || 0, 0, 1);
    if (this.auto) { // reverse engages after a short hold at standstill, and leaves again only once nearly stopped
      if (!rev) { if (vf < .8 && sp < 2.5 && ib > .1 && it < .1) { if ((this.revT += dt) > .3) { this.gear = -1; rev = true; this.locked = false; this.thrS = 0; } } else this.revT = 0; } else if (vf > -1.2 && (it > .1 || (ib < .05 && sp < .4))) { this.gear = 1; rev = false; this.locked = false; this.revT = 0; this.thrS = 0; }
      if (rev) { const x = it; it = ib; ib = x; } }
    if (I.analog) { this.thrS = it; this.brkS = ib; } else { this.thrS += clamp(it - this.thrS, -14 * dt, 4.6 * dt); this.brkS += clamp(ib - this.brkS, -16 * dt, 6.5 * dt); }
    let thr = this.thrS * (rev ? clamp((15 + vf) / 4, 0, 1) : 1); const brk = this.brkS, gX = this.gX = (1 + this.hs * smooth(10, 45, a)) * (1 + this.bh * brk);
    // ---- automatic gearbox
    this.sinceS += dt; if (this.shiftT > 0) this.shiftT -= dt;
    else if (this.auto && !rev) { const g = this.gear, rd = E.red, road = this.rpmFor(g), lat = Math.abs(this.latG), up = rd * lerp(.5, .982, thr * Math.sqrt(thr)), hold = this.lastS < 0 ? .7 : .25;
      if (g < this.top && this.rpm > up && brk < .1 && this.grounded > 1 && ((road > up * .86 && this.sinceS > hold && (lat < .5 || thr > .85 || this.rpm > rd * .97)) || (this.rpm > rd * .97 && road > rd * .7))) this.shift(1);
      else if (g > 1 && this.sinceS > .12) { const lo = this.rpmFor(g - 1); if (brk > .25 ? lo < rd * .88 : lo < rd * lerp(.3, .8, thr * thr) && this.sinceS > .45 && (lat < .55 || road < rd * .45) && (Math.abs(slideR) < .2 || this.rpm < rd * .4)) this.shift(-1); } }
    // ---- engine torque
    const gr = this.ratio(rev ? -1 : this.gear), ag = Math.abs(gr), sg = Math.sign(gr); let we = this.rpm / RAD; const wIdle = E.idle / RAD; let wg = 0, cap = 0, capF = 0, capR = 0, ex = 0, exL = 0; const kp0 = S.tyre.kp, keyK = lerp(.07, .15, Math.min(1, this.sc * 2.2)), looseK = smooth(.10, .3, Math.abs(slideR));
    for (let i = 0; i < 4; i++) { const W = wh[i]; wg += W.share * W.om; if (W.share > 0) { const lim = W.fk, res = Math.sqrt(Math.max(.08, 1 - DM.sq(Math.min(1, Math.abs(W.ft) / (lim + 1))))); if (i < 2) capF += lim * res; else capR += lim * res; const ds = (W.om * W.R - W.vl) * sg; ex = Math.max(ex, ds / Math.max(1, W.kp * Math.abs(W.vl) * Math.max(.35, res))); exL = Math.max(exL, ds / lerp(Math.max(1.2, keyK * Math.abs(W.vl)), Math.max(4, .34 * Math.abs(W.vl)), looseK)); } } wg *= gr; cap = S.rwd < 1 ? Math.min(capR / S.rwd, capF / (1 - S.rwd)) : capR;
    const ti = Math.min(127.99, Math.max(0, this.rpm) * this.tqK), tj = ti | 0; let Tq = (this.TQ[tj] + (this.TQ[tj + 1] - this.TQ[tj]) * (ti - tj)) * this.powerMul;
    if (E.turbo) { const want = thr * smooth(.12, .42, this.rpm / E.red) * (this.shiftT > 0 ? .8 : 1); this.boost += (want - this.boost) * dt / (want > this.boost ? E.spool * lerp(1.5, .6, this.rpm / E.red) : .16); Tq *= 1 - E.turbo + E.turbo * Math.min(1, this.boost / Math.max(.15, thr)); } else if (E.blower) this.boost = thr * this.rpm / E.red;
    let tcN = 1e9; // traction control: torque model for what the driven tyres can take, trimmed by measured slip
    if (this.tc && this.grounded > 1) { this.tcx = clamp(this.tcx + dt * (ex > 1 ? -Math.min(6, (ex - 1) * 5) : (1 - ex) * 1.6), .35, 1.3); tcN = this.tcx * cap * wh[2].R / (ag * S.eff); const lim = clamp(tcN / Math.max(60, Tq), .04, 1) * (this.escOn ? .55 : 1); this.tcf = lerp(1, Math.min(1, lim / Math.max(.05, thr)), Math.min(1, this.tc)); { const k = clamp((Math.abs(this.steer) - .25) * 3.5, 0, 1) * clamp((9 - this.speed) / 5, 0, 1); if (k) this.tcf = Math.max(this.tcf, .62 * k); } /* near walking pace with lock on, let it pull itself out */ this.tcOn = this.tcf < .97 && thr > .1; thr *= this.tcf; }
    else if (!I.analog && this.grounded > 1) { this.tcx = clamp(this.tcx + dt * (exL > 1 ? -Math.min(8, (exL - 1) * 7) : (1 - exL) * 4), .3, 1); this.tcf = this.tcx; this.tcOn = false; thr *= this.tcx; } // a key cannot feather: aids off still keeps wheelspin to what a good right foot would, plenty for a slide
    else { this.tcf = 1; this.tcOn = false; }
    this.cut = this.rpm > E.red ? .025 : Math.max(0, this.cut - dt); const cutting = this.shiftT > 0 || this.cut > 0, fric = E.litres * (6 + this.rpm * .0013) + (E.ev ? 30 : 0);
    let Te = cutting ? -fric : thr * Tq - (1 - thr) * fric; if (we < wIdle) Te += (wIdle - we) * 6;
    this.throttle = thr; this.brakeIn = brk;
    // clutch: open for shifts, handbrake and standstill, slipping for launches, otherwise locked to the wheels
    const wl = lerp(wIdle * 1.2, E.launch / RAD, this.thrS), wLo = Math.min(wl * .8, wIdle * 1.6), open = this.shiftT > 0 || hand > .3 || (wg < wIdle * .95 && thr < .03); if (this.locked && (open || wg < wLo)) this.locked = false;
    let Tc = 0; if (!open && !this.locked) { if (wg < wl && we >= wg) Tc = clamp(Te + (we - wl) * E.inertia * 28, 0, Math.min(this.peak * 1.7, tcN * 1.02)); else Tc = clamp((we - wg) * E.inertia * 60, -this.peak * .8, this.peak * 1.3); }
    const J = this.locked ? E.inertia * gr * gr : 0, Tw = (this.locked ? Te : Tc) * gr * ((this.locked ? Te : Tc) > 0 ? S.eff : 1);
    // ---- stability control: compare yaw rate with what the front wheels ask for, brake one wheel
    for (let i = 0; i < 4; i++) wh[i].esc = 0; this.escOn = false;
    if (this.sc && a > 7 && vf > 0 && this.grounded > 2) { const lim = S.grip * 11.5 * this.gripMul * this.gX / a, ref = clamp(vf * (this.steer - over * help) / (this.wb * (1 + a * a / 1300)), -lim, lim), err = wy - ref, sl = slideR, room = wh[2].ap * .9 + (1 - Math.min(1, this.sc)) * .9, bad = Math.abs(sl) > room ? sl - Math.sign(sl) * (this.sc < .95 ? room - .1 : 0) : 0; /* part-way settings allow a proper slide first */ let M = 0; // M > 0 turns left
      if (Math.abs(wy) > Math.abs(ref) || wy * ref < 0) { const e = Math.abs(err) - .10 - (1 - Math.min(1, this.sc)) * 1.2; if (e > 0) M = -Math.sign(err) * e * 14000; } M += bad * 16000; M = clamp(M, -9000, 9000) * this.sc * (hand > .1 ? 0 : 1);
      if (Math.abs(M) > 400) { const L = M > 0 ? 0 : 1; wh[L].esc = Math.abs(M) / this.dim.track * wh[L].R * .75; wh[L + 2].esc = wh[L].esc * .25; this.escOn = Math.abs(M) > 1800; } }
    // ---- corners: height, load, contact frame, slip
    let nG = 0, off = 0, slipMax = 0, Fx = 0, Fy = -m * G, Fz = 0, Mx = 0, My = 0, Mz = 0; this.bump *= 1 - dt * 14; const still = sp < .7 && thr < .04, hold = still && this.auto && !rev && sp < .5 && ib < .1; let abs = false;
    const cosR = Math.max(.35, uy), camb = 1 - Math.abs(ly) * (S.eng.red < 6500 ? .55 : .25);
    for (let i = 0; i < 4; i++) {
      const W = wh[i], fr = i < 2, rx = lx * W.x + fx * W.z, ry = ly * W.x + fy * W.z, rz = lz * W.x + fz * W.z, wx = p[0] + rx, wh_ = p[1] + ry, wz = p[2] + rz; t.surface(wx, wz, W.hint, O); W.hint = O.hint; W.type = O.type; W.d = O.d; const ty = O.type;
      let h = O.h; if (ty > 1) h += .012 * DM.sin(wx * 2.1) * DM.sin(wz * 1.7) - (ty === 3 ? .02 : 0); W.gh += (h - W.gh) * Math.min(1, (sp + 1) * dt / .14); W.gy = O.h; h = W.gh; // the tyre rolls over sharp edges
      // ground normal
      let nx, nz; if (Math.abs(O.d) < O.lim + 1 || !t.H) { const y0 = t.corridorY(O), d0 = O.d; O.d = d0 + .05; const hd = (t.corridorY(O) - y0) * 20; O.d = d0; const hs = (t.at(t.grade, O) + d0 * (t.bank[O.q] - t.bank[O.i]) / t.step) / Math.max(.4, 1 + d0 * t.at(t.k, O)); nx = -(hs * O.tx + hd * O.tz); nz = -(hs * O.tz - hd * O.tx); } else { nx = -(t.surface(wx + .6, wz, W.hint, U).h - O.h) / .6; nz = -(t.surface(wx, wz + .6, W.hint, U).h - O.h) / .6; }
      const nl = 1 / Math.sqrt(nx * nx + 1 + nz * nz); nx *= nl; nz *= nl; const ny = nl, un = Math.max(.3, ux * nx + uy * ny + uz * nz); W.nx = nx; W.ny = ny; W.nz = nz;
      const L = (wh_ - h) * ny / un, o = wh[i ^ 1], travel = W.comp - W.comp0; // L: origin plane to ground along the strut
      let del = W.d0 + this.restY - L - travel; W.ground = del > 0 && uy > .15; const lift = w[0] * (ry * uz - rz * uy) + w[1] * (rz * ux - rx * uz) + w[2] * (rx * uy - ry * ux) + v[0] * nx / un + v[1] * ny / un + v[2] * nz / un; // corner speed away from the road
      let Ft = W.ground ? Math.max(0, KT * del - CT * (lift + W.cv)) : 0; if (Ft > 26000) Ft = 26000;
      // strut: spring, anti-roll bar, bump stop, damper (digressive), then the geometric load path
      const ks = S.susp.arb[fr ? 0 : 1], st = travel - S.susp.stop; let Fs = W.k * W.comp + ks * (W.comp - o.comp) + (st > 0 ? 160000 * st + 1.6e6 * st * st : 0); const cv = W.cv, c = cv > 0 ? W.cB : W.cR, cd = c / (1 + Math.max(0, Math.abs(cv) - .25) * 1.1);
      const rc = S.susp.rc[fr ? 0 : 1], drv = Tw * W.share / W.R, bf = W.fl - drv; let Fj = W.ground ? -W.ft * rc / W.x + (fr ? -Math.min(0, bf) * S.susp.anti[0] * .4 : (Math.min(0, bf) * .25 + Math.max(0, drv) * S.susp.anti[1]) * .35) : 0; if (S.live && !fr) Fj += Tw / S.final / (2 * W.x) * .1; Fj = clamp(Fj, -3500, 3500);
      W.cv = clamp((cv + dt / MU * (Ft - Fs - Fj)) / (1 + dt / MU * cd), -6, 6); W.comp += W.cv * dt; Fs += cd * W.cv; const top = W.comp0 + S.susp.stop + .06; if (W.comp < 0) { W.comp = 0; if (W.cv < 0) W.cv = 0; } else if (W.comp > top) { W.comp = top; if (W.cv > 0) W.cv = 0; Fs = Math.max(Fs, Ft); }
      W.up = Fs + Fj; W.Fz = Ft; W.load = Ft; if (W.up !== 0) { const f = W.up / un, qx = f * nx, qy = f * ny, qz = f * nz; const cx = rx - ux * L, cy = ry - uy * L, cz = rz - uz * L; Fx += qx; Fy += qy; Fz += qz; Mx += cy * qz - cz * qy; My += cz * qx - cx * qz; Mz += cx * qy - cy * qx; }
      const cx = W.cx = rx - ux * L, cy = W.cy = ry - uy * L, cz = W.cz = rz - uz * L; if (fr) W.steer = this.steer * (W.x > 0 === this.steer > 0 ? 1.05 : .95); // a little Ackermann
      if (Ft <= 0) { W.ground = false; W.Fz = W.load = 0; W.fk = W.fl = W.ft = W.ff = 0; W.uk *= .97; W.ut *= .97; W.D = W.inertia; W.b = 0; W.vl = vf; W.vt = 0; W.brk = brk * S.brakes.max * 200 * (fr ? 1 : .6) + (fr ? 0 : hand * 1200) + 1; continue; }
      nG++; if (ty > 1) off++;
      const cs = fr ? DM.cos(W.steer) : 1, sn = fr ? DM.sin(W.steer) : 0; let dx = fx * cs + lx * sn, dy = fy * cs + ly * sn, dz_ = fz * cs + lz * sn; const dn = dx * nx + dy * ny + dz_ * nz; dx -= nx * dn; dy -= ny * dn; dz_ -= nz * dn; const dl = 1 / Math.sqrt(dx * dx + dy * dy + dz_ * dz_); dx *= dl; dy *= dl; dz_ *= dl; const sx = ny * dz_ - nz * dy, sy = nz * dx - nx * dz_, sz = nx * dy - ny * dx; // side = n x heading, points left
      W.dx = dx; W.dy = dy; W.dz = dz_; W.sx = sx; W.sy = sy; W.sz = sz; const vx = v[0] + w[1] * cz - w[2] * cy, vy = v[1] + w[2] * cx - w[0] * cz, vz = v[2] + w[0] * cy - w[1] * cx, vl = W.vl = vx * dx + vy * dy + vz * dz_, vt = W.vt = vx * sx + vy * sy + vz * sz;
      // friction: load, surface, temperature, wear, camber lost to body roll; peaks shift with load and surface
      const lr = Ft / W.Fz0 - 1, tt = clamp((W.T - S.tyre.opt) / 75, -1, 1); const mu = Math.max(.35, W.mu0 * (1 - S.tyre.ls * Math.min(lr, 2.6)) * SMU[ty] * this.gripMul * gX * (1 - .07 * tt * tt - .03 * W.wear) * camb); const lim = W.fk = mu * Ft; const pk = SPK[ty] * (1 + .12 * clamp(lr, -.8, 1.5)); W.kp = kp0 * pk; W.tp = W.ap * pk;
      // carcass deflection: integrates sliding, bleeds off as fresh rubber rolls in
      const rl = S.tyre.relax * .45, rt = S.tyre.relax, Vr = Math.max(Math.abs(vl), .3 * Math.abs(W.om * W.R)), Dk = 1 + dt * Vr / rl, Dt = 1 + dt * Vr / rt; W.ut = (W.ut + dt * vt) / Dt; const uk = (W.uk + dt * (W.om * W.R - vl)) / Dk;
      const sX = uk / rl / W.kp, sY = W.ut / rt / W.tp, rho = Math.sqrt(sX * sX + sY * sY), ri = Math.min(rho, SMAX) * (NC / SMAX), rj = ri | 0, g = (this.f[rj] + (this.f[rj + 1] - this.f[rj]) * (ri - rj)) * lim / rl / W.kp * .98; // N per m of stretch
      W.ff = g * uk; const imp = dt * W.R / Dk; W.D = W.inertia + imp * imp * g * Dk; // implicit in wheel speed, so stiff tyres stay stable
      // brakes
      const hot = 1 - S.brakes.fade * smooth(450, 800, W.bT); let Tb = brk * S.brakes.max * gX * m * G * .5 * (fr ? S.brakes.bias : 1 - S.brakes.bias) * W.R * hot; if (!fr && hand) Tb = Math.max(Tb, hand * 1.5 * lim * W.R);
      if (this.abs && brk > .02 && a > 1.8 && !(hand && !fr)) { const k = -(W.om * W.R - vl) * Math.sign(vl) / Math.max(1.5, Math.abs(vl)), kk = W.kp * (fr ? 1 : .72) * Math.sqrt(Math.max(.15, 1 - Math.min(1, sY * sY * .85))); /* rear held back so the tail stays put */ if (k > kk * 1.15) { W.bp = Math.max(.08, W.bp - dt * 30 * Math.min(2, k / kk)); abs = true; } else if (k < kk * .9) W.bp = Math.min(1, W.bp + dt * 9); if (W.bp * Tb > lim * W.R * 1.25) W.bp = lim * W.R * 1.25 / Tb; Tb *= W.bp; } else W.bp = 1; // pulsing slip control
      if (W.esc) { const k = (vl - W.om * W.R) / Math.max(2, Math.abs(vl)); Tb = Math.max(Tb, W.esc * clamp(2 - k / W.kp, 0, 1)); } if (hold) Tb = Math.max(Tb, 900);
      W.brk = Tb + SRR[ty] * Ft * W.R; W.bh = Tb;
      if (ty > 0 && sp > 5) this.bump = Math.max(this.bump, (ty === 1 ? .5 : .8) * Math.min(1, sp / 40));
    }
    this.absOn = abs;
    // ---- driveline: (D + J c c') dw = b, solved in closed form (Sherman-Morrison)
    let cDb = 0, cDc = 0; for (let i = 0; i < 4; i++) { const W = wh[i]; W.b = dt * (Tw * W.share - W.R * W.ff); cDb += W.share * W.b / W.D; cDc += W.share * W.share / W.D; } const q0 = J * cDb / (1 + J * cDc);
    for (let i = 0; i < 4; i++) { const W = wh[i]; W.om += (W.b - W.share * q0) / W.D; const db = dt * W.brk / (W.D + J * W.share * W.share); if (Math.abs(W.om) <= db) W.om = 0; else W.om -= Math.sign(W.om) * db; }
    // limited-slip plates: friction torque that can at most make both sides equal
    for (let i = 0; i < 4; i += 2) { const A = wh[i], B = wh[i + 1], df = i ? S.diffR : S.diffF; if (df[0]) { const e = (A.om - B.om) / 2, l = (df[0] + df[1] * Math.abs(Tw) * A.share * 2) * dt / Math.max(A.D, B.D), x = clamp(e, -l, l); A.om -= x; B.om += x; } }
    if (S.centre && hand < .1) { const e = ((wh[0].om + wh[1].om) * wh[0].R / wh[2].R - wh[2].om - wh[3].om) / 4, l = S.centre * dt / 4, x = clamp(e, -l, l); wh[0].om -= x; wh[1].om -= x; wh[2].om += x; wh[3].om += x; }
    // engine speed follows the wheels when locked, otherwise its own inertia
    let wn = 0; for (let i = 0; i < 4; i++) wn += wh[i].share * wh[i].om; wn *= gr;
    if (this.locked) we = wn; else { const d0 = we - wg; if (this.shiftT > 0) we += (Math.max(wn, wIdle) - we) * Math.min(1, dt * 2.2 / Math.max(dt, this.shiftT)); else { we += (Te - Tc) / E.inertia * dt; if (hand > .3 && we > E.red / RAD) we = E.red / RAD; } if (!open && wn > wLo * 1.05 && (we - wn) * d0 <= 0) { we = wn; this.locked = true; } }
    this.rpm = clamp(we * RAD, E.idle * .55, E.red * 1.12);
    // ---- tyre forces with the new wheel speeds
    for (let i = 0; i < 4; i++) {
      const W = wh[i]; W.ang += W.om * dt; if (W.ang > 6283.185307179586) W.ang -= 6283.185307179586; W.bT += dt * ((W.bh || 0) * Math.abs(W.om) / 5200 - (W.bT - 40) * (.012 + .0016 * sp)); if (!W.ground) { W.slip *= .97; W.sr = W.sa = 0; continue; }
      const rl = S.tyre.relax * .45, rt = S.tyre.relax, { vl, vt } = W, vs_ = W.om * W.R - vl, Vr = Math.max(Math.abs(vl), .3 * Math.abs(W.om * W.R)); W.uk = (W.uk + dt * vs_) / (1 + dt * Vr / rl); let sX = W.uk / rl / W.kp, sY = W.ut / rt / W.tp, rho = Math.sqrt(sX * sX + sY * sY); if (rho > SMAX) { const k = SMAX / rho; W.uk *= k; W.ut *= k; sX *= k; sY *= k; rho = SMAX; }
      const ri = rho * (NC / SMAX), rj = ri | 0, g = (this.f[rj] + (this.f[Math.min(NC + 1, rj + 1)] - this.f[rj]) * (ri - rj)) * W.fk; let fl = g * sX * .98, ft = -g * sY; if (sp < 3) { const c = (3 - sp) / 3 * 4200; ft -= c * vt; if (W.om === 0) fl -= c * 4.5 * vl; const q = hyp(fl, ft); if (q > W.fk) { fl *= W.fk / q; ft *= W.fk / q; } } // carcass damping stops a parked car rocking
      W.fl = fl; W.ft = ft; W.sr = sX * W.kp; W.sa = sY * W.tp; W.slip = clamp(rho - 1.05, 0, 3) * clamp(sp / 6 + Math.abs(vs_) / 8, 0, 1); if (W.slip > slipMax) slipMax = W.slip;
      const trail = .032 * Math.max(0, 1 - rho * .8), cx = W.cx - W.dx * trail, cy = W.cy / gX - W.dy * trail, cz = W.cz - W.dz * trail, qx = W.dx * fl + W.sx * ft, qy = W.dy * fl + W.sy * ft, qz = W.dz * fl + W.sz * ft; Fx += qx; Fy += qy; Fz += qz; Mx += cy * qz - cz * qy; My += cz * qx - cx * qz; Mz += cx * qy - cy * qx;
      const heat = Math.abs(fl * vs_) + Math.abs(ft * vt); W.T += dt * (heat / 5200 - (W.T - 28) * (.012 + .00035 * sp)); if (W.type === 2 || this.gripMul < .95) W.T -= dt * (W.T - 60) * .02; if (this.wear) W.wear = Math.min(1, W.wear + heat * dt * 2e-8);
    }
    this.off = off; this.grounded = nG; this.slipMax = slipMax;
    // ---- aero: drag at the centre of mass, downforce at each axle; less of both in another car's wake
    this.wake += (this.wkT - this.wake) * Math.min(1, dt * 5); this.wkT = 0; const A = S.aero; let cd = A.cda, cl = A.cla; if (A.active) { const on = brk > .1 || Math.abs(this.latG) > .45 || a < 40 ? 1 : 0; this.aeroA += (on - this.aeroA) * dt * 4; cd *= lerp(.94, 1.1, this.aeroA) + (brk > .3 ? .25 * this.aeroA : 0); cl *= lerp(.6, 1.1, this.aeroA); }
    const Q = .5 * RHO * sp, dr = Q * cd * (1 + .9 * DM.sq((vs / (sp + 1)))) * (1 - .3 * this.wake); Fx -= dr * v[0]; Fy -= dr * v[1]; Fz -= dr * v[2]; if (this.nos > .01 && nG > 1 && vf > 0) { const T = this.nos * m * 6.2 * Math.min(1, .55 + vf * .03); Fx += fx * T; Fy += fy * T; Fz += fz * T; } // nitro: a push at the centre of mass, so it cannot spin the car
   
    { const ride = clamp((wh[0].comp + wh[1].comp - 2 * wh[0].comp0) * 1.6, -.12, .12), df = .5 * RHO * cl * vf * vf * (1 - .22 * this.wake) * (nG ? 1 + ride : .5), F1 = -df * (A.front + ride * .15), F2 = -df - F1, qa = F1 + F2, mm = F1 * this.dim.front - F2 * this.dim.rear; Fx += ux * qa; Fy += uy * qa; Fz += uz * qa; Mx += (fy * uz - fz * uy) * mm; My += (fz * ux - fx * uz) * mm; Mz += (fx * uy - fy * ux) * mm; }
    // slide help: damps the yaw that carries a big slide into a spin (and, less, the whip back). Always there on keys, scaled by stability control on a pad
    if (nG > 2 && sp > 5) { const k = (I.analog ? this.sc : 1) * smooth(.62 - .32 * this.sc, .95, Math.abs(slideR)) * (slideR * wy < 0 ? 5 : 1.6), q = -clamp(wy * k, -5, 5) * this.Iy; if (k) { Mx += ux * q; My += uy * q; Mz += uz * q; } }
    if (nG === 0) { Mx -= w[0] * 400; My -= w[1] * 300; Mz -= w[2] * 400; }
    // ---- bodywork on the ground: only when rolled over or bottomed out
    if (uy < .8 || p[1] - this.gyc < .3) { const X = this.dim.halfWid * .9, Z = this.dim.halfLen * .9; for (let c = 0; c < 8; c++) { const bx = c & 1 ? -X : X, bz = (c & 2 ? -Z : Z) * (c & 4 ? .45 : 1), by = c & 4 ? this.dim.height - this.restY - .05 : .1 - this.restY, rx = lx * bx + ux * by + fx * bz, ry = ly * bx + uy * by + fy * bz, rz = lz * bx + uz * by + fz * bz, h = t.surface(p[0] + rx, p[2] + rz, this.hint, U).h - p[1] - ry; if (h <= 0) continue; const vx = v[0] + w[1] * rz - w[2] * ry, vy = v[1] + w[2] * rx - w[0] * rz, vz = v[2] + w[0] * ry - w[1] * rx, N = clamp(120000 * Math.min(h, .25) - 9000 * vy, 0, 45000), vh = hyp(vx, vz), fr = Math.min(.45 * N, vh * 2500) / (vh + 1e-6), qx = -vx * fr, qz = -vz * fr; Fx += qx; Fy += N; Fz += qz; Mx += ry * qz - rz * N; My += rz * qx - rx * qz; Mz += rx * N - ry * qx; if (vh > 3) this.scrape = 1; } }
    // ---- integrate
    this.lonG += ((Fx * fx + Fy * fy + Fz * fz) / m / G + fy - this.lonG) * dt * 12; const k = dt / m; v[0] += Fx * k; v[1] += Fy * k; v[2] += Fz * k; p[0] += v[0] * dt; p[1] += v[1] * dt; p[2] += v[2] * dt;
    let wl_ = w[0] * lx + w[1] * ly + w[2] * lz, wu = wy, wf = w[0] * fx + w[1] * fy + w[2] * fz; wl_ += dt * (Mx * lx + My * ly + Mz * lz) / this.Ix; wu += dt * (Mx * ux + My * uy + Mz * uz) / this.Iy; wf += dt * (Mx * fx + My * fy + Mz * fz) / this.Iz; wl_ = clamp(wl_, -8, 8); wu = clamp(wu, -8, 8); wf = clamp(wf, -8, 8);
    w[0] = wl_ * lx + wu * ux + wf * fx; w[1] = wl_ * ly + wu * uy + wf * fy; w[2] = wl_ * lz + wu * uz + wf * fz; this.spin(dt);
    this.walls(); t.surface(p[0], p[2], this.hint, O); this.hint = O.hint; this.s = O.s; this.d = O.d; this.lim = O.lim; this.edge = O.e; this.gyc = O.h; if (p[1] < O.h + .12) { p[1] = O.h + .12; if (v[1] < 0) v[1] = 0; this.scrape = 1; }
    if (uy < .25) this.flip += dt; else this.flip = 0; if (!(sp < 200 && p[1] > -1e4)) this.rescue(); // never let a bad number spread
  }
  rescue() { const s = Number.isFinite(this.s) ? this.s : 0; this.bad_ = (this.bad_ || 0) + 1; this.hint = this.hint | 0; for (const W of this.wh) { W.T = this.spec.tyre.opt; W.bT = 200; W.ang = W.wear = W.fk = W.up = W.D = W.ff = W.b = 0; } this.place(s, 0, 0); }
  spin(dt) { const q = this.q, w = this.w, h = dt / 2, x = q[0], y = q[1], z = q[2], s = q[3]; const a0 = x + h * (w[0] * s + w[1] * z - w[2] * y), a1 = y + h * (w[1] * s + w[2] * x - w[0] * z), a2 = z + h * (w[2] * s + w[0] * y - w[1] * x), a3 = s - h * (w[0] * x + w[1] * y + w[2] * z), l = 1 / Math.sqrt(a0 * a0 + a1 * a1 + a2 * a2 + a3 * a3); q[0] = a0 * l; q[1] = a1 * l; q[2] = a2 * l; q[3] = a3 * l; this.rot(); }
  // barriers: each corner of the body is kept inside the lateral limit; steel, so little bounce and a little scrub
  walls() {
    this.hit *= 1 - DT * 6; this.scrape *= 1 - DT * 8; const { p, v, w, R, t } = this, im = 1 / this.spec.mass, iI = 1 / this.Iy; if (Math.abs(this.d || 0) + this.dim.halfLen + 3 < Math.min(t.bL[this.hint], t.bR[this.hint]) - 1) return;
    for (let c = 0; c < 4; c++) {
      const X = (c & 1 ? -1 : 1) * this.dim.halfWid, Z = (c < 2 ? 1 : -1) * this.dim.halfLen * .985, rx = R[0] * X + R[2] * Z, rz = R[6] * X + R[8] * Z; t.locate(p[0] + rx, p[2] + rz, this.hint, O); const pen = Math.abs(O.d) - t.at(O.d > 0 ? t.bL : t.bR, O) + .34; if (pen <= 0) continue;
      const sg = O.d > 0 ? 1 : -1, nx = -O.tz * sg, nz = O.tx * sg, push = Math.min(pen * .5, .4); p[0] += nx * push; p[2] += nz * push; const vx = v[0] + w[1] * rz, vz = v[2] - w[1] * rx, vn = vx * nx + vz * nz; if (vn >= 0) continue;
      const rn = rz * nx - rx * nz, j = -(vn < -2 ? 1.16 : 1) * vn / (im + rn * rn * iI), tx = O.tx, tz = O.tz, vt = vx * tx + vz * tz, rt = rz * tx - rx * tz, jt = clamp(-vt / (im + rt * rt * iI), -.16 * j, .16 * j);
      v[0] += (nx * j + tx * jt) * im; v[2] += (nz * j + tz * jt) * im; const w1 = Math.max(4.5, Math.abs(w[1])); w[1] = clamp(w[1] + (rn * j + rt * jt) * iI, -w1, w1); this.hit = Math.max(this.hit, Math.min(1, -vn / 14)); if (Math.abs(vt) > 1) this.scrape = 1; this.cx = p[0] + rx; this.cy = p[1]; this.cz = p[2] + rz; if (vn < -1.5) this.impact = Math.max(this.impact || 0, -vn);
    }
  }
}
// ---- car against car: oriented boxes in plan (separating axis, contact at the middle of the overlap) with friction.
// Called for every pair every step, so it also notes who is running in whose wake.
const cA = new Float64Array(8), cB = new Float64Array(8);
const corners = (c, o, ox, oz) => { const R = c.R, X = c.dim.halfWid * .95, Z = c.dim.halfLen * .98, l = 1 / hyp(R[2], R[8]), fx = R[2] * l, fz = R[8] * l; for (let i = 0; i < 4; i++) { const x = i & 1 ? -X : X, z = i < 2 ? Z : -Z; o[i * 2] = ox + fz * x + fx * z; o[i * 2 + 1] = oz - fx * x + fz * z; } };
const draft = (f, l, dx, dz, dd) => { const al = dx * f.R[2] + dz * f.R[8]; if (al < 3 || al > 45 || l.vf < 20) return; const s2 = dd - al * al, wd = 1.1 + al * .045, k = (1 - s2 / (wd * wd)) * Math.min(1, 1.25 - al / 36) * Math.min(1, l.vf / 45); if (k > f.wkT) f.wkT = k; }; // f follows l
export function collide(a, b) {
  const dx = b.p[0] - a.p[0], dz = b.p[2] - a.p[2], dd = dx * dx + dz * dz; if (dd > 2025 || Math.abs(a.p[1] - b.p[1]) > 3) return 0; if (dd > 9) { draft(a, b, dx, dz, dd); draft(b, a, -dx, -dz, dd); }
  const rr = hyp(a.dim.halfLen, a.dim.halfWid) + hyp(b.dim.halfLen, b.dim.halfWid); if (dd > rr * rr || Math.abs(a.p[1] - b.p[1]) > 1.25) return 0;
  corners(a, cA, 0, 0); corners(b, cB, dx, dz); let pen = 1e9, nx = 0, nz = 0; // n points from a to b
  for (let k = 0; k < 4; k++) { const c = k < 2 ? a : b, l = 1 / hyp(c.R[2], c.R[8]), fx = c.R[2] * l, fz = c.R[8] * l; let x = k & 1 ? fz : fx, z = k & 1 ? -fx : fz; let a0 = 1e9, a1 = -1e9, b0 = 1e9, b1 = -1e9; for (let i = 0; i < 8; i += 2) { const q = cA[i] * x + cA[i + 1] * z, r = cB[i] * x + cB[i + 1] * z; if (q < a0) a0 = q; if (q > a1) a1 = q; if (r < b0) b0 = r; if (r > b1) b1 = r; } const p1 = a1 - b0, p2 = b1 - a0; if (p1 <= 0 || p2 <= 0) return 0; const q = Math.min(p1, p2); if (q < pen - 1e-6) { pen = q; const s = p1 < p2 ? 1 : -1; nx = x * s; nz = z * s; } }
  // contact: mean of the corners lying inside the other box
  let px = 0, pz = 0, n = 0; for (let k = 0; k < 2; k++) { const c = k ? a : b, P = k ? cB : cA, ox = k ? 0 : dx, oz = k ? 0 : dz, X = c.dim.halfWid * .95 + .02, Z = c.dim.halfLen * .98 + .02, l = 1 / hyp(c.R[2], c.R[8]), fx = c.R[2] * l, fz = c.R[8] * l; for (let i = 0; i < 8; i += 2) { const ex = P[i] - ox, ez = P[i + 1] - oz; if (Math.abs(ex * fx + ez * fz) <= Z && Math.abs(ex * fz - ez * fx) <= X) { px += P[i]; pz += P[i + 1]; n++; } } } if (n) { px /= n; pz /= n; } else { px = dx / 2; pz = dz / 2; }
  const ia = a.ghost ? 0 : 1 / a.spec.mass, ib = b.ghost ? 0 : 1 / b.spec.mass, ja = a.ghost ? 0 : 1 / a.Iy, jb = b.ghost ? 0 : 1 / b.Iy, sum = ia + ib; if (!sum) return 0; const mv = Math.min(.12, Math.max(0, pen - .01) * .35) / sum; a.p[0] -= nx * mv * ia; a.p[2] -= nz * mv * ia; b.p[0] += nx * mv * ib; b.p[2] += nz * mv * ib;
  const qx = px - dx, qz = pz - dz, rvx = b.v[0] + b.w[1] * qz - a.v[0] - a.w[1] * pz, rvz = b.v[2] - b.w[1] * qx - a.v[2] + a.w[1] * px, vn = rvx * nx + rvz * nz; if (vn >= 0) return 0;
  const ra = pz * nx - px * nz, rb = qz * nx - qx * nz, j = -(vn < -1.5 ? 1.12 : 1) * vn / (sum + ra * ra * ja + rb * rb * jb), tx = -nz, tz = nx, vt = rvx * tx + rvz * tz, ta = pz * tx - px * tz, tb = qz * tx - qx * tz, f = clamp(-vt / (sum + ta * ta * ja + tb * tb * jb), -.12 * j, .12 * j), ix = nx * j + tx * f, iz = nz * j + tz * f; // slick panels: no hooking
  a.v[0] -= ix * ia; a.v[2] -= iz * ia; a.w[1] -= (ra * j + ta * f) * ja; b.v[0] += ix * ib; b.v[2] += iz * ib; b.w[1] += (rb * j + tb * f) * jb;
  const h = -vn; if (h > .4) { a.impact = Math.max(a.impact || 0, h); b.impact = Math.max(b.impact || 0, h); a.hit = Math.max(a.hit, Math.min(1, h / 10)); b.hit = Math.max(b.hit, Math.min(1, h / 10)); a.cx = b.cx = a.p[0] + px; a.cz = b.cz = a.p[2] + pz; } return h;
}
