// Six-degree-of-freedom car: four ray-cast suspension corners, combined-slip tyres, a geared
// engine, aero, and driver aids. Fixed 240 Hz step. +z is forward, +x is the driver's left.
import { clamp, lerp } from './noise.js';

export const SPECS = {
  balanced: { label: 'Touring', mass: 1240, power: 1, grip: 1.0, aero: 1.0, drag: 1.0, brake: 1, bias: .52, rwd: .68, desc: 'Neutral balance. The easy one to be quick in.' },
  grip: { label: 'Downforce', mass: 1210, power: .95, grip: 1.03, aero: 1.7, drag: 1.14, brake: 1.05, bias: .51, rwd: .6, desc: 'Glued to fast corners, gives some speed away on the straights.' },
  power: { label: 'Muscle', mass: 1290, power: 1.13, grip: .975, aero: .75, drag: .95, brake: .97, bias: .54, rwd: .84, desc: 'Most power, rear-driven, loves to slide.' },
};
export const DIM = { front: 1.485, rear: 1.31, track: 0.97, radius: 0.385, halfLen: 2.18, halfWid: 1.12 };
const GEARS = [0, 3.35, 2.35, 1.78, 1.42, 1.17, 0.985, 0.84], FINAL = 3.75, IDLE = 1100, RED = 8400;
const TQ = [[0, 300], [1500, 360], [3000, 455], [4500, 520], [6000, 535], [7200, 505], [8400, 440], [9000, 200]];
const torqueAt = (r) => { for (let i = 1; i < TQ.length; i++) if (r < TQ[i][0]) { const a = TQ[i - 1], b = TQ[i]; return lerp(a[1], b[1], (r - a[0]) / (b[0] - a[0])); } return 0; };
const C = 1.4, B = 2.09, curve = (r) => Math.sin(C * Math.atan(B * r));
export const DT = 1 / 240;
const REST = 0.33, G = 9.81;

export class Vehicle {
  constructor(track, spec = SPECS.balanced) {
    this.t = track; this.spec = spec;
    this.p = [0, 0, 0]; this.q = [0, 0, 0, 1]; this.v = [0, 0, 0]; this.w = [0, 0, 0]; this.R = new Float64Array(9);
    this.wh = [0, 1, 2, 3].map((i) => ({ x: (i % 2 ? -1 : 1) * DIM.track, z: i < 2 ? DIM.front : -DIM.rear, om: 0, comp: 0, pc: 0, ang: 0, steer: 0, slip: 0, sr: 0, sa: 0, Fz: 0, type: 0, ground: false, gy: 0, hint: 0, load: 0 }));
    this.steer = 0; this.gear = 1; this.rpm = IDLE; this.shiftT = 0; this.throttle = 0; this.brakeIn = 0; this.o = {}; this.hint = 0; this.speed = 0; this.vf = 0; this.vs = 0; this.auto = true; this.abs = true; this.tc = 1; this.sc = 1; this.off = 0; this.bump = 0; this.hit = 0; this.scrape = 0; this.gripMul = 1; this.powerMul = 1; this.cut = 0;
    this.input = { throttle: 0, brake: 0, steer: 0, hand: 0, up: false, down: false };
    this.pp = [0, 0, 0]; this.pq = [0, 0, 0, 1];
  }
  place(s, d, speed = 0) {
    const t = this.t, o = t.pos(s, d); const h = Math.atan2(o.tx, o.tz); this.p = [o.x, o.y + 0.47, o.z];
    const pitch = -Math.atan(t.at(t.grade, o)); // nose follows the road
    const cy = Math.cos(h / 2), sy = Math.sin(h / 2), cp = Math.cos(pitch / 2), sp = Math.sin(pitch / 2); this.q = [cy * sp, sy * cp, -sy * sp, cy * cp];
    this.v = [o.tx * speed, 0, o.tz * speed]; this.w = [0, 0, 0]; this.steer = 0; this.gear = 1; this.shiftT = 0; this.hint = o.i;
    for (const w of this.wh) { w.om = speed / DIM.radius; w.hint = o.i; w.comp = w.pc = 0.09; w.slip = 0; } this.rot(); this.save(); if (speed > 10) for (let g = 1; g < 8; g++) if (this.rpmFor(g) < 7600) { this.gear = g; break; }
  }
  rpmFor(g) { const rear = (this.wh[2].om + this.wh[3].om) / 2; return Math.abs(rear) * GEARS[g] * FINAL * 9.549; }
  rot() { const [x, y, z, w] = this.q, R = this.R; R[0] = 1 - 2 * (y * y + z * z); R[1] = 2 * (x * y - z * w); R[2] = 2 * (x * z + y * w); R[3] = 2 * (x * y + z * w); R[4] = 1 - 2 * (x * x + z * z); R[5] = 2 * (y * z - x * w); R[6] = 2 * (x * z - y * w); R[7] = 2 * (y * z + x * w); R[8] = 1 - 2 * (x * x + y * y); }
  save() { for (let i = 0; i < 3; i++) this.pp[i] = this.p[i]; for (let i = 0; i < 4; i++) this.pq[i] = this.q[i]; for (const w of this.wh) { w.pcv = w.comp; w.pang = w.ang; w.pst = w.steer; } }
  shift(d) { const g = clamp(this.gear + d, this.gear < 1 && d > 0 ? 1 : -1, 7); const n = g === 0 ? (d > 0 ? 1 : -1) : g; if (n === this.gear || this.shiftT > 0) return; if (d < 0 && n > 0 && this.rpmFor(n) > 8900) return; this.gear = n; this.shiftT = d > 0 ? 0.085 : 0.11; this.shifted = d; }
  step(dt = DT) {
    const { p, v, w, R, spec: S, input: I, t } = this, m = S.mass;
    const fx = R[2], fy = R[5], fz = R[8], lx = R[0], ly = R[3], lz = R[6], ux = R[1], uy = R[4], uz = R[7];
    const vf = this.vf = v[0] * fx + v[1] * fy + v[2] * fz, vs = this.vs = v[0] * lx + v[1] * ly + v[2] * lz; const sp = this.speed = Math.hypot(v[0], v[1], v[2]);
    const wy = w[0] * ux + w[1] * uy + w[2] * uz;
    // --- steering: lock shrinks with speed so full input sits just past peak slip
    const wheelbase = DIM.front + DIM.rear, a = Math.abs(vf); const maxS = Math.min(0.56, 0.115 + wheelbase * 11.5 * S.grip / Math.max(25, a * a) ); const beta = a > 4 && vf > 0 ? Math.atan2(vs, a) : 0;
    let tgt = I.steer * maxS; if (a > 7) tgt = clamp(tgt + beta * 0.62 * this.sc, -0.62, 0.62);
    const rate = (I.analog ? 9 : 4.6) / (1 + a * 0.012); const ds = tgt - this.steer; this.steer += clamp(ds, -rate * dt * .62, rate * dt * .62) ;
    // --- gearbox
    let thr = clamp(I.throttle, 0, 1), brk = clamp(I.brake, 0, 1), rev = false;
    if (this.auto) { if (vf < 1.2 && brk > .1 && thr < .1 && sp < 4) { this.gear = -1; } else if (this.gear === -1 && (thr > .1 || vf > 2 || (brk < .1 && sp < 1))) { this.gear = 1; } if (this.gear === -1) { rev = true; const x = thr; thr = brk; brk = x; } }
    else if (this.gear === -1) rev = true;
    const gr = rev ? -3.3 : GEARS[Math.max(1, this.gear)], rearOm = (this.wh[2].om + this.wh[3].om) / 2, frontOm = (this.wh[0].om + this.wh[1].om) / 2;
    const drvOm = lerp(frontOm, rearOm, S.rwd); let er = Math.abs(drvOm * gr * FINAL * 9.549);
    if (this.shiftT > 0) this.shiftT -= dt; else if (this.auto && !rev) { const grounded = this.wh[2].ground || this.wh[3].ground; if (er > 8050 && this.gear < 7 && thr > .2 && grounded) this.shift(1); else if (this.gear > 1 && er < (brk > .2 ? 5600 : lerp(3600, 5300, thr)) && this.rpmFor(this.gear - 1) < 7500) this.shift(-1); }
    const clutch = er < 3200 && thr > .05 ? 3200 : er; const target = Math.max(IDLE, this.shiftT > 0 ? er : clutch) ; this.rpm += (target - this.rpm) * Math.min(1, dt * 32);
    // traction control
    let maxK = 0; for (let i = 0; i < 4; i++) if (i > 1 || S.rwd < 1) maxK = Math.max(maxK, this.wh[i].sr);
    const tcT = this.tc ? clamp(1 - (maxK - 0.125) * 6 * this.tc, 0.12, 1) : 1; this.tcf = lerp(this.tcf ?? 1, tcT, Math.min(1, dt * 40)); thr *= this.tcf; this.throttle = thr; this.brakeIn = brk;
    this.cut = this.rpm > RED ? 0.03 : Math.max(0, this.cut - dt);
    let T = this.shiftT > 0 || this.cut > 0 ? 0 : torqueAt(this.rpm) * thr * S.power * this.powerMul * 1.0; T -= (1 - thr) * (28 + this.rpm * 0.0085) * (er > 1300 ? 1 : 0) ; const axle = T * gr * FINAL * 0.93;
    // --- forces
    let Fx = 0, Fy = -m * G, Fz = 0, Mx = 0, My = 0, Mz = 0; const add = (ax, ay, az, rx, ry, rz) => { Fx += ax; Fy += ay; Fz += az; Mx += ry * az - rz * ay; My += rz * ax - rx * az; Mz += rx * ay - ry * ax; };
    const dv = sp * sp, drag = 0.50 * S.drag * dv; if (sp > .1) add(-drag * v[0] / sp, -drag * v[1] / sp, -drag * v[2] / sp, 0, 0, 0);
    const df = 0.95 * S.aero * vf * vf; add(-ux * df * .44, -uy * df * .44, -uz * df * .44, fx * 1.3, fy * 1.3, fz * 1.3); add(-ux * df * .56, -uy * df * .56, -uz * df * .56, -fx * 1.25, -fy * 1.25, -fz * 1.25);
    let off = 0, nG = 0; this.bump *= 1 - dt * 14; let slipMax = 0;
    for (let i = 0; i < 4; i++) {
      const W = this.wh[i], front = i < 2; const hx = W.x, hy = 0.18, hz = W.z; const rx = lx * hx + ux * hy + fx * hz, ry = ly * hx + uy * hy + fy * hz, rz = lz * hx + uz * hy + fz * hz;
      const wx = p[0] + rx, wyy = p[1] + ry, wz = p[2] + rz, o = this.o; t.surface(wx, wz, W.hint, o); W.hint = o.hint; W.type = o.type; W.gy = o.h; W.d = o.d;
      const reach = (wyy - o.h) / Math.max(.35, uy); let comp = REST + DIM.radius - reach; W.pc = W.comp; W.comp = Math.max(-0.12, Math.min(comp, .3));
      if (front) { const ack = W.x > 0 === this.steer > 0 ? 1.06 : .95; W.steer = this.steer * ack; }
      if (comp <= 0) { W.ground = false; W.Fz = 0; W.slip *= .97; W.sr = 0; W.om *= 1 - dt * .4; if (i > 1) W.om += (axle * S.rwd / 2) * dt / 3; W.ang += W.om * dt; continue; }
      // terrain normal from two extra height probes
      const e = .5, n1 = t.surface(wx + e, wz, W.hint, this.o2 || (this.o2 = {})).h, n2 = t.surface(wx, wz + e, W.hint, this.o2).h; let nx = -(n1 - o.h) / e, nz = -(n2 - o.h) / e, ny = 1; if (W.type === 1) { nx *= .3; nz *= .3; } const nl = Math.hypot(nx, ny, nz); nx /= nl; ny /= nl; nz /= nl;
      const cvel = clamp((comp - W.pcomp || 0) / dt, -4, 4); W.pcomp = comp; const other = this.wh[i ^ 1];
      const ks = front ? 62000 : 66000; let Fs = ks * comp + (cvel > 0 ? 5200 : 6400) * cvel + (front ? 21000 : 14000) * (comp - Math.max(0, other.comp)); if (comp > .2) Fs += 260000 * (comp - .2); Fs = clamp(Fs, 0, 32000); W.Fz = Fs; W.ground = true; nG++;
      const cx = rx - ux * reach, cy = ry - uy * reach, cz = rz - uz * reach; const vx = v[0] + w[1] * cz - w[2] * cy, vy = v[1] + w[2] * cx - w[0] * cz, vz = v[2] + w[0] * cy - w[1] * cx;
      const cs = Math.cos(front ? W.steer : 0), sn = Math.sin(front ? W.steer : 0); let dx = fx * cs + lx * sn, dy = fy * cs + ly * sn, dz = fz * cs + lz * sn; let dn = dx * nx + dy * ny + dz * nz; dx -= nx * dn; dy -= ny * dn; dz -= nz * dn; const dl = Math.hypot(dx, dy, dz); dx /= dl; dy /= dl; dz /= dl;
      const sx = ny * dz - nz * dy, sy = nz * dx - nx * dz, sz = nx * dy - ny * dx; // side = n x forward -> left
      const vl = vx * dx + vy * dy + vz * dz, vt = vx * sx + vy * sy + vz * sz, av = Math.abs(vl);
      let mu = 1.42 * S.grip * this.gripMul * (1 - 0.045 * (Fs / 3100 - 1)); if (mu < .7) mu = .7; if (front) mu *= .985; else mu *= 1.035; let roll = 0.012; if (W.type === 1) mu *= .95; if (W.type === 2) { mu *= .56; roll = .06; off++; } if (W.type === 3) { mu *= .5; roll = .28; off++; }
      if (I.hand > .1 && !front) mu *= .74;
      const fric = mu * Fs, den = Math.max(av, 3.2), kp = 0.105, ap = 0.135; // peak slip
      const sigY = (vt / den) / ap; let brakeT = brk * (front ? S.bias : 1 - S.bias) * 0.5 * 7900 * S.brake; if (!front && I.hand) brakeT = Math.max(brakeT, I.hand * 3600);
      const drive = (i > 1 ? S.rwd : 1 - S.rwd) * axle / 2; const lock = (this.wh[i ^ 1].om - W.om) * (i > 1 ? 95 : 30);
      const I_ = 1.7; const kOf = (om) => (om * DIM.radius - vl) / den; const fOf = (k) => { const sX = k / kp, rho = Math.hypot(sX, sigY) + 1e-6; return fric * curve(rho) * sX / rho; };
      if (this.abs && brakeT > 0 && av > 4 && !(I.hand && !front)) { const kk = kOf(W.om); if (kk < -0.085) brakeT *= clamp(1 + (kk + 0.085) * 16, .12, 1); }
      const k0 = kOf(W.om), F0 = fOf(k0), dF = Math.max(0, (fOf(k0 + .004) - F0) / .004) * DIM.radius / den; let Tn = drive + lock - DIM.radius * F0; let om = W.om + dt * Tn / (I_ + dt * DIM.radius * dF);
      const db = dt * (brakeT + roll * Fs * DIM.radius) / (I_ + dt * DIM.radius * dF); const zero = vl / DIM.radius; if (Math.abs(om) <= db) om = 0; else om -= Math.sign(om) * db; W.om = om; W.ang += om * dt;
      const kx = kOf(om), sX = kx / kp, rho = Math.hypot(sX, sigY) + 1e-6, F = fric * curve(rho); let fl = F * sX / rho, ft = -F * sigY / rho; if (sp < 1.2 && thr < .05) { fl = clamp(-vl * m * 3, -fric, fric) * (brk > .05 || true ? 1 : 0); ft = clamp(-vt * m * 6, -fric, fric); }
      W.sr = kx * Math.sign(vl || 1); W.sa = sigY * ap; W.slip = clamp(rho - .95, 0, 3) * clamp(sp / 6 + Math.abs(om * DIM.radius - vl) / 8, 0, 1); slipMax = Math.max(slipMax, W.slip); W.load = Fs;
      const rollF = -Math.sign(vl) * roll * Fs * Math.min(1, av); add(nx * Fs + dx * (fl + rollF * .6) + sx * ft, ny * Fs + dy * (fl + rollF * .6) + sy * ft, nz * Fs + dz * (fl + rollF * .6) + sz * ft, cx, cy + .06 * uy, cz); // slight anti-roll geometry
      if (W.type > 0 && sp > 5) this.bump = Math.max(this.bump, (W.type === 1 ? .5 : .8) * Math.min(1, sp / 40));
    }
    this.off = off; this.grounded = nG; this.slipMax = slipMax;
    // stability control: nudge yaw toward what the steering asks for
    if (nG > 2 && a > 8 && this.sc) { const want = clamp(vf * this.steerWant(I, maxS) / (wheelbase * (1 + a * a / 1500)), -13 / a, 13 / a); const er2 = want - wy; const My2 = clamp(er2 * 2600 - Math.max(0, Math.abs(beta) - .06) * Math.sign(beta) * -3200 * 1, -4200, 4200) * this.sc * (I.hand > .1 ? .1 : 1); Mx += ux * My2; My += uy * My2; Mz += uz * My2; }
    if (nG === 0) { Mx -= w[0] * 500; My -= w[1] * 500; Mz -= w[2] * 500; const lev = 1500; Mx += (uz) * lev * -1; Mz += ux * lev; }
    // --- integrate
    const im = 1 / m; v[0] += Fx * im * dt; v[1] += Fy * im * dt; v[2] += Fz * im * dt; for (let i = 0; i < 3; i++) p[i] += v[i] * dt;
    const Ix = m * 1.32, Iy = m * 1.52, Iz = m * .42; const tl = Mx * lx + My * ly + Mz * lz, tu = Mx * ux + My * uy + Mz * uz, tf = Mx * fx + My * fy + Mz * fz; let wl = w[0] * lx + w[1] * ly + w[2] * lz, wu = wy, wf = w[0] * fx + w[1] * fy + w[2] * fz; wl += dt * tl / Ix; wu += dt * tu / Iy; wf += dt * tf / Iz; wl *= 1 - dt * .25; wf *= 1 - dt * .25; wu *= 1 - dt * .1;
    w[0] = wl * lx + wu * ux + wf * fx; w[1] = wl * ly + wu * uy + wf * fy; w[2] = wl * lz + wu * uz + wf * fz;
    const [qx, qy, qz, qw] = this.q, h = dt / 2; let a0 = qx + h * (w[0] * qw + w[1] * qz - w[2] * qy), a1 = qy + h * (w[1] * qw + w[2] * qx - w[0] * qz), a2 = qz + h * (w[2] * qw + w[0] * qy - w[1] * qx), a3 = qw - h * (w[0] * qx + w[1] * qy + w[2] * qz); const ql = 1 / Math.hypot(a0, a1, a2, a3); this.q[0] = a0 * ql; this.q[1] = a1 * ql; this.q[2] = a2 * ql; this.q[3] = a3 * ql; this.rot();
    this.walls(dt); const g = t.surface(p[0], p[2], this.hint, this.o); this.hint = g.hint; this.s = g.s; this.d = g.d; this.lim = g.lim; this.edge = g.e; if (p[1] < g.h + .2) { p[1] = g.h + .2; if (v[1] < 0) v[1] *= -.1; this.scrape = 1; }
    if (uy < .2) this.flip = (this.flip || 0) + dt; else this.flip = 0;
  }
  steerWant(I, maxS) { return I.steer * maxS; }
  // barriers: each corner of the car is kept inside the lateral limit
  walls(dt) {
    const { p, v, w, R, t, spec: S } = this, o = this.o; this.hit *= 1 - dt * 6; this.scrape *= 1 - dt * 8;
    for (let c = 0; c < 4; c++) {
      const X = (c & 1 ? -1 : 1) * DIM.halfWid * .93, Z = (c < 2 ? 1 : -1) * DIM.halfLen; const rx = R[0] * X + R[2] * Z, rz = R[6] * X + R[8] * Z; t.locate(p[0] + rx, p[2] + rz, this.hint, o); const lim = t.at(o.d > 0 ? t.bL : t.bR, o) - .28, pen = Math.abs(o.d) - lim; if (pen <= 0 || pen > 8) continue;
      const sg = Math.sign(o.d), nx = -o.tz * sg, nz = o.tx * sg; p[0] += nx * pen * .6; p[2] += nz * pen * .6; const vx = v[0] + w[1] * rz, vz = v[2] - w[1] * rx, vn = vx * nx + vz * nz; if (vn >= 0) continue;
      const rn = rz * nx - rx * nz, Iy = S.mass * 1.52, inv = 1 / S.mass + rn * rn / Iy, j = -(1 + .18) * vn / inv; v[0] += nx * j / S.mass; v[2] += nz * j / S.mass; w[1] += rn * j / Iy * .7;
      const tx = o.tx, tz = o.tz, vt = vx * tx + vz * tz, jf = clamp(-vt * S.mass * .25, -j * .32, j * .32); v[0] += tx * jf / S.mass; v[2] += tz * jf / S.mass; this.hit = Math.max(this.hit, Math.min(1, -vn / 14)); this.scrape = 1; this.cx = p[0] + rx; this.cy = p[1]; this.cz = p[2] + rz; if (-vn > 1.5) this.impact = Math.max(this.impact || 0, -vn);
    }
  }
}
// three-circle car-to-car contact
const OFF = [1.3, 0, -1.3], RAD = 1.04;
export function collide(a, b) {
  const dx = b.p[0] - a.p[0], dz = b.p[2] - a.p[2]; if (dx * dx + dz * dz > 25 || Math.abs(a.p[1] - b.p[1]) > 1.6) return 0; let best = 0, bx, bz, ax_, az_, px, pz;
  for (const i of OFF) for (const j of OFF) { const x1 = a.R[2] * i, z1 = a.R[8] * i, x2 = b.R[2] * j, z2 = b.R[8] * j; const ex = dx + x2 - x1, ez = dz + z2 - z1, l = Math.hypot(ex, ez), pen = RAD * 2 - l; if (pen > best) { best = pen; bx = ex / (l || 1); bz = ez / (l || 1); ax_ = [x1 + bx * RAD, z1 + bz * RAD]; az_ = [x2 - bx * RAD, z2 - bz * RAD]; } }
  if (best <= 0) return 0; const ma = a.ghost ? 1e9 : a.spec.mass, mb = b.ghost ? 1e9 : b.spec.mass, wa = mb / (ma + mb), wb = 1 - wa; a.p[0] -= bx * best * wa * .5; a.p[2] -= bz * best * wa * .5; b.p[0] += bx * best * wb * .5; b.p[2] += bz * best * wb * .5;
  const va = [a.v[0] + a.w[1] * ax_[1], a.v[2] - a.w[1] * ax_[0]], vb = [b.v[0] + b.w[1] * az_[1], b.v[2] - b.w[1] * az_[0]], vn = (vb[0] - va[0]) * bx + (vb[1] - va[1]) * bz; if (vn > 0) return 0;
  const ra = ax_[1] * bx - ax_[0] * bz, rb = az_[1] * bx - az_[0] * bz, Ia = ma * 1.52, Ib = mb * 1.52, j = -(1.15) * vn / (1 / ma + 1 / mb + ra * ra / Ia + rb * rb / Ib); a.v[0] -= bx * j / ma; a.v[2] -= bz * j / ma; b.v[0] += bx * j / mb; b.v[2] += bz * j / mb; a.w[1] -= ra * j / Ia * .45; b.w[1] += rb * j / Ib * .45;
  const f = -vn; a.impact = Math.max(a.impact || 0, f); b.impact = Math.max(b.impact || 0, f); a.hit = Math.max(a.hit, Math.min(1, f / 10)); b.hit = Math.max(b.hit, Math.min(1, f / 10)); return f;
}
