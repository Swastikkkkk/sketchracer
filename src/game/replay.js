// Daily laps are checked by driving them again. The game writes down every control the car was given, step by step, and the server runs the same car on the same circuit
// through the same physics. The time that comes out is the time that counts. No three.js in here: this file runs in the browser and in api/replay.js.
import { Vehicle, DT } from './vehicle.js'; import { Track, GRID, CELL, WORLD } from './track.js'; import { trackById } from './tracks.js'; import { carById } from './cars.js'; import { clamp, lerp, smooth } from './noise.js'; import { bottle } from './bottle.js'; import './draw.js';
export const SIM = 2; // raise when anything in the physics changes, so that an old page is told to reload instead of being refused
const MAX = 240 * 60 * 16; // steps: five laps of the longest day at a crawl
// the same help from the car for everybody; how much the steering is guided stays each driver's own choice
export function level(c, grip) { c.tc = 1; c.sc = 1.35; c.abs = true; c.hs = .27; c.bh = .4; c.gripMul = grip * 1.15; }
export const START = 160;
// everything a car remembers (tyre heat, revs, boost) back to new, so that the lap here and the lap on the server begin the same
const fresh = (a, b) => { for (const k in b) { const v = b[k]; if (k === 'auto') continue; if (typeof v === 'number' || typeof v === 'boolean') a[k] = v; else if (ArrayBuffer.isView(v)) a[k].set(v); else if (Array.isArray(v) && typeof v[0] === 'number') for (let i = 0; i < v.length; i++) a[k][i] = v[i]; } };
export function launch(c, t) { const n = new Vehicle(t, c.car || c.def || c.spec.car); fresh(c, n); n.wh.forEach((w, i) => fresh(c.wh[i], w)); c.place(-START, t.line[t.n - Math.round(START / t.step)], 42); }
export function putBack(c, t) { c.place(c.s, clamp(t.line[c.hint], -4, 4), Math.min(14, c.speed)); }
export const over = (c) => c.off === 4 && c.grounded === 4 && c.edge > 1.6; // all four wheels past the line
// laps as the game counts them. e: { car, lap, sector, prevS, laps }. `cross` is called at the line with the time it was crossed
export function lapStep(e, L, T, cross) { const c = e.car, s = c.s, f = s / L; if (e.prevS === undefined) e.prevS = s; const fwd = e.prevS > L * .8 && s < L * .2, back = e.prevS < L * .2 && s > L * .8; if (e.sector === 0 && f > .3 && f < .5) e.sector = 1; if (e.sector === 1 && f > .62 && f < .85) e.sector = 2; if (back) e.neg = 1; if (fwd) { if (e.neg) e.neg = 0; else if (e.lap === 0 || e.sector === 2) { cross(e, T - clamp(c.s / Math.max(5, c.vf || 0), 0, DT)); e.sector = 0; } } e.prevS = s; }
// ---- writing. One byte says how many steps follow (0 to 15) and which controls changed before them
const Q = 4096; export const round = (I) => { I.steer = Math.round(clamp(I.steer, -1, 1) * Q) / Q; I.throttle = Math.round(clamp(I.throttle, 0, 1) * 255) / 255; I.brake = Math.round(clamp(I.brake, 0, 1) * 255) / 255; I.hand = Math.round(clamp(+I.hand || 0, 0, 1) * 255) / 255; };
export class Tape {
  constructor() { this.b = new Uint8Array(4096); this.n = 0; this.s = this.t = this.k = this.h = 0; this.at = -1; this.steps = 0; this.a = false; this.nos = null; } // nos: null where there is no bottle, else whether the button is down
  put(v) { if (this.n === this.b.length) { const b = new Uint8Array(this.n * 2); b.set(this.b); this.b = b; } this.b[this.n++] = v; }
  step(I) { const s = Math.round(I.steer * Q), t = Math.round(I.throttle * 255), k = Math.round(I.brake * 255), h = Math.round(I.hand * 255), a = !!I.analog; if (a !== this.a) { this.a = a; this.mark(a ? 5 : 6); } if (this.nos !== null && !!I.nos !== this.nos) { this.nos = !!I.nos; this.mark(this.nos ? 7 : 8); } this.steps++;
    if (this.at >= 0 && s === this.s && t === this.t && k === this.k && h === this.h && (this.b[this.at] & 15) < 15) { this.b[this.at]++; return; }
    let f = 1; if (s !== this.s) f |= 16; if (t !== this.t || k !== this.k) f |= 32; if (h !== this.h) f |= 64; this.at = this.n; this.put(f); if (f & 16) { this.put((s + Q) >> 8); this.put((s + Q) & 255); } if (f & 32) { this.put(t); this.put(k); } if (f & 64) this.put(h); this.s = s; this.t = t; this.k = k; this.h = h; }
  mark(c) { this.put(128 | c); this.at = -1; } // 0 put back on the road, 1 gear up, 2 gear down, 3 automatic, 4 manual, 5 stick or touch steering, 6 keys, 7 nitro button down, 8 up
  bytes() { return this.b.slice(0, this.n); }
}
// ---- driving it again. ev: the day. F: the land's heights
export function relief(F, def) { const k = def.relief ?? 1; if (k < 1) { const N = GRID + 1, w = def.water ?? 0, H = WORLD / 2; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const x = i * CELL - H, z = j * CELL - H, q = lerp(k, 1, smooth(640, 1180, Math.max(Math.abs(x), Math.abs(z)))), a = j * N + i; if (F[a] > w) F[a] = w + (F[a] - w) * q; } } return F; }
export function waterOf(def) { const w = new Track({ ...trackById(def.base), id: 'w' }).waterY; return w < -900 ? 0 : w; }
export function build(ev, F) { const def = { ...trackById(ev.track) }; def.water = waterOf(def); def.field = relief(F, def); const t = new Track(def); t.field = null; t.flat = true; return t; }
export function replay(t, car, grip, b) {
  const c = new Vehicle(t, carById(car)); launch(c, t); level(c, grip); const e = { car: c, lap: 0, sector: 2, prevS: t.length - START }, L = t.length, I = c.input, laps = []; I.nos = false; c.nos = 0; let T = 0, t0 = 0, ok = false, steps = 0, n = 0;
  const cross = (_, at) => { if (e.lap > 0) laps.push({ t: at - t0, ok, end: at }); e.lap++; t0 = at; ok = true; };
  while (n < b.length) { const f = b[n++]; if (f & 128) { const k = f & 127; if (k === 0) { putBack(c, t); ok = false; } else if (k === 1) c.shift(1); else if (k === 2) c.shift(-1); else if (k === 3) c.auto = true; else if (k === 4) c.auto = false; else if (k === 5) I.analog = true; else if (k === 6) I.analog = false; else if (k === 7) I.nos = true; else if (k === 8) I.nos = false; else return { bad: 'tape' }; continue; }
    if (f & 16) { I.steer = ((b[n] << 8 | b[n + 1]) - Q) / Q; n += 2; } if (f & 32) { I.throttle = b[n] / 255; I.brake = b[n + 1] / 255; n += 2; } if (f & 64) I.hand = b[n++] / 255; if (!(Math.abs(I.steer) <= 1) || n > b.length) return { bad: 'tape' };
    for (let i = f & 15; i > 0; i--) { if (++steps > MAX) return { bad: 'long' }; bottle(e, I.nos, DT); c.save(); T += DT; c.step(DT); lapStep(e, L, T, cross); if (over(c)) ok = false; if (e.lap > 5) return { laps, T, steps }; } }
  return { laps, T, steps, p: c.p }; }
