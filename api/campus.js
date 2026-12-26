// Drives a campus race again from its controls and says how long it really took. POST { race, car, trees, sim, tape: base64 of gzip }
import zlib from 'node:zlib'; import { city, TREES } from './_city.js'; import { CSIM, raceById, replay } from '../src/ncr/race.js'; import { CARS } from '../src/game/cars.js';
const kept = new Map(), streets = (k) => { let c = kept.get(k); if (!c) { if (kept.size > 1) kept.delete(kept.keys().next().value); kept.set(k, (c = city(process.cwd(), TREES[k]))); } return c; };
export default async function handler(req, res) {
  if (req.method === 'GET') { try { return res.status(200).json({ ok: true, streets: streets(1).tiles.size }); } catch (e) { console.error(e); return res.status(500).json({ error: 'no streets' }); } } // is the campus in reach of the checker
  if (req.method !== 'POST') return res.status(405).json({ error: 'post only' });
  try { const { race, car, trees, sim, tape } = req.body || {}, D = raceById(race); if (sim !== CSIM) return res.status(409).json({ error: 'old version', code: 'old' }); if (!D || !CARS.some((c) => c.id === car) || !(trees in TREES) || typeof tape !== 'string' || tape.length > 400000) return res.status(400).json({ error: 'bad request', code: 'bad' });
    const r = replay(streets(+trees), D, car, zlib.gunzipSync(Buffer.from(tape, 'base64'), { maxOutputLength: 2e6 })); if (r.bad || r.t == null) return res.status(400).json({ error: 'not finished', code: 'bad' }); return res.status(200).json({ ms: Math.round(r.t * 1000), sim_ms: Math.round(r.T * 1000) }); }
  catch (e) { console.error(e?.message); return res.status(400).json({ error: 'bad tape', code: 'bad' }); }
}
