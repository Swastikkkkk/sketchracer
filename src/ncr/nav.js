// Navigation while driving: follows the car along the route, counts down to the next turn and finds a new way when the driver leaves the old one. No three.js in here.
import { pointAt } from './route.js'; import { PLACE, dataURL } from './places.js';
let wk, seq = 0; const open = new Map(), BASE = () => new URL(dataURL(), location.href).href;
// ask the worker for a route. Resolves to null when a newer question came first (late) or no road leads there
export function findRoute(from, to) {
  if (!wk) { wk = new Worker(new URL('./navworker.js', import.meta.url), { type: 'module' }); wk.onmessage = ({ data }) => { const q = open.get(data.id); open.delete(data.id); if (data.err) q?.[1](new Error(data.err)); else q?.[0](data.late ? undefined : data.r); }; }
  const id = ++seq, p = (o) => o && { x: o.x, z: o.z, a: o.a ?? null, roomy: !!o.roomy }; return new Promise((ok, no) => { open.set(id, [ok, no]); wk.postMessage({ id, base: BASE(), v: PLACE.gv, from: p(from), to: p(to) }); });
}
const OFF = 45, wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2));
export class Nav {
  constructor(find = findRoute) { this.find = find; this.end(); }
  end() { this.dest = this.route = this.step = null; this.ver = (this.ver || 0) + 1; this.busy = false; this.s = 0; this.d = 0; this.left = 0; this.secs = 0; this.toStep = 0; this.lost = this.back = 0; this.pace = 1; this.failed = false; this.k = 0; this.loop = 0; }
  // dest: { name, x, z, roomy }. route: one the map screen already found, or nothing to look for it from the car
  go(dest, route, car) { this.end(); this.dest = dest; if (route) this.take(route); else if (car) this.reroute(car); }
  take(r) { this.route = r; this.loop = r.loop || 0; this.ver++; this.s = 0; this.i = 0; this.k = 0; this.lost = this.back = 0; this.left = r.len; this.secs = r.secs; this.step = r.steps[0]; this.toStep = this.step.d; this.failed = false; }
  get on() { return !!this.route; }
  reroute(car) {
    if (this.busy || !this.dest) return; this.busy = true; this.wait = 3; const v = this.ver, l = Math.hypot(car.v[0], car.v[2]), a = l > 3 && car.vf > 0 ? Math.atan2(car.v[2], car.v[0]) : Math.atan2(car.R[8], car.R[2]); this.find({ x: car.p[0], z: car.p[2], a }, this.dest).then((r) => { if (v !== this.ver) return; this.busy = false; if (r) this.take(r); else if (r === null) { this.failed = true; this.wait = 8; } }, (e) => { console.warn('route', e.message); if (v === this.ver) { this.busy = false; this.failed = true; this.wait = 6; } });
  }
  // where the car is on the line. Looks around the last place first, so a road that comes back beside itself does not confuse it
  locate(x, z, tx, tz, all) {
    const R = this.route, P = R.pts, C = R.cum, n = C.length, s0 = this.s; let i = all ? 1 : Math.max(1, this.i - 6), best = 1e9; while (!all && i > 1 && C[i] > s0 - 50) i--; const to = all ? 1e9 : s0 + 320;
    for (; i < n && C[i - 1] <= to; i++) { const ax = P[i * 2 - 2], az = P[i * 2 - 1], ux = P[i * 2] - ax, uz = P[i * 2 + 1] - az, L = Math.hypot(ux, uz) || 1e-3, f = Math.max(0, Math.min(1, ((x - ax) * ux + (z - az) * uz) / (L * L))), ex = x - ax - ux * f, ez = z - az - uz * f, d = Math.hypot(ex, ez), s = C[i - 1] + (C[i] - C[i - 1]) * f, c = (ux * tx + uz * tz) / L, q = d + (1 - c) * 7 + (all ? 0 : Math.abs(s - s0) * .03); if (q < best) { best = q; this.i = i; this._s = s; this._d = d; this._c = c; this._g = ex * uz - ez * ux > 0 ? -1 : 1; } }
    this.s = this._s; this.d = this._d; this.along = this._c; this.side = this._g; // side: 1 when the car is right of the line
  }
  // called every frame, works ten times a second. Returns 'arrived' once
  update(car, dt) {
    if (!this.dest) return; this.t = (this.t || 0) + dt; if (this.wait > 0) this.wait -= dt; if (this.t < .1) return; const h = this.t; this.t = 0; if (!this.route) { if (!this.busy && !(this.wait > 0)) this.reroute(car); return; }
    const R = this.route, x = car.p[0], z = car.p[2], v = Math.hypot(car.v[0], car.v[2]), l = Math.hypot(car.R[2], car.R[8]) || 1, m = v > 3, tx = m ? car.v[0] / v : car.R[2] / l, tz = m ? car.v[2] / v : car.R[8] / l, was = this.s; this.locate(x, z, tx, tz, false); if (this.d > OFF && (this.k = (this.k + 1) % 5) === 0) { const s = this.s, i = this.i, d = this.d; this.locate(x, z, tx, tz, true); if (this.d > 22 || this.along < .5) { this.s = s; this.i = i; this.d = d; } }
    let lap = null; if (this.loop) { if (Math.abs(this.s - was) > 260) this.cut = true; if (this.s >= this.loop) { this.over = this.s - this.loop; this.s -= this.loop; this.i = Math.max(1, this.i - R.n1); this.ver++; lap = 'lap'; } }
    const S = R.steps; let k = 0; while (k < S.length - 1 && S[k].end < this.s - 2) k++; this.step = S[k]; this.next = S[k + 1] || null; this.toStep = Math.max(0, this.step.d - this.s); this.left = Math.max(0, (this.loop || R.len) - this.s);
    if (this.s < 18 && this.along < .72 && this.step.d > 20) { const q = pointAt(R, this.s + 14), L = (q[0] - x) * tz - (q[1] - z) * tx > 0; this.next = this.step; const ty = this.along < -.75 ? 'uturn' : L ? 'left' : 'right'; if (this.first?.type !== ty) this.first = { type: ty, d: 0, end: 0, ang: L ? -1.5 : 1.5, name: '' }; this.step = this.first; this.toStep = 0; } // the route sets off to one side of where the car points
    { const C = R.cum, T = R.time, i = this.i, f = (this.s - C[i - 1]) / Math.max(.01, C[i] - C[i - 1]), t = T[i - 1] + (T[i] - T[i - 1]) * f; if (this.s > was && this.s - was < 40 && this._t != null && v > 4) { const e = t - this._t; if (e > 0) this.pace += (Math.max(.4, Math.min(2.2, e / h)) - this.pace) * Math.min(1, h / 45); } this._t = t; this.secs = Math.max(0, R.secs - t) / this.pace; }
    if (this.loop) { this.lost = this.d > OFF ? this.lost + h : 0; if (this.lost > 2.5) this.cut = true; return lap; }
    const e = R.pts.length; if (this.left < 25 && this.d < OFF || Math.hypot(R.pts[e - 2] - x, R.pts[e - 1] - z) < 25 && this.left < 150) return 'arrived';
    this.lost = this.d > OFF ? this.lost + h : 0; this.back = this.along < -.35 && v > 4 && this.toStep > 12 ? this.back + h : 0; if ((this.lost > 2 || this.back > 2) && !this.busy && !(this.wait > 0)) this.reroute(car);
  }
}
// What the route wants from the driver some metres ahead of the car: tx, tz the direction it runs there, x, z the point itself,
// turn the angle from the car's nose to that point (right is positive), d how far the car is off the line and side which way (1 = it is to the right). Null without a route.
const A = {}; export function lookAhead(nav, car, metres, o = A) {
  const R = nav.route; if (!R || nav.d > OFF) return null; const s = Math.min(R.len, nav.s + metres), C = R.cum, P = R.pts; let i = nav.i; while (i < C.length - 1 && C[i] < s) i++; while (i > 1 && C[i - 1] > s) i--; const ux = P[i * 2] - P[i * 2 - 2], uz = P[i * 2 + 1] - P[i * 2 - 1], L = Math.hypot(ux, uz) || 1, f = Math.max(0, Math.min(1, (s - C[i - 1]) / (C[i] - C[i - 1] || 1)));
  o.tx = ux / L; o.tz = uz / L; o.x = P[i * 2 - 2] + ux * f; o.z = P[i * 2 - 1] + uz * f; o.turn = wrap(Math.atan2(o.z - car.p[2], o.x - car.p[0]) - Math.atan2(car.R[8], car.R[2])); o.d = nav.d; o.side = nav.side; o.left = R.len - nav.s; return o;
}
// a baked lap (tools/ncr/laps.mjs) as a route that never ends: two laps in a row, and the car is moved back by one whenever it crosses the line
export function lapRoute(c) { const n = c.pts.length / 2, pts = [...c.pts, ...c.pts.slice(2)], cum = new Float64Array(n * 2 - 1), time = new Float32Array(n * 2 - 1), T = c.time[n - 1]; for (let i = 1; i < cum.length; i++) cum[i] = cum[i - 1] + Math.hypot(pts[i * 2] - pts[i * 2 - 2], pts[i * 2 + 1] - pts[i * 2 - 1]); for (let i = 0; i < time.length; i++) time[i] = i < n ? c.time[i] : T + c.time[i - n + 1]; const L = cum[n - 1]; return { pts: Float64Array.from(pts), cum, time, len: L * 2, secs: T * 2, loop: L, n1: n - 1, streets: [], steps: [...c.steps, ...c.steps.map((s) => ({ ...s, d: s.d + L, end: s.end + L })), { type: 'arrive', d: L * 2, end: L * 2, ang: 0, name: '' }] }; }
let LP; export const laps = () => (LP ||= fetch(BASE() + 'laps.json?v=' + PLACE.v).then((r) => { if (!r.ok) throw new Error('laps ' + r.status); return r.json(); }).catch((e) => { LP = null; throw e; }));
export { pointAt };
