import '../cdn.js';
// Fetches and meshes tiles, and sweeps the sun shadow of the whole neighbourhood.
import { fetchTile, fetchGreen, TS } from './decode.js'; import { build, buffers, nearCell, cut, quarter } from './mesh.js'; import { index, trunks } from './city.js'; import { place } from './lmtile.js';
let LM = [], PAINT = {}; const HM = new Map(), NEAR = new Map(), N = 1024, S = 2;
self.onmessage = async ({ data }) => {
  if (data.lm) { LM = data.lm; return; }
  if (data.paint) { PAINT = data.paint; return; }
  if (data.drop) { HM.delete(data.drop); NEAR.delete(data.drop); return; }
  if (data.cell != null) { const B = NEAR.get(data.key)?.[data.cell], g = B?.length ? nearCell(B) : null; self.postMessage({ near: g, key: data.key, cell: data.cell }, g ? buffers(g) : []); return; }
  if (data.sun) { const o = shadow(data); self.postMessage({ shadow: o, x: data.x, z: data.z }, [o.buffer]); return; }
  try { const [ix, iz] = data.key.split('_').map(Number), [raw, sat, gr] = await Promise.all([fetchTile(data.url), satellite(data.sat), fetchGreen(data.green, ix, iz).catch(() => null)]); if (gr) raw.t = gr.t; const t = index(place(raw, LM)); t.paint = PAINT[data.key]; t.sandy = data.sandy; t.delhi = data.delhi; t.fold = data.fold; const m = build(t, gr?.nd, data.trees); cut(m.street); cut(m.metro); if (data.sandy) m.cells = quarter(m.cells); trunks(t); m.sat = sat; if (sat) for (let i = 0; i < 16384; i++) sat[i * 4 + 3] = gr ? gr.nd[i] * 17 : 90; NEAR.set(data.key, m.near); delete m.near; HM.set(data.key, { h: m.hm, cx: t.cx, cz: t.cz, l: m.lamps.slice() }); delete m.hm; self.postMessage({ key: data.key, t, m }, buffers([t, m])); } catch (e) { self.postMessage({ key: data.key, err: String(e.stack || e) }); }
};
// true ground and roof colours of a tile, 8 m to the pixel
async function satellite(url) { try { const r = await fetch(url); if (!r.ok) return null; const b = await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none' }), c = new OffscreenCanvas(128, 128).getContext('2d'); c.drawImage(b, 0, 0); return new Uint8Array(c.getImageData(0, 0, 128, 128).data.buffer); } catch { return null; } }
// r: height above the ground up to which the shadow of something taller reaches, half metres. b: light from street lamps
function shadow({ sun, x, z, night }) {
  const H = new Float32Array(N * N), c4 = night ? 4 : 1, out = new Uint8Array(N * N * c4), x0 = x - N * S / 2, z0 = z - N * S / 2;
  for (const t of HM.values()) { const ox = Math.round((t.cx - TS / 2 - x0) / S), oz = Math.round((t.cz - TS / 2 - z0) / S); for (let j = Math.max(0, -oz); j < Math.min(512, N - oz); j++) for (let i = Math.max(0, -ox), e = Math.min(512, N - ox); i < e; i++) H[(j + oz) * N + i + ox] = t.h[j * 512 + i] / 2; }
  const Z = Math.abs(sun[2]) > Math.abs(sun[0]), a = Z ? sun[2] : sun[0], b = Z ? sun[0] : sun[2], hl = Math.hypot(sun[0], sun[2]) || 1e-3, dl = S * Math.hypot(1, b / a), drop = dl * sun[1] / hl, sh = b / Math.abs(a), T = new Float32Array(N * N), at = (r, c) => (Z ? r * N + c : c * N + r);
  for (let k = 1; k < N; k++) { const r = a > 0 ? N - 1 - k : k, p = a > 0 ? r + 1 : r - 1; for (let c = 0; c < N; c++) { const q = c + sh, i = Math.floor(q), f = q - i; if (i < 0 || i >= N - 1) continue; const u = at(p, i), v = at(p, i + 1), A = Math.max(T[u], H[u]), B = Math.max(T[v], H[v]); T[at(r, c)] = Math.max(0, A * (1 - f) + B * f - drop); } }
  for (let i = 0; i < N * N; i++) out[i * c4] = Math.min(255, T[i] * 2);
  if (night) for (const t of HM.values()) for (let k = 0; k < t.l.length; k += 6) { const cx = (t.cx + t.l[k] + t.l[k + 3] * 3 - x0) / S, cz = (t.cz + t.l[k + 2] + t.l[k + 4] * 3 - z0) / S, R = 9; if (cx < -R || cz < -R || cx > N + R || cz > N + R) continue; for (let j = Math.max(0, Math.ceil(cz - R)); j <= Math.min(N - 1, cz + R); j++) for (let i = Math.max(0, Math.ceil(cx - R)); i <= Math.min(N - 1, cx + R); i++) { const d = ((i - cx) ** 2 + (j - cz) ** 2) / (R * R); if (d < 1) { const q = (j * N + i) * 4 + 2; out[q] = Math.min(255, out[q] + 190 * (1 - d) ** 2); } } }
  return out;
}
