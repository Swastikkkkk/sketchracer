// Track geometry: centreline, elevation, banking, barriers, racing line and the height field that
// both the renderer and the physics read. Pure maths, no three.js.
import * as DM from './dm.js';
import { clamp, lerp, smooth, fbm, ridged, vnoise } from './noise.js';

const STEP = 2;            // metres between centreline samples
export const WORLD = 2560; // terrain square, metres
export const GRID = 640;   // terrain cells per side (4 m)
export const CELL = WORLD / GRID;

// straights joined by arcs: each point is a corner with its own radius
function fillet(p) {
  const n = p.length, out = [];
  for (let i = 0; i < n; i++) {
    const A = p[(i - 1 + n) % n], B = p[i], C = p[(i + 1) % n]; const ux = A[0] - B[0], uz = A[1] - B[1], wx = C[0] - B[0], wz = C[1] - B[1], lu = DM.hypot(ux, uz), lw = DM.hypot(wx, wz);
    const cs = (ux * wx + uz * wz) / lu / lw, half = DM.acos(clamp(cs, -1, 1)) / 2; let t = B[2] / DM.tan(half); t = Math.min(t, lu * .49, lw * .49); const r = t * DM.tan(half);
    const p0 = [B[0] + ux / lu * t, B[1] + uz / lu * t], bx = ux / lu + wx / lw, bz = uz / lu + wz / lw, bl = DM.hypot(bx, bz), h = r / DM.sin(half), c = [B[0] + bx / bl * h, B[1] + bz / bl * h];
    const a0 = DM.atan2(p0[1] - c[1], p0[0] - c[0]); let da = DM.atan2(B[1] + wz / lw * t - c[1], B[0] + wx / lw * t - c[0]) - a0; while (da > Math.PI) da -= 2 * Math.PI; while (da < -Math.PI) da += 2 * Math.PI;
    const m = Math.max(4, Math.ceil(Math.abs(da) * r / 2)); for (let q = 0; q <= m; q++) out.push([c[0] + DM.cos(a0 + da * q / m) * r, c[1] + DM.sin(a0 + da * q / m) * r]);
  }
  return out;
}
function resample(p, step) {
  const n = p.length; let L = 0; const acc = [0];
  for (let i = 0; i < n; i++) { const b = p[(i + 1) % n]; L += DM.hypot(b[0] - p[i][0], b[1] - p[i][1]); acc.push(L); }
  const N = Math.round(L / step), out = []; let j = 0;
  for (let i = 0; i < N; i++) { const s = L * i / N; while (acc[j + 1] < s) j++; const t = (s - acc[j]) / (acc[j + 1] - acc[j]), a = p[j], b = p[(j + 1) % n]; out.push([lerp(a[0], b[0], t), lerp(a[1], b[1], t)]); }
  return { pts: out, L };
}
function blurLoop(a, r, it = 2) {
  const n = a.length; let src = Float64Array.from(a);
  for (let k = 0; k < it; k++) { const o = new Float64Array(n); let s = 0; for (let i = -r; i <= r; i++) s += src[(i + n * 4) % n]; for (let i = 0; i < n; i++) { o[i] = s / (2 * r + 1); s += src[(i + r + 1) % n] - src[(i - r + n) % n]; } src = o; }
  return src;
}

export class Track {
  constructor(def) {
    this.def = def; this.field = def.field || null;
    const S = def.scale || 0.84, pts = def.path ? null : def.pts.map((q) => [q[0] * S, q[1] * S, q[2] * 0.95]);
    let p = resample(pts ? fillet(pts) : def.path, STEP).pts;
    if (pts) { // put the start line part-way down the first straight
      const a = pts[0], b = pts[1], ax = lerp(a[0], b[0], .36), az = lerp(a[1], b[1], .36); let bi = 0, bd = 1e9; p.forEach((q, i) => { const d = DM.hypot(q[0] - ax, q[1] - az); if (d < bd) { bd = d; bi = i; } }); p = p.slice(bi).concat(p.slice(0, bi)); }
    const sx = blurLoop(p.map((q) => q[0]), 5, 2), sz = blurLoop(p.map((q) => q[1]), 5, 2);
    p = resample(Array.from(sx, (x, i) => [x, sz[i]]), STEP);
    const n = this.n = p.pts.length; this.length = p.L; this.step = p.L / n;
    const f = () => new Float32Array(n);
    this.x = f(); this.z = f(); this.y = f(); this.tx = f(); this.tz = f(); this.k = f(); this.bank = f(); this.hw = f(); this.grade = f();
    for (let i = 0; i < n; i++) { this.x[i] = p.pts[i][0]; this.z[i] = p.pts[i][1]; }
    for (let i = 0; i < n; i++) { const a = (i - 1 + n) % n, b = (i + 1) % n; const dx = this.x[b] - this.x[a], dz = this.z[b] - this.z[a], l = DM.hypot(dx, dz); this.tx[i] = dx / l; this.tz[i] = dz / l; }
    const k = f();
    for (let i = 0; i < n; i++) { const a = (i - 3 + n) % n, b = (i + 3) % n; k[i] = (this.tx[a] * this.tz[b] - this.tz[a] * this.tx[b]) / (6 * this.step); }
    this.k.set(blurLoop(k, 4, 2)); // k>0 is a right-hander
    const nat = f(); for (let i = 0; i < n; i++) nat[i] = this.natural(this.x[i], this.z[i]);
    const wild = def.trail ? { b: 14, g: .2, e: 8 } : { b: 42, g: .085, e: 22 }; let y, br = wild.b; for (;;) { y = blurLoop(nat, br, 3); let g = 0; for (let i = 0; i < n; i++) g = Math.max(g, Math.abs(y[(i + 1) % n] - y[i]) / this.step); if (g < wild.g || br > 160) break; br += 8; }
    if (def.lake) y = y.map((v) => Math.max(v, this.waterY + 3.2));
    if (def.sea) y = y.map((v) => Math.max(v, this.waterY + 9));
    if (def.trail) { // crests and dips that follow each other, level where the run begins
      const T = Math.PI * 2 / n, L = p.L, a = def.trail.roll ?? .5; y = y.map((v, i) => v + a * smooth(14, 60, Math.min(i, n - i) * this.step) * (DM.sin(i * T * Math.round(L / 46) + 1) * (.6 + .4 * DM.sin(i * T * 5)) + .36 * DM.sin(i * T * Math.round(L / 23) + 2) * (.5 + .5 * DM.sin(i * T * 7 + 3)))); }
    this.y.set(blurLoop(y, wild.e, 2));
    for (let i = 0; i < n; i++) this.grade[i] = (this.y[(i + 1) % n] - this.y[(i - 1 + n) % n]) / (2 * this.step);
    // lateral d is positive to the LEFT of travel: left = (tz, -tx)
    this.bank.set(blurLoop(Array.from(this.k, (c) => clamp(c * 6.5, -0.085, 0.085)), 14, 2)); // slope dy/dd, outside edge high
    this.hw.set(blurLoop(Array.from({ length: n }, (_, i) => (i * this.step < 330 || i * this.step > p.L - 230 ? 7.4 : 6.1)), 25, 2));
    if (def.road) this.hw.fill(12.4); if (def.trail) this.hw.fill(def.trail.w); this.buildHash(); this.buildBarriers(); this.buildLine(); this.buildCorners();
  }
  get waterY() { const d = this.def; return d.lake ? this._wy ?? (this._wy = this.base(d.lake.x, d.lake.z) - (d.lake.drop ?? 7)) : d.sea ? -14 : -999; }
  base(x, z) {
    const d = this.def, s = d.hillScale; let h = fbm(x / s + 3.1, z / s - 1.7, 5, d.seed) * d.hill;
    const r = DM.hypot(x, z * 1.08);
    if (d.biome === 'alpine') h += smooth(760, 1500, r) * (70 + 190 * ridged(x / 760, z / 760, 5, d.seed + 5)) * (d.rise ?? 1);
    if (d.biome === 'desert') { const m = smooth(-0.05, 0.12, fbm(x / 300, z / 300, 4, d.seed + 9) + smooth(700, 1100, r) * 0.45 - 0.16); h += m * (48 + 14 * vnoise(x / 90, z / 90, 4)) + 7 * smooth(.2, .8, vnoise(x / 120, z / 120, 8)); }
    if (d.biome === 'coast') h += smooth(-250, -1000, z) * (40 + 130 * ridged(x / 700, z / 700, 5, d.seed + 5)) + smooth(700, 1300, Math.abs(x)) * smooth(300, 100, z) * 60;
    return h;
  }
  natural(x, z) {
    if (this.field) return this.grid(this.field, x, z); // a land that was baked without a road
    const d = this.def; let h = this.base(x, z);
    if (d.lake) { const r = DM.hypot(x - d.lake.x, (z - d.lake.z) * 1.15) + 26 * vnoise(x / 70, z / 70, 3); const t = smooth(d.lake.r * 1.35, d.lake.r * 0.55, r); h = lerp(h, this.waterY - d.lake.depth * t, smooth(0, 0.45, t)); }
    if (d.sea) { const e = z - d.sea.d + 46 * fbm(x / 210, 3.3, 4, d.seed + 2); h = lerp(h + 9, -34, smooth(-22, 26, e)); }
    return h;
  }
  buildHash() {
    const c = this.hc = 20, m = this.hm = new Map(); this.r0 = new Map();
    for (let i = 0; i < this.n; i += 2) { const key = Math.floor(this.x[i] / c) * 10007 + Math.floor(this.z[i] / c); let a = m.get(key); if (!a) m.set(key, (a = [])); a.push(i); }
  }
  // nearest centreline index, whole-map search out to about maxR
  // the rings of squares are walked outwards. How far out the first one with road in it lies is the same for a whole square, so it is remembered (r0): most of the land is far from any road
  first(cx, cz) { const k = cx * 10007 + cz; let r = this.r0.get(k); if (r !== undefined) return r; for (r = 0; r <= 8; r++) for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b += a === -r || a === r || !r ? 1 : 2 * r) if (this.hm.has((cx + a) * 10007 + cz + b)) { this.r0.set(k, r); return r; } this.r0.set(k, 9); return 9; }
  find(x, z, maxR = 60) {
    const c = this.hc, cx = Math.floor(x / c), cz = Math.floor(z / c), R = Math.ceil(maxR / c); let best = -1, bd = 1e18;
    for (let r = this.first(cx, cz); r <= R; r++) {
      if (best >= 0 && (r - 1) * c > Math.sqrt(bd)) break;
      for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b += a === -r || a === r || !r ? 1 : 2 * r) { const l = this.hm.get((cx + a) * 10007 + cz + b); if (l) for (const i of l) { const e = DM.sq((this.x[i] - x)) + DM.sq((this.z[i] - z)); if (e < bd) { bd = e; best = i; } } }
    }
    return best;
  }
  // walk from a hint; writes s-index fraction and lateral offset into out
  locate(x, z, hint, out) {
    const n = this.n; let i = hint, bd = DM.sq((this.x[i] - x)) + DM.sq((this.z[i] - z));
    for (let g = 0; g < 60; g++) { const a = i + 1 === n ? 0 : i + 1, b = i === 0 ? n - 1 : i - 1; const da = DM.sq((this.x[a] - x)) + DM.sq((this.z[a] - z)), db = DM.sq((this.x[b] - x)) + DM.sq((this.z[b] - z)); if (da < bd && da <= db) { i = a; bd = da; } else if (db < bd) { i = b; bd = db; } else break; }
    const dx = x - this.x[i], dz = z - this.z[i]; let u = (dx * this.tx[i] + dz * this.tz[i]) / this.step, j = i;
    if (u < 0) { j = i === 0 ? n - 1 : i - 1; u += 1; } u = clamp(u, 0, 1);
    const q = j + 1 === n ? 0 : j + 1;
    const tx = lerp(this.tx[j], this.tx[q], u), tz = lerp(this.tz[j], this.tz[q], u), px = lerp(this.x[j], this.x[q], u), pz = lerp(this.z[j], this.z[q], u);
    out.i = j; out.u = u; out.q = q; out.hint = i; out.d = (x - px) * tz - (z - pz) * tx; out.tx = tx; out.tz = tz; out.s = (j + u) * this.step;
    return out;
  }
  at(a, o) { return lerp(a[o.i], a[o.q], o.u); }
  // off-road ground: washboard, hollows and humps a wheel drops into. The picture and the wheels read the same heights
  rough(o, e) { const t = this.def.trail, s = (o.i + o.u) * this.step, k = (t.rough ?? 1) * smooth(8, 26, Math.min(s, this.length - s)) * (1 - smooth(-.6, .9, e)); if (k <= 0) return 0; const d = o.d, q = vnoise(s / 7.5, d / 3.1, 11), m = vnoise(s / 60, 3, 4); return k * (.085 * q + .035 * vnoise(s / 4.2, d / 2.2, 5) + .030 * smooth(.1, .5, m) * DM.sin(s * 1.05)); }
  corridorY(o) { const hw = this.at(this.hw, o), d = o.d, e = Math.abs(d) - hw; let h = this.at(this.y, o) + this.at(this.bank, o) * clamp(d, -hw - 9, hw + 9); h += -0.035 * Math.min(Math.abs(d), hw) * 0.35; if (e > 0) h -= 0.05 * smooth(0, 1.6, e) + 0.022 * Math.min(e, 14); if (this.def.trail) h += this.rough(o, e); return h; }
  buildBarriers() {
    const n = this.n; const L = new Float32Array(n), R = new Float32Array(n);
    for (let i = 0; i < n; i++) {
      let mx = 0, mn = 0; for (let j = -18; j <= 30; j += 3) { const c = this.k[(i - j + n) % n]; mx = Math.max(mx, c); mn = Math.min(mn, c); }
      // outside of a right-hander is the left side
      const wide = (c) => 7.5 + smooth(0.003, 0.016, c) * 15; L[i] = this.hw[i] + wide(mx); R[i] = this.hw[i] + wide(-mn);
      const s = i * this.step; if (s < 300 || s > this.length - 200) { L[i] = this.hw[i] + 6; R[i] = this.hw[i] + 4.2; }
    }
    if (this.def.trail) { L.fill(this.hw[0] + this.def.trail.room); R.fill(this.hw[0] + this.def.trail.room); }
    if (this.def.road) { L.fill(this.hw[0] + 1.9); R.fill(this.hw[0] + 1.9); }
    // keep clear of other parts of the loop
    for (let i = 0; i < n; i++) for (const side of [1, -1]) {
      const A = side > 0 ? L : R; for (let d = 8; d < A[i] + 14; d += 2) { const x = this.x[i] + this.tz[i] * d * side, z = this.z[i] - this.tx[i] * d * side; const j = this.find(x, z, 40); if (j >= 0) { let g = Math.abs(j - i); g = Math.min(g, n - g); if (g > 40 && DM.hypot(this.x[j] - x, this.z[j] - z) < 14) { A[i] = Math.min(A[i], Math.max(this.hw[i] + 2.5, d - 8)); break; } } }
    }
    const mn = (A) => { const o = A.slice(); for (let i = 0; i < n; i++) for (let j = -6; j <= 6; j++) o[i] = Math.min(o[i], A[(i + j + n) % n]); return blurLoop(o, 6, 3); };
    this.bL = Float32Array.from(mn(L)); this.bR = Float32Array.from(mn(R));
  }
  buildLine() {
    // minimum-curvature line, coarse to fine
    const n = this.n; let e = new Float32Array(n);
    for (const st of [16, 8, 4]) {
      const m = Math.floor(n / st), o = new Float64Array(m), X = [], Z = [], NX = [], NZ = [], lim = [];
      for (let a = 0; a < m; a++) { const i = Math.floor(a * n / m); X.push(this.x[i]); Z.push(this.z[i]); NX.push(this.tz[i]); NZ.push(-this.tx[i]); lim.push(this.hw[i] - 1.45); o[a] = e[i]; }
      for (let it = 0; it < 900; it++) for (let a = 0; a < m; a++) {
        const p = (q) => { q = (q + m) % m; return [X[q] + NX[q] * o[q], Z[q] + NZ[q] * o[q]]; };
        const a2 = p(a - 2), a1 = p(a - 1), b1 = p(a + 1), b2 = p(a + 2); // stationary point of sum |second diff|^2
        const tx = (4 * (a1[0] + b1[0]) - a2[0] - b2[0]) / 6, tz = (4 * (a1[1] + b1[1]) - a2[1] - b2[1]) / 6;
        const w = (tx - X[a]) * NX[a] + (tz - Z[a]) * NZ[a]; o[a] = clamp(o[a] + (w - o[a]) * 1.0, -lim[a], lim[a]);
      }
      for (let i = 0; i < n; i++) { const t = i * m / n, a = Math.floor(t) % m; e[i] = lerp(o[a], o[(a + 1) % m], t - Math.floor(t)); }
    }
    this.line = Float32Array.from(blurLoop(e, 5, 2));
    const lx = this.lx = new Float32Array(n), lz = this.lz = new Float32Array(n); for (let i = 0; i < n; i++) { lx[i] = this.x[i] + this.tz[i] * this.line[i]; lz[i] = this.z[i] - this.tx[i] * this.line[i]; }
    const k = new Float32Array(n), g = 4; for (let i = 0; i < n; i++) { const a = (i - g + n) % n, b = (i + g) % n; const ax = lx[i] - lx[a], az = lz[i] - lz[a], bx = lx[b] - lx[i], bz = lz[b] - lz[i]; k[i] = 2 * (ax * bz - az * bx) / (DM.hypot(ax, az) * DM.hypot(bx, bz) * DM.hypot(ax + bx, az + bz)); }
    this.lk = Float32Array.from(blurLoop(k, 4, 2));
    this.vmax = this.speedProfile(1);
  }
  // target speed along the racing line. grip 1 = 1.12 g sustained, power 1 = 268 W/kg at the wheels.
  // S (a car spec) adds that car's aero, drag, braking and top speed; without it an average sports car is assumed.
  speedProfile(grip, power = 1, S = null) {
    const n = this.n, v = new Float32Array(n), G = 9.81, m = S?.mass || 1500, cl = (S?.aero.cla ?? .8) * .6 / m, cd = (S?.aero.cda ?? .88) * .6 / m, ay = 1.12 * G * grip, ab = (S ? G * S.brake * grip / S.grip : 1.17 * G * grip) * .93, ax = Math.min(ay * .95, (S && S.rwd === 1 ? .78 : 1.02) * ay), top = S ? S.eng.red / 9.55 / (S.gears[S.gears.length - 1] * S.final) * .355 : 95;
    for (let i = 0; i < n; i++) { const c = Math.abs(this.lk[i]) + 1e-5, b = this.bank[i] * Math.sign(this.lk[i]) * G * .8; v[i] = Math.min(top, Math.sqrt((ay + Math.max(-1, b)) / Math.max(1e-5, c - cl * grip))); }
    for (let r = 0; r < 2; r++) for (let i = n - 1; i >= 0; i--) { const j = (i + 1) % n, q = v[j] * v[j], lat = q * Math.abs(this.lk[j]), full = 1 + q * cl / G, a = ab * full * Math.sqrt(Math.max(.06, 1 - DM.sq((lat / (ay * full))))) + cd * q + G * this.grade[j]; v[i] = Math.min(v[i], Math.sqrt(q + 2 * Math.max(2, a) * this.step)); }
    for (let r = 0; r < 2; r++) for (let i = 0; i < n; i++) { const j = (i + 1) % n, q = v[i] * v[i], lat = q * Math.abs(this.lk[i]), full = 1 + q * cl / G, a = Math.min(ax * full * Math.sqrt(Math.max(.05, 1 - DM.sq((lat / (ay * full))))), 268 * power * .93 / Math.max(8, v[i])) - cd * q - .13 - G * this.grade[i]; v[j] = Math.min(v[j], Math.sqrt(Math.max(25, q + 2 * a * this.step))); }
    return v;
  }
  buildCorners() {
    const n = this.n, c = []; let i = 0; while (Math.abs(this.k[i]) > 0.004) i++; const st = i;
    for (let a = 0; a < n; a++) { const j = (st + a) % n; if (Math.abs(this.k[j]) > 0.0065) { let e = a, pk = 0, pj = j; const sg = Math.sign(this.k[j]); while (e < n && this.k[(st + e) % n] * sg > 0.004) { const q = (st + e) % n; if (Math.abs(this.k[q]) > pk) { pk = Math.abs(this.k[q]); pj = q; } e++; } if (e - a > 12) c.push({ a: j, b: (st + e) % n, apex: pj, dir: sg, k: pk }); a = e; } }
    this.corners = this.def.road ? [] : c.sort((p, q) => p.apex - q.apex); // nothing is built outside the bends of a highway
    // kerb strength per side
    const L = new Float32Array(n), R = new Float32Array(n);
    if (!this.def.trail) for (const q of this.corners) { const mark = (A, from, len) => { for (let t = 0; t < len; t++) A[(from + t + n) % n] = 1; }; const len = (q.b - q.a + n) % n, In = q.dir > 0 ? R : L, Out = q.dir > 0 ? L : R; mark(In, q.a + Math.floor(len * .18), Math.floor(len * .64)); mark(Out, q.b - Math.floor(Math.min(len * .25, 12)), 26); mark(Out, q.a - 20, 24); }
    this.kL = Float32Array.from(blurLoop(L, 2, 2)); this.kR = Float32Array.from(blurLoop(R, 2, 2));
  }
  // ---- height field --------------------------------------------------------
  buildField() { for (const _ of this.fieldRows()); }
  // row by row, so that a page can breathe between them
  *fieldRows() {
    const N = GRID + 1, H = this.H = new Float32Array(N * N), D = this.D = new Float32Array(N * N), o = {};
    for (let b = 0; b < N; b++) { yield b; for (let a = 0; a < N; a++) {
      const x = a * CELL - WORLD / 2, z = b * CELL - WORLD / 2; let h = this.natural(x, z), dist = 999; const F = this.field, i = this.find(x, z, F ? 130 : 90);
      if (i >= 0) { this.locate(x, z, i, o); const hw = this.at(this.hw, o), lim = this.at(o.d > 0 ? this.bL : this.bR, o); const e = Math.abs(o.d); dist = e - hw; const c = this.corridorY(o); let t = smooth(lim + 1, lim + (F ? 74 : 46), e); const W = this.def.trail ? this.cliff(x, z, e - lim) : 0; if (F) t *= 1 - this.level(o, e - lim); h = lerp(c, h, t) + W; if (this.def.lake || this.def.sea) h = t < .55 ? Math.max(h, this.waterY + 1 - 8 * t) : h; }
      H[b * N + a] = h; D[b * N + a] = dist;
    } }
  }
  // rock walls beside a trail, where the country wants them: they begin just behind the posts and stand in steps
  cliff(x, z, q) { const C = this.def.trail.canyon || 0; if (q < 1 || !C) return 0; const k = smooth(-.10, .22, vnoise(x / 92, z / 92, 41) + .35 * vnoise(x / 31, z / 31, 42)); if (k <= 0) return 0; const r = .8 + .3 * vnoise(x / 17, z / 17, 43), a = q - 1.8 * vnoise(x / 11, z / 11, 44); return C * k * r * (.62 * smooth(3, 8.5, a) + .38 * smooth(11, 17, a)) * (1 - smooth(26, 70, q)); }
  // even ground for the paddock and the stands beside the start, 0 to 1
  level(o, e) { if (this.def.road || this.def.trail) return 0; const s = o.s > this.length / 2 ? o.s - this.length : o.s; return (o.d < 0 ? smooth(-60, -22, s) * smooth(240, 200, s) * smooth(86, 50, e) : smooth(-160, -128, s) * smooth(310, 282, s) * smooth(84, 62, e)); }
  grid(A, x, z) { const N = GRID + 1; const u = clamp((x + WORLD / 2) / CELL, 0, GRID - 1e-3), v = clamp((z + WORLD / 2) / CELL, 0, GRID - 1e-3), i = u | 0, j = v | 0, a = u - i, b = v - j, k = j * N + i; return (A[k] * (1 - a) + A[k + 1] * a) * (1 - b) + (A[k + N] * (1 - a) + A[k + N + 1] * a) * b; }
  // surface query used by the wheels
  surface(x, z, hint, out) {
    this.locate(x, z, hint, out); const hw = this.at(this.hw, out), a = Math.abs(out.d), e = a - hw, left = out.d > 0; out.e = e; out.hw = hw;
    out.lim = this.at(left ? this.bL : this.bR, out);
    if (a < out.lim + 1) {
      let h = this.corridorY(out); const kerb = this.at(left ? this.kL : this.kR, out);
      if (e < 0) { out.type = 0; } else if (e < 1.35 && kerb > 0.5) { out.type = 1; h += kerbY(e) + 0.012 * DM.sin(out.s * 7.5); } else out.type = this.gravel(out) ? 3 : 2;
      out.h = h; return out;
    }
    out.type = 2; out.h = this.H && !this.flat ? this.grid(this.H, x, z) : this.corridorY(out); return out;
  }
  // floodlight positions, alternating sides
  lamps() { const out = []; if (this.def.trail) return out; let k = 0; for (let s = 18; s < this.length - 10; s += 38, k++) { const sd = k % 2 ? 1 : -1, i = Math.floor(s / this.step) % this.n, lim = (sd > 0 ? this.bL : this.bR)[i], p = this.pos(s, (lim + (this.def.road ? 1.1 : s < 200 && sd < 0 ? 1.4 : 2.4)) * sd); out.push({ x: p.x, z: p.z, y: this.H ? this.grid(this.H, p.x, p.z) : p.y, nx: -p.tz * sd, nz: p.tx * sd, s }); } return out; }
  gravel(o) { return o.lim - o.hw > 14 && o.e > 5.2; }
  pos(s, d, out = {}) { const L = this.length; s = ((s % L) + L) % L; const f = s / this.step, i = Math.floor(f) % this.n, q = (i + 1) % this.n, u = f - Math.floor(f); out.i = i; out.q = q; out.u = u; out.d = d; out.tx = lerp(this.tx[i], this.tx[q], u); out.tz = lerp(this.tz[i], this.tz[q], u); out.x = lerp(this.x[i], this.x[q], u) + out.tz * d; out.z = lerp(this.z[i], this.z[q], u) - out.tx * d; out.y = this.corridorY(out); return out; }
}
export const kerbY = (e) => 0.05 * smooth(0, 0.35, e) + 0.045 * smooth(0.35, 1.2, e);
export function outline(def) { if (def.city) { const P = def.path; let a = 1e9, b = -1e9, c = 1e9, d = -1e9; for (const q of P) { a = Math.min(a, q[0]); b = Math.max(b, q[0]); c = Math.min(c, q[1]); d = Math.max(d, q[1]); } const m = Math.max(b - a, d - c) * .06; return { d: 'M' + P.map((q) => q[0].toFixed(0) + ' ' + q[1].toFixed(0)).join('L') + (def.loop ? 'Z' : ''), box: `${a - m} ${c - m} ${b - a + m * 2} ${d - c + m * 2}`, km: (def.len / 1000).toFixed(1), k: Math.max(b - a, d - c) / 1300 }; } const S = def.scale || 0.84, p = resample(def.path || fillet(def.pts.map((q) => [q[0] * S, q[1] * S, q[2] * 0.95])), 8); let a = 1e9, b = -1e9, c = 1e9, d = -1e9; for (const q of p.pts) { a = Math.min(a, q[0]); b = Math.max(b, q[0]); c = Math.min(c, q[1]); d = Math.max(d, q[1]); } return { d: 'M' + p.pts.map((q) => q[0].toFixed(0) + ' ' + q[1].toFixed(0)).join('L') + 'Z', box: `${a - 40} ${c - 40} ${b - a + 80} ${d - c + 80}`, km: (p.L / 1000).toFixed(1) }; }
