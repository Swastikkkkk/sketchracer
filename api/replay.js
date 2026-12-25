// Drives a daily lap again from its controls and says how long it really took. POST { day, sim, tape: base64 of gzip }
import fs from 'node:fs'; import path from 'node:path'; import zlib from 'node:zlib'; import { SIM, build, replay } from '../src/game/replay.js'; import { trackById } from '../src/game/tracks.js';
const root = process.cwd(), read = (p) => fs.readFileSync(path.join(root, p)), R = JSON.parse(read('api/_land/range.json')), months = {}, tracks = new Map();
export const heights = (land) => { const b = read(`api/_land/${land}.bin`), n = b.length / 2, [lo, hi] = R[land], k = (hi - lo) / 8191, F = new Float32Array(n); for (let i = 0; i < n; i++) F[i] = lo + (b[i * 2] | b[i * 2 + 1] << 8) * k; return F; };
export const dayOf = (d) => (months[d.slice(0, 7)] ||= JSON.parse(read(`public/a/daily/${d.slice(0, 7)}.json`))).find((x) => x.d === d);
export function check(day, bytes) { const D = dayOf(day); if (!D) return { bad: 'day' }; let t = tracks.get(day); if (!t) { t = build({ track: D.t }, heights(trackById(D.t).land)); if (tracks.size > 3) tracks.clear(); tracks.set(day, t); } return replay(t, D.c, D.w ?? 1, bytes); }
export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({ error: 'post only' });
  try { const { day, sim, tape } = req.body || {}; if (sim !== SIM) return res.status(409).json({ error: 'old version', code: 'old' }); if (!/^\d{4}-\d\d-\d\d$/.test(day) || typeof tape !== 'string' || tape.length > 700000) return res.status(400).json({ error: 'bad request' });
    const b = zlib.gunzipSync(Buffer.from(tape, 'base64'), { maxOutputLength: 3e6 }), r = check(day, b); if (r.bad) return res.status(400).json({ error: 'bad tape', code: 'bad' }); const good = r.laps.filter((l) => l.ok).map((l) => l.t); return res.status(200).json({ ms: good.length ? Math.round(Math.min(...good) * 1000) : null, sim_ms: Math.round(r.T * 1000), laps: r.laps.length }); }
  catch (e) { return res.status(400).json({ error: 'bad tape', code: 'bad' }); }
}
