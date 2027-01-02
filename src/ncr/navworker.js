import '../cdn.js';
// Route finding off the main thread. One graph for the whole visit, local files as they are needed.
import { Graph, inflate } from './graph.js'; import { plan } from './route.js';
let G, GB; const get = async (u) => { let e; for (let i = 0; i < 3; i++) { try { const r = await fetch(u); if (!r.ok) throw new Error('graph ' + r.status); return await inflate(new Uint8Array(await r.arrayBuffer())); } catch (q) { e = q; await new Promise((r) => setTimeout(r, 400 * (i + 1))); } } throw e; };
let line = Promise.resolve(), last = 0; self.onmessage = ({ data }) => { last = data.id; line = line.then(() => run(data)); };
async function run({ id, base, v = 1, from, to }) {
  if (id !== last) return self.postMessage({ id, late: true }); // a newer question is waiting
  try { if (GB !== base) { GB = base; G = null; } const g = await (G ||= get(base + 'graph.bin?v=' + v).then((b) => new Graph(b)).catch((e) => { G = null; throw e; })); if (!from) return self.postMessage({ id, r: null }); const need = (w) => Promise.all(w.map(async (k) => { const b = await get(`${base}graph/${k}.bin?v=${v}`); if (!g.have.has(k)) { g.add(b, g.h.cells[k][0]); g.have.add(k); } })); const t = performance.now(), r = await plan(g, from, to, need); if (r) r.ms = performance.now() - t; self.postMessage({ id, r }, r ? [r.pts.buffer, r.cum.buffer, r.time.buffer] : []); } catch (e) { self.postMessage({ id, err: String(e?.message || e) }); }
}
