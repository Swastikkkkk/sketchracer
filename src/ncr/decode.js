// Reads one baked tile of the real city (tools/ncr/bake.py). Coordinates come out in metres, x east, z south, from India Gate.
export const TS = 1024;
export async function fetchTile(url) { const r = await fetch(url); if (!r.ok) throw new Error('tile ' + r.status); const b = new Uint8Array(await r.arrayBuffer()); const raw = b[0] === 0x1f && b[1] === 0x8b ? new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()) : b; return decode(raw.buffer); }
// what grows: greenness 0 to 15 on a 8 m grid (Sentinel-2), and every tree crown the canopy height map shows
export async function fetchGreen(url, ix, iz) {
  const r = await fetch(url); if (!r.ok) return null; const b = new Uint8Array(await r.arrayBuffer()), a = b[0] === 0x1f && b[1] === 0x8b ? new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()) : b, n = a[0] | a[1] << 8 | a[2] << 16, nd = new Uint8Array(128 * 128), p = new Float32Array(n * 3); for (let i = 0; i < 8192; i++) { nd[i * 2] = a[4 + i] >> 4; nd[i * 2 + 1] = a[4 + i] & 15; }
  let z = 0; const o = 4 + 8192; for (let i = 0; i < n; i++) { z += a[o + i] << 8 | a[o + n + i]; p[i * 3] = ix * TS + ((a[o + 2 * n + i] << 8 | a[o + 3 * n + i]) + .5) / 2; p[i * 3 + 1] = a[o + 4 * n + i]; p[i * 3 + 2] = iz * TS + (z + .5) / 2; } return { nd, t: { n, p } };
}
export function decode(buf) {
  const dv = new DataView(buf); if (dv.getUint32(0, true) !== 0x3152434e) throw new Error('not a tile'); const ix = dv.getInt16(4, true), iz = dv.getInt16(6, true); let o = 8; const next = (T) => { const n = dv.getUint32(o, true); const a = new T(buf.slice(o + 4, o + 4 + n)); o += 4 + n; return a; };
  const cx = ix * TS + TS / 2, cz = iz * TS + TS / 2, dem = Float32Array.from(next(Int16Array), (v) => v / 10), ground = next(Uint8Array), text = JSON.parse(new TextDecoder().decode(next(Uint8Array)));
  const nv = next(Uint8Array), hh = next(Uint8Array), type = next(Uint8Array), bn = next(Uint16Array), bx = next(Int16Array), bz = next(Int16Array), dx = next(Int16Array), dz = next(Int16Array);
  const rc = next(Uint8Array), rf = next(Uint8Array), rw = next(Uint8Array), rn = next(Uint16Array), rk = next(Uint8Array), rd = next(Uint8Array), ra = next(Uint32Array), rb = next(Uint32Array), gx = next(Int16Array), gz = next(Int16Array), gh = next(Uint8Array);
  const tx = next(Int16Array), tz = next(Int16Array), th = next(Uint8Array), px = next(Int16Array), pz = next(Int16Array), lt = next(Uint8Array), ln = next(Uint8Array), lx = next(Int16Array), lz = next(Int16Array);
  // buildings: ring start index plus flat vertices
  const nb = nv.length, start = new Uint32Array(nb + 1); for (let i = 0; i < nb; i++) start[i + 1] = start[i] + nv[i]; const bp = new Float32Array(start[nb] * 2); for (let i = 0, d = 0; i < nb; i++) { let x = bx[i], z = bz[i], k = start[i]; bp[k * 2] = cx + x / 10; bp[k * 2 + 1] = cz + z / 10; for (let j = 1; j < nv[i]; j++, d++) { x += dx[d]; z += dz[d]; k++; bp[k * 2] = cx + x / 10; bp[k * 2 + 1] = cz + z / 10; } }
  const nr = rk.length, rs = new Uint32Array(nr + 1); for (let i = 0; i < nr; i++) rs[i + 1] = rs[i] + rk[i]; const rp = new Float32Array(rs[nr] * 3); for (let i = 0; i < rs[nr]; i++) { rp[i * 3] = cx + gx[i] / 10; rp[i * 3 + 1] = gh[i] / 10; rp[i * 3 + 2] = cz + gz[i] / 10; }
  const nl = ln.length, ls = new Uint32Array(nl + 1); for (let i = 0; i < nl; i++) ls[i + 1] = ls[i] + ln[i]; const lp = new Float32Array(ls[nl] * 2); for (let i = 0; i < ls[nl]; i++) { lp[i * 2] = cx + lx[i] / 10; lp[i * 2 + 1] = cz + lz[i] / 10; }
  const nt = tx.length, tp = new Float32Array(nt * 3); for (let i = 0; i < nt; i++) { tp[i * 3] = cx + tx[i] / 10; tp[i * 3 + 1] = th[i]; tp[i * 3 + 2] = cz + tz[i] / 10; }
  const np = px.length, pp = new Float32Array(np * 2); for (let i = 0; i < np; i++) { pp[i * 2] = cx + px[i] / 10; pp[i * 2 + 1] = cz + pz[i] / 10; }
  return { ix, iz, cx, cz, dem, ground, names: text.n, est: text.e || [], o: text.o || [], keep: text.k || [], b: { n: nb, start, p: bp, h: Float32Array.from(hh, (v) => v / 2), type, name: bn }, r: { n: nr, start: rs, p: rp, cls: rc, fl: rf, w: Float32Array.from(rw, (v) => v / 10), name: rn, deg: rd, a: ra, b: rb }, t: { n: nt, p: tp }, poi: { n: np, p: pp, name: text.p, cat: text.c }, rail: { n: nl, start: ls, p: lp, kind: lt } };
}
