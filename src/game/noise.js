// Small deterministic value-noise toolkit. No three.js here so physics and tests can run in node.
import * as DM from './dm.js';
export const clamp = (x, a, b) => (x < a ? a : x > b ? b : x);
export const lerp = (a, b, t) => a + (b - a) * t;
export const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const damp = (a, b, k, dt) => lerp(a, b, 1 - DM.exp(-k * dt));
export function rng(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6d2b79f5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
function hash(x, y, s) { let h = Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(s, 1274126177); h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; }
export function vnoise(x, y, s = 0) {
  const xi = Math.floor(x), yi = Math.floor(y), fx = x - xi, fy = y - yi;
  const u = fx * fx * fx * (fx * (fx * 6 - 15) + 10), v = fy * fy * fy * (fy * (fy * 6 - 15) + 10);
  const a = hash(xi, yi, s), b = hash(xi + 1, yi, s), c = hash(xi, yi + 1, s), d = hash(xi + 1, yi + 1, s);
  return (a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v) * 2 - 1;
}
export function fbm(x, y, oct = 5, s = 0) { let a = 0.5, f = 0, n = 0; for (let i = 0; i < oct; i++) { f += a * vnoise(x, y, s + i * 17); n += a; a *= 0.5; const t = x * 1.62 - y * 1.18; y = x * 1.18 + y * 1.62; x = t; } return f / n; }
export function ridged(x, y, oct = 5, s = 0) { let a = 0.5, f = 0, n = 0, w = 1; for (let i = 0; i < oct; i++) { let v = 1 - Math.abs(vnoise(x, y, s + i * 13)); v *= v; f += a * v * w; n += a; w = clamp(v * 1.6, 0, 1); a *= 0.5; const t = x * 1.62 - y * 1.18; y = x * 1.18 + y * 1.62; x = t; } return f / n; }

// Loading in small bites: long work asks due() now and then and awaits rest() when it is time to let the page draw, play sound and answer a click
let bite = 0; const port = typeof MessageChannel === 'undefined' || typeof document === 'undefined' ? null : new MessageChannel(), queue = []; if (port) port.port1.onmessage = () => { bite = performance.now(); queue.shift()?.(); };
export const due = () => performance.now() - bite > 14;
export const rest = () => new Promise((r) => { if (!port) return r(); queue.push(r); port.port2.postMessage(0); });
