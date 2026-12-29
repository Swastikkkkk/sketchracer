// Circuits people draw. A drawing goes in as rough points in metres, comes out as a loop a car can race on, and is packed into a short code that is the circuit's id:
// everything that takes a track id (races, ghosts, rooms, links) takes it. Pure maths, no DOM.
//   x1 <land> <relief> <points, two characters each for x and z> [. name]
import * as DM from './dm.js';
import { TRACKS, useDrawn } from './tracks.js';
const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_', IX = Object.fromEntries([...A].map((c, i) => [c, i])), Q = 2048 / 4096;
export const LIM = 940; // metres from the middle the road may reach
export const LANDS = TRACKS.map((t) => ({ id: t.id, name: { valdorna: 'Alpine forest', costa: 'Sea cliffs', redrock: 'Desert canyon', kurogane: 'Autumn mountains', nordfjell: 'Snow', varrich: 'Highland moor' }[t.id], light: t.light }));
export const RELIEF = [['Flat', .22], ['Rolling', .6], ['Mountain', 1]];
const base = (i) => TRACKS[i] || TRACKS[0], D = (a, b) => DM.hypot(a[0] - b[0], a[1] - b[1]);
export const clean = (s) => String(s || '').replace(/[^\p{L}\p{N} '\-]/gu, '').replace(/\s+/g, ' ').trimStart().slice(0, 20);
export const isDrawn = (id) => /^x1[A-Za-z0-9_-]{26,1400}(\.|$)/.test(String(id || ''));
export const bare = (id) => String(id).split('.')[0]; // the circuit without its name: what times are kept under
export const keyOf = (id) => { if (!isDrawn(id)) return id; let h = 2166136261, g = 5381; for (const c of bare(id)) { h = Math.imul(h ^ c.charCodeAt(0), 16777619); g = Math.imul(g, 33) ^ c.charCodeAt(0); } return 'x' + (h >>> 0).toString(36) + (g >>> 0).toString(36); };

// ---- loops
export function even(p, n) { const m = p.length, c = [0]; for (let i = 0; i < m; i++) c.push(c[i] + D(p[i], p[(i + 1) % m])); const L = c[m], o = []; let j = 0; for (let i = 0; i < n; i++) { const s = L * i / n; while (c[j + 1] < s) j++; const t = (s - c[j]) / Math.max(1e-6, c[j + 1] - c[j]), a = p[j], b = p[(j + 1) % m]; o.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); } return o; }
export const lengthOf = (p) => p.reduce((s, q, i) => s + D(q, p[(i + 1) % p.length]), 0);
const cross = (a, b, c, d) => { const o = (p, q, r) => (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0]); return o(a, b, c) * o(a, b, d) < 0 && o(c, d, a) * o(c, d, b) < 0; };
// a loop that crosses itself is untied by turning one of its halves round, crossing after crossing
function untie(p) { const n = p.length; let k = 0; for (let g = 0; g < 400; g++) { let hit = null; for (let i = 0; i < n && !hit; i++) for (let j = i + 2; j < n; j++) { if (i === 0 && j === n - 1) continue; if (cross(p[i], p[i + 1], p[j], p[(j + 1) % n])) { hit = [i, j]; break; } } if (!hit) return k; k++; const [i, j] = hit; const mid = p.slice(i + 1, j + 1).reverse(); for (let q = 0; q < mid.length; q++) p[i + 1 + q] = mid[q]; } return -1; }
const radius = (a, b, c) => { const u = D(a, b), v = D(b, c), w = D(a, c), s = Math.abs((b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])); return s < 1e-6 ? 1e6 : u * v * w / (2 * s); };
// keep to the land: inside the map, off the sea, round the lake
function ashore(q, d) { q[0] = Math.max(-LIM, Math.min(LIM, q[0])); q[1] = Math.max(-LIM, Math.min(LIM, q[1])); if (d.sea) q[1] = Math.min(q[1], d.sea.d - 78); if (d.lake) { const l = d.lake, dx = q[0] - l.x, dz = (q[1] - l.z) * 1.15, r = DM.hypot(dx, dz) || 1, R = l.r * 1.02 + 34; if (r < R) { q[0] = l.x + dx / r * R; q[1] = l.z + dz / r * R / 1.15; } } return q; }
const RM = 17, GAP = 46, STEP = 8;
function relax(p, d, turns, fix) {
  const n = p.length, near = Math.ceil(150 / STEP); for (let g = 0; g < turns; g++) {
    // corners tighter than a hairpin open up
    for (let i = 0; i < n; i++) { const a = p[(i - 2 + n) % n], b = p[i], c = p[(i + 2) % n], r = radius(a, b, c); if (r < RM * 1.25) { const k = Math.min(.5, .5 * (RM * 1.25 / r - 1) + .12); for (const [j, w] of [[i, 1], [(i + 1) % n, .5], [(i - 1 + n) % n, .5]]) { if (fix?.[j]) continue; const u = p[(j - 1 + n) % n], v = p[(j + 1) % n]; p[j][0] += ((u[0] + v[0]) / 2 - p[j][0]) * k * w; p[j][1] += ((u[1] + v[1]) / 2 - p[j][1]) * k * w; } } }
    // pieces of road that run too close push each other away
    const H = new Map(), C = GAP; p.forEach((q, i) => { const k = Math.floor(q[0] / C) + ',' + Math.floor(q[1] / C); (H.get(k) || H.set(k, []).get(k)).push(i); }); const mv = p.map(() => [0, 0, 0]);
    for (let i = 0; i < n; i++) { const X = Math.floor(p[i][0] / C), Z = Math.floor(p[i][1] / C); for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const j of H.get((X + a) + ',' + (Z + b)) || []) { if (j <= i) continue; let s = j - i; s = Math.min(s, n - s); if (s < near) { // the two arms of a hairpin may be closer
              if (s < 6 || D(p[i], p[j]) > Math.min(GAP, s * STEP * .60)) continue; } const e = D(p[i], p[j]) || .1, w = s < near ? Math.min(GAP, s * STEP * .60) : GAP; if (e >= w) continue; const f = (w - e) / 2 * .55 / e, dx = (p[i][0] - p[j][0]) * f, dz = (p[i][1] - p[j][1]) * f; mv[i][0] += dx; mv[i][1] += dz; mv[i][2]++; mv[j][0] -= dx; mv[j][1] -= dz; mv[j][2]++; } }
    mv.forEach(([x, z, c], i) => { if (!c || fix?.[i]) return; p[i][0] += x / c; p[i][1] += z / c; });
    if (g % 3 === 0) for (let i = 0; i < n; i++) { if (fix?.[i]) continue; const u = p[(i - 1 + n) % n], v = p[(i + 1) % n]; p[i][0] += ((u[0] + v[0]) / 2 - p[i][0]) * .22; p[i][1] += ((u[1] + v[1]) / 2 - p[i][1]) * .22; }
    p.forEach((q, i) => !fix?.[i] && ashore(q, d)); }
  return p;
}
// what is wrong with a loop, in words for the player, or null
export function trouble(p) { const n = p.length; if (lengthOf(p) < 800) return 'Too short to race. Draw it bigger.'; for (let i = 0; i < n; i++) for (let j = i + 2; j < n; j++) { if (i === 0 && j === n - 1) continue; if (cross(p[i], p[i + 1], p[j], p[(j + 1) % n])) return 'The road is too tangled there. Try a simpler shape.'; } let t = 0; const near = Math.ceil(170 / STEP); for (let i = 0; i < n; i++) for (let j = i + near; j < n && n - j + i >= near; j++) if (D(p[i], p[j]) < 25) t++; return t ? 'Two parts of the road touch. Give them more room.' : null; }
// rough drawing -> { pts: closed loop, 8 m apart, starting at the line, length, fixed: how many crossings were untied } or { bad }
export function shape(raw, land) {
  const d = base(land); let p = raw.map((q) => [+q[0], +q[1]]).filter((q, i, a) => !i || D(q, a[i - 1]) > 2); if (p.length < 6) return { bad: 'Draw a loop: one line that ends near where it began.' };
  let L = lengthOf(p); if (L < 300) return { bad: 'That is very small. Draw a bigger loop.' }; if (L > 11000) return { bad: 'That is over 11 km. Draw a shorter loop.' };
  if (L < 1100) { const c = p.reduce((s, q) => [s[0] + q[0] / p.length, s[1] + q[1] / p.length], [0, 0]), k = 1100 / L; p = p.map((q) => [c[0] + (q[0] - c[0]) * k, c[1] + (q[1] - c[1]) * k]); L = 1100; }
  p.forEach((q) => ashore(q, d)); p = even(p, Math.round(lengthOf(p) / STEP)); for (let k = 0; k < 2; k++) p = p.map((q, i) => { const a = p[(i - 1 + p.length) % p.length], b = p[(i + 1) % p.length]; return [(a[0] + 2 * q[0] + b[0]) / 4, (a[1] + 2 * q[1] + b[1]) / 4]; }); // the hand's tremble
  const fixed = untie(p); if (fixed < 0) return { bad: 'Too many crossings to untangle. Try a simpler loop.' };
  const turn = (k) => { for (let i = 0; i < k; i++) { relax(p, d, 24); p = even(p, Math.max(100, Math.round(lengthOf(p) / STEP))); } }; turn(7); if (untie(p)) turn(4);
  // the start: the straightest stretch, with room for the pits on its right
  const n = p.length, W = Math.min(Math.round(n * .16), Math.round(250 / STEP)), back = Math.round(W * .32); let best = 0, bs = 1e9; for (let i = 0; i < n; i++) { const a = p[(i - back + n) % n], b = p[(i + W - back) % n], l = D(a, b) || 1, ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l; let s = 0; for (let k = 0; k <= W; k++) { const q = p[(i - back + k + n) % n]; s = Math.max(s, Math.abs((q[0] - a[0]) * uz - (q[1] - a[1]) * ux)); } let c = 0; for (let k = 2; k <= W - 2; k += 3) { const q = p[(i - back + k + n) % n], x = q[0] - uz * 46, z = q[1] + ux * 46; for (let j = 0; j < n; j += 2) { let g = Math.abs(j - (i - back + k)); g = Math.min(g % n, n - (g % n)); if (g > 8 && DM.hypot(p[j][0] - x, p[j][1] - z) < 40) { c++; break; } } for (const [o, w, r] of [[86, .3, 34], [-62, .25, 30]]) { const X = q[0] - uz * o, Z = q[1] + ux * o; for (let j = 0; j < n; j += 2) { let g = Math.abs(j - (i - back + k)); g = Math.min(g % n, n - (g % n)); if (g > 8 && DM.hypot(p[j][0] - X, p[j][1] - Z) < r) { c += w; break; } } } if (d.sea && z > d.sea.d - 60) c++; if (d.lake && DM.hypot(x - d.lake.x, z - d.lake.z) < d.lake.r) c++; } s += c * 9; if (s < bs) { bs = s; best = i; } }
  p = p.slice(best).concat(p.slice(0, best)); { // and it is ironed flat
    const a = p[(n - back) % n], b = p[W - back], fix = new Array(n).fill(false), l = D(a, b) || 1; let t = 0; for (let k = 0; k <= W; k++) { const i = (n - back + k) % n, u = k / W, e = Math.min(1, Math.min(k, W - k) / 3); p[i] = [p[i][0] + (a[0] + (b[0] - a[0]) * u - p[i][0]) * e, p[i][1] + (a[1] + (b[1] - a[1]) * u - p[i][1]) * e]; fix[i] = true; } relax(p, d, 60, fix); }
  const bad = trouble(p); return bad ? { bad, pts: p } : { pts: p, length: lengthOf(p), fixed };
}

// ---- the code
export function encode(pts, land, relief, name = '') { // fewer points on the straights, more in the corners
  const n = pts.length, keep = []; let last = -9; for (let i = 0; i < n; i++) { const r = Math.min(radius(pts[(i - 2 + n) % n], pts[i], pts[(i + 2) % n]), radius(pts[(i - 1 + n) % n], pts[(i + 1) % n], pts[(i + 3) % n])), g = r < 40 ? 1 : r < 90 ? 2 : r < 260 ? 4 : 7; if (i - last >= g) { keep.push(pts[i]); last = i; } } if (keep.length > 4 && D(keep[0], keep[keep.length - 1]) < STEP * .8) keep.pop();
  let o = 'x1' + A[land] + A[relief]; for (const q of keep) for (const v of q) { const k = Math.max(0, Math.min(4095, Math.round(v / Q) + 2048)); o += A[k >> 6] + A[k & 63]; } name = clean(name).trim(); return name ? o + '.' + name : o; }
// points that are already chosen, packed as they are
export const trackCode = (pts, land, relief, name) => { let o = 'x1' + A[land] + A[relief]; for (const q of pts) for (const v of q) { const k = Math.max(0, Math.min(4095, Math.round(v / Q) + 2048)); o += A[k >> 6] + A[k & 63]; } return o + '.' + clean(name).trim(); };
const cache = new Map();
export function decode(id) {
  id = String(id); if (cache.has(id)) return cache.get(id); if (!isDrawn(id)) return null; const c = bare(id), li = IX[c[2]], re = IX[c[3]], b = TRACKS[li], n = (c.length - 4) / 4; if (!b || !RELIEF[re] || n < 6 || n % 1 || n > 360) return null; const P = []; for (let i = 0; i < n; i++) { const g = (k) => ((IX[c[k]] << 6 | IX[c[k + 1]]) - 2048) * Q, x = g(4 + i * 4), z = g(6 + i * 4); if (!(Math.abs(x) <= LIM + 60 && Math.abs(z) <= LIM + 60)) return null; P.push([x, z]); }
  // centripetal curve through the kept points
  const path = [], m = P.length; for (let i = 0; i < m; i++) { const [a, p, q, e] = [P[(i - 1 + m) % m], P[i], P[(i + 1) % m], P[(i + 2) % m]], t1 = Math.sqrt(D(a, p)) || .1, t2 = t1 + (Math.sqrt(D(p, q)) || .1), t3 = t2 + (Math.sqrt(D(q, e)) || .1), s = Math.max(1, Math.round(D(p, q) / 3)); for (let k = 0; k < s; k++) { const t = t1 + (t2 - t1) * k / s, v = [0, 1].map((w) => { const A1 = a[w] * (t1 - t) / t1 + p[w] * t / t1, A2 = p[w] * (t2 - t) / (t2 - t1) + q[w] * (t - t1) / (t2 - t1), A3 = q[w] * (t3 - t) / (t3 - t2) + e[w] * (t - t2) / (t3 - t2), B1 = A1 * (t2 - t) / t2 + A2 * t / t2, B2 = A2 * (t3 - t) / (t3 - t1) + A3 * (t - t1) / (t3 - t1); return B1 * (t2 - t) / (t2 - t1) + B2 * (t - t1) / (t2 - t1); }); path.push(v); } }
  const L = lengthOf(path); if (L < 700 || L > 14000) return null; const name = clean(id.slice(c.length + 1)).trim(), def = { ...b, id, base: b.id, land: 'b_' + b.id, relief: RELIEF[re][1], li, re, drawn: true, name: name || 'Your circuit', place: LANDS[li].name, blurb: `Drawn by hand, ${LANDS[li].name.toLowerCase()}.`, path, pts: null }; if (cache.size > 60) cache.clear(); cache.set(id, def); return def;
}
export const rename = (id, name) => { const n = clean(name).trim(); return bare(id) + (n ? '.' + n : ''); };
// the same loop driven the other way, same start
export const flip = (pts) => [pts[0], ...pts.slice(1).reverse()];
// a new part, drawn from one place on the loop to another, takes the place of what lay between
export function patch(pts, raw, R = 60) { const n = pts.length, at = (q) => { let b = -1, e = R; pts.forEach((p, i) => { const s = D(p, q); if (s < e) { e = s; b = i; } }); return b; }, i = at(raw[0]), j = at(raw[raw.length - 1]); if (i < 0 || j < 0 || i === j || lengthOf(raw) < 90) return null; const go = (a, b) => { const o = []; for (let k = a; k !== b; k = (k + 1) % n) o.push(pts[k]); o.push(pts[b]); return o; }, f = (j - i + n) % n; /* the shorter side goes */ return f <= n / 2 ? [...raw, ...go(j, i)] : [...go(i, j), ...raw.slice().reverse()]; }
// a circuit out of thin air
export function invent(land, R = Math.random) { for (let t = 0; t < 40; t++) { const n = 7 + Math.floor(R() * 6), a0 = R() * 6.3, d = base(land), cz = d.sea ? -230 : 0, S = 360 + R() * 330, raw = []; for (let i = 0; i < n; i++) { const a = a0 + (i + (R() - .5) * .55) / n * 6.2832, r = S * (.42 + R() * .78); raw.push([DM.cos(a) * r * 1.15, cz + DM.sin(a) * r * .9]); } const o = shape(even(raw, 220).map((q, i, A2) => { let x = 0, z = 0; for (let k = -4; k <= 4; k++) { const v = A2[(i + k + 220) % 220]; x += v[0] / 9; z += v[1] / 9; } return [x, z]; }), land); if (!o.bad && o.length > 1700) return o; } return null; }
useDrawn(decode);
