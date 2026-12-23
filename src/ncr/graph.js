// The street graph used for navigation (tools/ncr/graph.py). The through roads of the whole region come in one file; the small streets of a 6 km square are added when a route starts or ends there.
export const G = 256, GN = 400; // snapping grid: metres and cells per side
export const CLS = 15, ONE = 16, LINK = 32, BRIDGE = 64, RING = 128;
export const inflate = async (b) => (b[0] === 0x1f && b[1] === 0x8b ? new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()) : b);
const un = (v) => (v & 1 ? -(v + 1) / 2 : v / 2), grow = (a, n) => { if (a.length >= n) return a; const b = new a.constructor(Math.max(n, Math.ceil(a.length * 1.5))); b.set(a); return b; };
class Col { constructor(b) { this.b = b; this.i = 0; } u() { const b = this.b; let v = 0, s = 1, c; do { c = b[this.i++]; v += (c & 127) * s; s *= 128; } while (c > 127); return v; } z() { return un(this.u()); } }
const cellOf = (x, z) => Math.max(0, Math.min(GN - 1, Math.floor(z / G) + GN / 2)) * GN + Math.max(0, Math.min(GN - 1, Math.floor(x / G) + GN / 2));
// edge e runs from a to b. Half edge 2e is that way, 2e + 1 the way back. head and next chain the half edges a car may take out of a node
export class Graph {
  constructor(bytes) {
    const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.length); if (dv.getUint32(0) !== 0x534b4748) throw new Error('not a street graph'); const n = dv.getUint32(4, true), h = this.h = JSON.parse(new TextDecoder().decode(bytes.subarray(8, 8 + n))); this.names = h.names; this.have = new Set();
    this.x = new Int32Array(h.n); this.z = new Int32Array(h.n); this.head = new Int32Array(h.n).fill(-1); this.ne = 0; this.np = 0; this.ng = 0; const E = 150000; this.a = new Int32Array(E); this.b = new Int32Array(E); this.f = new Uint8Array(E); this.name = new Uint16Array(E); this.len = new Float32Array(E); this.t0 = new Float32Array(E); this.t1 = new Float32Array(E); this.s = new Uint32Array(E + 1); this.next = new Int32Array(E * 2); this.px = new Int32Array(E * 4); this.pz = new Int32Array(E * 4); this.gh = new Int32Array(GN * GN).fill(-1); this.ge = new Int32Array(E * 2); this.gn = new Int32Array(E * 2); this.add(bytes.subarray(8 + n), 0);
  }
  add(bytes, base) {
    const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.length); if (dv.getUint32(0) !== 0x534b4731) throw new Error('not a street graph part'); const n = dv.getUint32(4, true), m = dv.getUint32(8, true), M = this.h.m; let o = 12; const col = () => { const l = dv.getUint32(o, true), c = new Col(bytes.subarray(o + 4, o + 4 + l)); o += 4 + l; return c; }; const [X, Z, A, B, F, N, K, U, V] = Array.from({ length: 9 }, col);
    for (let i = 0, x = 0, z = 0; i < n; i++) { x += X.z(); z += Z.z(); this.x[base + i] = x; this.z[base + i] = z; }
    for (const k of ['a', 'b', 'f', 'name', 'len', 't0', 't1']) this[k] = grow(this[k], this.ne + m); this.s = grow(this.s, this.ne + m + 1); this.next = grow(this.next, (this.ne + m) * 2); let la = 0, lm = 0; const total = this.np + m * 2 + U.b.length; this.px = grow(this.px, total); this.pz = grow(this.pz, total);
    for (let i = 0; i < m; i++) {
      const e = this.ne++; let a, b, v = A.u(), k = v & 3; if (k === 0) { la += un(v >>> 2); a = base + la; } else a = lm += un(v >>> 2); const own = k === 0; v = B.u(); k = v & 3; if (k === 0) b = base + un(v >>> 2) + (own ? a - base : la); else b = lm += un(v >>> 2);
      const f = this.f[e] = F.b[i]; this.a[e] = a; this.b[e] = b; this.name[e] = N.u(); let c = K.u(), x = this.x[a], z = this.z[a], q = this.np; this.s[e] = q; const px = this.px, pz = this.pz; px[q] = x; pz[q++] = z; while (c--) { x += U.z(); z += V.z(); px[q] = x; pz[q++] = z; } if (k === 2) { this.x[b] = x; this.z[b] = z; } else { px[q] = this.x[b]; pz[q++] = this.z[b]; } this.s[e + 1] = this.np = q;
      let L = 0; const s = this.s[e]; for (let j = s + 1; j < q; j++) L += Math.hypot(px[j] - px[j - 1], pz[j] - pz[j - 1]); this.len[e] = L; this.t0[e] = this.lean(s, q, 1); this.t1[e] = this.lean(s, q, -1);
      this.next[e * 2] = this.head[a]; this.head[a] = e * 2; if (!(f & ONE)) { this.next[e * 2 + 1] = this.head[b]; this.head[b] = e * 2 + 1; }
      let was = -1; for (let j = s + 1; j < q; j++) { const dx = px[j] - px[j - 1], dz = pz[j] - pz[j - 1], st = Math.max(1, Math.ceil(Math.hypot(dx, dz) / 100)); for (let t = 0; t <= st; t++) { const g = cellOf(px[j - 1] + dx * t / st, pz[j - 1] + dz * t / st); if (g === was) continue; was = g; if (this.ng >= this.ge.length) { this.ge = grow(this.ge, this.ng + 1); this.gn = grow(this.gn, this.ng + 1); } this.ge[this.ng] = e; this.gn[this.ng] = this.gh[g]; this.gh[g] = this.ng++; } }
    }
  }
  // which way the street points at one of its ends, always in the direction a to b, taken over its first 14 m
  lean(s, q, d) { const px = this.px, pz = this.pz; let i = d > 0 ? s : q - 1; const x = px[i], z = pz[i], end = d > 0 ? q - 1 : s; let j = i; do j += d; while (j !== end && Math.hypot(px[j] - x, pz[j] - z) < 14); return Math.atan2((pz[j] - z) * d, (px[j] - x) * d); }
  out(h) { return h & 1 ? this.t1[h >> 1] + Math.PI : this.t0[h >> 1]; } // heading when setting off along a half edge
  into(h) { return h & 1 ? this.t0[h >> 1] + Math.PI : this.t1[h >> 1]; } // heading on reaching its end
  end(h) { return h & 1 ? this.a[h >> 1] : this.b[h >> 1]; }
  // names of the local files around a point that are not loaded yet
  want(x, z, R) { const C = this.h.cell, o = []; for (let i = Math.floor((x - R) / C); i <= Math.floor((x + R) / C); i++) for (let j = Math.floor((z - R) / C); j <= Math.floor((z + R) / C); j++) { const k = i + '_' + j; if (this.h.cells[k] && !this.have.has(k)) o.push(k); } return o; }
  // the streets near a point, nearest first: { e, d, f: metres from a, x, z, th: heading a to b }
  near(x, z, R, max = 11) {
    const O = new Map(), r = Math.ceil(R / G); for (let j = -r; j <= r; j++) for (let i = -r; i <= r; i++) for (let k = this.gh[cellOf(x + i * G, z + j * G)]; k >= 0; k = this.gn[k]) { const e = this.ge[k]; if (O.has(e) || (this.f[e] & CLS) > max) continue; let bd = 1e9, b = null, run = 0; for (let q = this.s[e] + 1; q < this.s[e + 1]; q++) { const ax = this.px[q - 1], az = this.pz[q - 1], ux = this.px[q] - ax, uz = this.pz[q] - az, L = Math.hypot(ux, uz); if (!L) continue; const f = Math.max(0, Math.min(1, ((x - ax) * ux + (z - az) * uz) / (L * L))), d = Math.hypot(x - ax - ux * f, z - az - uz * f); if (d < bd) { bd = d; b = { e, d, f: run + L * f, x: ax + ux * f, z: az + uz * f, th: Math.atan2(uz, ux) }; } run += L; } O.set(e, b); }
    return [...O.values()].filter((b) => b && b.d <= R).sort((a, b) => a.d - b.d);
  }
}
