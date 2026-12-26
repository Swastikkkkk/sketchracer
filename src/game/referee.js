// Talks to the checker (supabase/functions/sr-daily). A run is announced when it starts; a new best lap is sent as the controls that drove it, and the server drives it again.
import { SIM } from './replay.js';
const URL_ = 'https://oceaylrebzflgyxfjqfb.supabase.co/functions/v1/sr-daily', KEY = 'skgt_driver';
// this browser's own key: whoever first puts a name on the board keeps it
export const me = () => { let k = null; try { k = localStorage.getItem(KEY); if (!k) { k = [...crypto.getRandomValues(new Uint8Array(24))].map((x) => x.toString(16).padStart(2, '0')).join(''); localStorage.setItem(KEY, k); } } catch {} return k; };
const call = async (body) => { const r = await fetch(URL_, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...body, key: me(), sim: SIM }) }), j = await r.json().catch(() => ({})); if (!r.ok) throw Object.assign(new Error(j.error || 'offline'), { code: j.code || 'offline' }); return j; };
export const pack = async (b) => { const z = new Uint8Array(await new Response(new Blob([b]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer()); let s = ''; for (let i = 0; i < z.length; i += 8192) s += String.fromCharCode(...z.subarray(i, i + 8192)); return btoa(s); };
export const board = (day, name = '') => fetch(`${URL_}?day=${day}&name=${encodeURIComponent(name)}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
export class Referee {
  constructor(emit) { this.emit = emit; this.q = Promise.resolve(); }
  start(day, name) { this.day = day; this.name = name; this.last = null; this.id = call({ do: 'start', day }).then((r) => r.run, () => null); }
  lap(bytes, t) { this.last = { run: this.id, day: this.day, bytes, t }; if (this.name) this.send(); }
  // laps go one after the other, and only the newest best matters
  send(name = this.name) { const L = this.last; this.name = name; if (!L || !name) return this.q; return this.q = this.q.then(async () => { if (L !== this.last || L.done) return; this.emit({ check: { day: L.day, t: L.t, state: 'checking' } }); try { const run = await L.run; if (!run) throw Object.assign(new Error('offline'), { code: 'offline' }); const r = await call({ do: 'lap', run, day: L.day, name, tape: await pack(L.bytes) }); L.done = true; this.emit({ check: { day: L.day, t: r.ms / 1000, state: 'ok' }, posted: Date.now() }); } catch (e) { this.emit({ check: { day: L.day, t: L.t, state: 'no', code: e.code || 'offline' } }); } }); }
}
