// The campus with everything solid in place, put together from the baked tiles exactly as the browser does it (src/ncr/worker.js and view.js), for driving runs again
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { decode } from '../src/ncr/decode.js'; import { index, trunks, City } from '../src/ncr/city.js'; import { place } from '../src/ncr/lmtile.js'; import { build } from '../src/ncr/mesh.js';
const un = (f) => { const b = zlib.gunzipSync(fs.readFileSync(f)); return b.buffer.slice(b.byteOffset, b.byteOffset + b.length); }, json = (f) => JSON.parse(fs.readFileSync(f)), TS = 1024;
export const TREES = [1300, 2600, 4200, 5200]; // how many trees a tile may have, by graphics quality: their trunks are solid
export function city(root, trees) {
  const D = path.join(root, 'public/muj'), LM = Object.values(json(D + '/lm/index.json').lm).map((l) => ({ ...l, hide: l.hide || [] })), PAINT = json(D + '/paint.json'), C = new City(), X = [...json(D + '/extra.json').fence, ...json(D + '/clutter.json').fence]; C.R = 1700;
  for (const f of fs.readdirSync(D).filter((f) => /^-?\d+_-?\d+\.bin$/.test(f))) {
    const raw = decode(un(`${D}/${f}`)); let nd = null; if (fs.existsSync(`${D}/v/${f}`)) { const a = new Uint8Array(un(`${D}/v/${f}`)), n = a[0] | a[1] << 8 | a[2] << 16, p = new Float32Array(n * 3), o = 8196; nd = new Uint8Array(16384); for (let i = 0; i < 8192; i++) { nd[i * 2] = a[4 + i] >> 4; nd[i * 2 + 1] = a[4 + i] & 15; } let z = 0; for (let i = 0; i < n; i++) { z += a[o + i] << 8 | a[o + n + i]; p[i * 3] = raw.ix * TS + ((a[o + 2 * n + i] << 8 | a[o + 3 * n + i]) + .5) / 2; p[i * 3 + 1] = a[o + 4 * n + i]; p[i * 3 + 2] = raw.iz * TS + (z + .5) / 2; } raw.t = { n, p }; }
    const t = index(place(raw, LM)); t.paint = PAINT[t.ix + '_' + t.iz]; t.sandy = true; const m = build(t, nd, trees); trunks(t); t.fence = [...m.fence]; for (const [a, b, c, e] of X) if (Math.floor((a + c) / 2 / TS) === t.ix && Math.floor((b + e) / 2 / TS) === t.iz) t.fence.push(a - t.cx, b - t.cz, c - t.cx, e - t.cz); C.tiles.set(t.ix + '_' + t.iz, t);
  }
  return C;
}
