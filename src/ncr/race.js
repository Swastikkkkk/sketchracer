// Races on the streets of a real map: the course, how far along it a car is, the checkpoints it has to take, and driving a run again from its controls.
// No three.js and no DOM in here: the game, the rooms and the checker behind the board (api/campus.js) all use it. Only + - * / and sqrt, so that every browser gets the same bits.
import { CityCar } from './city.js'; import { carById } from '../game/cars.js'; import { DT } from '../game/vehicle.js'; import { level } from '../game/replay.js';
export { RACES, raceById } from './courses.js';
export const CSIM = 1; // raise when the courses, the checkpoints or the physics change, so that an old page is told to reload
const GAP = 7.5, TAIL = 90, hyp = (x, y) => Math.sqrt(x * x + y * y);
// the whole race as one line, lap after lap, with a piece before the start for the grid and one after the finish to slow down on
export class Course {
  constructor(def, laps = 1) {
    this.def = def; this.laps = laps = def.loop ? laps : 1; const [P, W] = def.line, n = W.length, X = [], put = (i) => X.push(P[i * 2], P[i * 2 + 1], W[i]); let k0 = 0;
    if (def.loop) { let i = n, s = 0; while (s < TAIL) { const j = i % n; i--; s += hyp(P[i * 2] - P[j * 2], P[i * 2 + 1] - P[j * 2 + 1]); } k0 = n - i; for (; i < n; i++) put(i); for (let l = 0; l < laps; l++) for (let j = 0; j < n; j++) put(j); for (let j = 0; j < 24; j++) put(j); } else for (let i = 0; i < n; i++) put(i);
    const m = this.n = X.length / 3, pts = this.pts = new Float64Array(m * 2), w = this.w = new Float64Array(m), cum = this.cum = new Float64Array(m); for (let i = 0; i < m; i++) { pts[i * 2] = X[i * 3]; pts[i * 2 + 1] = X[i * 3 + 1]; w[i] = X[i * 3 + 2]; if (i) cum[i] = cum[i - 1] + hyp(pts[i * 2] - pts[i * 2 - 2], pts[i * 2 + 1] - pts[i * 2 - 1]); }
    this.start = def.loop ? cum[k0] : def.from; this.lap = def.len; this.end = this.start + def.len * laps; this.len = cum[m - 1];
    // checkpoints evenly between the lines; the last of every lap is the line itself
    this.gates = []; if (def.stops) { const S = def.stops; this.per = S.length; S.forEach(([name, s], i) => this.gates.push({ ...this.at(s), k: i + 1, l: 0, name, line: i === S.length - 1, last: i === S.length - 1 })); } else this.per = Math.round(def.len / def.every); if (!def.stops) for (let l = 0; l < laps; l++) for (let k = 1; k <= this.per; k++) { const g = this.at(this.start + def.len * (l + k / this.per)); this.gates.push({ ...g, k, l, line: k === this.per, last: k === this.per && l === laps - 1 }); }
    // the corners, for the arrow in the display: where the way turns more than a little within a few car lengths
    this.turns = []; let i = 3; while (i < m - 4) { const a = this.dir(i - 3), b = this.dir(i + 3), c = a[0] * b[1] - a[1] * b[0], d = a[0] * b[0] + a[1] * b[1]; if (d > .8) { i++; continue; } let e = i; while (e < m - 4) { const u = this.dir(e - 3), v = this.dir(e + 3); if (u[0] * v[0] + u[1] * v[1] > .8 || (u[0] * v[1] - u[1] * v[0]) * c < 0) break; e++; } const u = this.dir(i - 3), v = this.dir(Math.min(m - 2, e + 2)), q = u[0] * v[0] + u[1] * v[1], side = c > 0 ? 'right' : 'left'; this.turns.push({ s: cum[i], e: cum[e], type: q < -.25 ? 'sharp-' + side : q > .5 ? 'slight-' + side : side }); i = e + 2; }
  }
  dir(i) { const p = this.pts, x = p[i * 2 + 2] - p[i * 2], z = p[i * 2 + 3] - p[i * 2 + 1], l = hyp(x, z) || 1; return [x / l, z / l]; }
  // the point s metres along, which way the course runs there and how wide the street is
  at(s) { const C = this.cum, p = this.pts; let a = 0, b = this.n - 1; s = Math.min(this.len, Math.max(0, s)); while (b - a > 1) { const m = (a + b) >> 1; if (C[m] <= s) a = m; else b = m; } const f = (s - C[a]) / (C[b] - C[a] || 1), q = Math.max(1, Math.min(this.n - 2, a)), x = p[q * 2 + 2] - p[q * 2 - 2] + p[b * 2] - p[a * 2], z = p[q * 2 + 3] - p[q * 2 - 1] + p[b * 2 + 1] - p[a * 2 + 1], l = hyp(x, z) || 1; return { s, x: p[a * 2] + (p[b * 2] - p[a * 2]) * f, z: p[a * 2 + 1] + (p[b * 2 + 1] - p[a * 2 + 1]) * f, tx: x / l, tz: z / l, w: this.w[a] + (this.w[b] - this.w[a]) * f }; }
  // the i-th place on the grid: two abreast where the street is wide enough, else one behind the other, a little to either side
  slot(i) { const w = this.at(this.start - 8).w, wide = w > 8, g = this.at(this.start - 4.5 - i * (wide ? GAP * .62 : GAP - 1)), o = (i & 1 ? 1 : -1) * (wide ? 2.5 : .7); return { ...g, x: g.x - g.tz * o, z: g.z + g.tx * o }; }
}
const PASS = 3.5; // how far past the edge of the street a car may go by and still have taken a checkpoint
export const half = (g) => Math.max(3.2, g.w / 2 + .9); // from the middle to the posts
// one car's way along a course
export class Run {
  constructor(C) { this.C = C; this.reset(); }
  reset() { this.s = this.C.start; this.i = 1; while (this.C.cum[this.i] < this.s) this.i++; this.d = 0; this.k = 0; this.side = null; this.along = 1; this.n = 0; this.done = false; this.splits = []; this.lost = false; }
  get next() { return this.C.gates[this.k] || null; }
  get prog() { const g = this.next; return (g ? Math.min(this.s, g.s) : this.s) - this.C.start; }
  get missed() { const g = this.next; return !!g && !this.done && this.s > g.s + 9; }
  scan(x, z, a, b) { const { pts: P, cum: C } = this.C; let q = 1e18; for (let i = Math.max(1, a); i <= b && i < this.C.n; i++) { const ax = P[i * 2 - 2], az = P[i * 2 - 1], ux = P[i * 2] - ax, uz = P[i * 2 + 1] - az, l = ux * ux + uz * uz || 1e-9, f = Math.max(0, Math.min(1, ((x - ax) * ux + (z - az) * uz) / l)), ex = x - ax - ux * f, ez = z - az - uz * f, d = ex * ex + ez * ez; if (d < q) { q = d; this.i = i; this.s = C[i - 1] + (C[i] - C[i - 1]) * f; } } this.d = Math.sqrt(q); }
  // after each step of the physics. T: seconds since the start, at the end of this step. Returns null, or the checkpoint just taken with the moment it was crossed in t
  step(c, T, dt = DT) {
    const x = c.p[0], z = c.p[2], g = this.next; this.scan(x, z, this.i - 3, this.i + 4); if (this.d > 18 && ++this.n % 24 === 0) { let a = this.i, b = this.i; const lo = (this.k ? this.C.gates[this.k - 1].s : 0) - 30, hi = (g ? g.s : this.C.len) + 60; while (a > 1 && this.C.cum[a] > lo) a--; while (b < this.C.n - 1 && this.C.cum[b] < hi) b++; this.scan(x, z, a, b); }
    const u = this.C.dir(this.i - 1); this.along = u[0] * c.R[2] + u[1] * c.R[8]; if (!g || this.done) return null;
    const dx = x - g.x, dz = z - g.z, a = dx * g.tx + dz * g.tz, b = dx * g.tz - dz * g.tx, was = this.side; this.side = a; if (was === null || was >= 0 || a < 0 || a - was > 5 || (b < 0 ? -b : b) > g.w / 2 + PASS) return null;
    const t = T - dt * a / (a - was || 1); this.k++; this.side = null; this.splits.push(t); if (g.last) this.done = true; return { ...g, t };
  }
  // where a car that asks for it is put back: on the street, short of the checkpoint it still has to take
  back() { const g = this.next, lo = this.k ? this.C.gates[this.k - 1].s + 1 : this.C.start - 4; return this.C.at(g ? Math.max(lo, Math.min(this.s, g.s - 16)) : this.s); }
}
export function putBack(c, r) { const p = r.back(); c.drop(p.x, p.z, p.tx, p.tz, 0, 7); r.side = null; r.s = p.s; r.i = 1; while (r.C.cum[r.i] < p.s) r.i++; }
// everything a car remembers back to new and standing in its place, so that a run here and the same run on the server begin alike
const fresh = (a, b) => { for (const k in b) { const v = b[k]; if (k === 'auto') continue; if (typeof v === 'number' || typeof v === 'boolean') a[k] = v; else if (ArrayBuffer.isView(v)) a[k].set(v); else if (Array.isArray(v) && typeof v[0] === 'number') for (let i = 0; i < v.length; i++) a[k][i] = v[i]; } };
export function launch(c, C, slot = 0) { const n = new CityCar(c.t, c.def); fresh(c, n); n.wh.forEach((w, i) => fresh(c.wh[i], w)); c.tick = 0; c.safe = c.old = null; c.t.last = null; const I = c.input; I.steer = I.throttle = I.brake = I.hand = 0; I.analog = false; level(c, 1); const g = C.slot(slot); c.drop(g.x, g.z, g.tx, g.tz, 0); for (let i = 0; i < 60; i++) { c.save(); c.step(DT); } c.v[0] = c.v[2] = 0; c.save(); }
// ---- driving a run again from its controls (the tape of game/replay.js). city: the streets with everything solid in place
const Q = 4096, MAX = 240 * 60 * 10; // steps: ten minutes
export function replay(city, def, car, b) {
  const C = new Course(def, 1), c = new CityCar(city, carById(car)), r = new Run(C), I = c.input; launch(c, C, 0); let T = 0, steps = 0, n = 0;
  while (n < b.length) { const f = b[n++]; if (f & 128) { const k = f & 127; if (k === 0) putBack(c, r); else if (k === 1) c.shift(1); else if (k === 2) c.shift(-1); else if (k === 3) c.auto = true; else if (k === 4) c.auto = false; else if (k === 5) I.analog = true; else if (k === 6) I.analog = false; else return { bad: 'tape' }; continue; }
    if (f & 16) { I.steer = ((b[n] << 8 | b[n + 1]) - Q) / Q; n += 2; } if (f & 32) { I.throttle = b[n] / 255; I.brake = b[n + 1] / 255; n += 2; } if (f & 64) I.hand = b[n++] / 255; if (!(Math.abs(I.steer) <= 1) || n > b.length) return { bad: 'tape' };
    for (let i = f & 15; i > 0; i--) { if (++steps > MAX) return { bad: 'long' }; T += DT; c.save(); c.step(DT); const g = r.step(c, T); if (g?.last) return { t: g.t, T, steps, k: r.k }; } }
  return { t: null, T, steps, k: r.k, of: C.gates.length, p: c.p };
}
