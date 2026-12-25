// The board of the daily circuit. Nothing sent by a player is believed: the controls of the lap go to /api/replay, which drives it again, and the time it finds is the one stored.
import { createClient } from 'npm:@supabase/supabase-js@2';
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
const CHECK = 'https://www.sketchracer.com/api/replay', OK = /^https:\/\/(www\.)?sketchracer\.com$|^http:\/\/localhost:\d+$/;
const today = () => new Date(Date.now() + 5.5 * 36e5).toISOString().slice(0, 10), before = (d: string) => new Date(Date.parse(d) - 864e5).toISOString().slice(0, 10);
const hash = async (s: string) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map((x) => x.toString(16).padStart(2, '0')).join('');
const nameKey = (s: string) => s.normalize('NFKC').toLowerCase().replace(/\s+/g, ' ').trim();
class No extends Error { constructor(public code: string, public status = 400) { super(code); } }
const must = <T>(r: { data: T; error: unknown }) => { if (r.error) throw r.error; return r.data; };
async function start(b: any, owner: string) {
  if (b.day !== today()) throw new No('day'); const since = new Date(Date.now() - 36e5).toISOString();
  const { count } = await db.from('sr_starts').select('id', { count: 'exact', head: true }).eq('owner', owner).gt('at', since); if ((count || 0) > 240) throw new No('busy', 429);
  return { run: must(await db.from('sr_starts').insert({ day: b.day, owner }).select('id').single())!.id };
}
async function lap(b: any, owner: string) {
  if (typeof b.tape !== 'string' || b.tape.length > 700000 || typeof b.run !== 'string' || !/^[0-9a-f-]{36}$/.test(b.run)) throw new No('bad');
  const name = String(b.name || '').normalize('NFKC').replace(/[\p{C}\u200b-\u200f\u2028-\u202e]/gu, '').replace(/\s+/g, ' ').trim().slice(0, 16), key = nameKey(name); if (!key) throw new No('name');
  const S = must(await db.from('sr_starts').select('*').eq('id', b.run).maybeSingle()); if (!S || S.owner !== owner || S.day !== b.day) throw new No('run');
  // a run begun before midnight may still finish a little after it
  if (b.day !== today() && !(b.day === before(today()) && Date.now() + 5.5 * 36e5 - Date.parse(today()) < 20 * 6e4)) throw new No('day');
  const N = must(await db.from('sr_names').select('owner').eq('name_key', key).maybeSingle()); if (N && N.owner !== owner) throw new No('taken', 409);
  const r = await fetch(CHECK, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ day: b.day, sim: b.sim, tape: b.tape }) }), j = await r.json().catch(() => ({})); if (!r.ok) throw new No(j.code || (r.status >= 500 ? 'offline' : 'bad'), r.status >= 500 ? 502 : r.status);
  if (!j.ms) throw new No('nolap'); const wall = Date.now() - Date.parse(S.at); if (j.sim_ms > wall + 4000) throw new No('fast'); // more driving than there was time for: it was not driven live
  if (!N) { const { error } = await db.from('sr_names').insert({ name_key: key, name, owner }); if (error) throw new No('taken', 409); }
  const H = await hash(b.tape), had = must(await db.from('sr_runs').select('ms').eq('day', b.day).eq('name_key', key).maybeSingle());
  if (!had || j.ms < had.ms) { const { error } = await db.from('sr_runs').upsert({ day: b.day, name_key: key, name, owner, ms: j.ms, start_id: b.run, tape: b.tape, tape_hash: H, sim_ms: j.sim_ms, wall_ms: Math.min(wall, 2e9), at: new Date().toISOString() }, { onConflict: 'day,name_key' }); if (error) throw error.code === '23505' ? new No('copy', 409) : error; }
  return { ms: j.ms };
}
async function board(day: string, name: string) {
  if (!/^\d{4}-\d\d-\d\d$/.test(day)) throw new No('day'); const q = () => db.from('sr_runs').select('id', { count: 'exact', head: true }).eq('day', day);
  const [top, all, me] = await Promise.all([db.from('sr_runs').select('name,ms').eq('day', day).order('ms').order('at').limit(20), q(), name ? db.from('sr_runs').select('ms').eq('day', day).eq('name_key', nameKey(name)).maybeSingle() : null]);
  let rank = null; if (me?.data) rank = ((await q().lt('ms', me.data.ms)).count || 0) + 1; return { top: must(top), players: all.count || 0, rank };
}
Deno.serve(async (req) => {
  const o = req.headers.get('origin') || '', H: Record<string, string> = { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', Vary: 'Origin', 'Access-Control-Allow-Origin': OK.test(o) ? o : 'https://www.sketchracer.com', 'Access-Control-Allow-Headers': 'content-type', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Max-Age': '86400' };
  const out = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status, headers: H });
  try { if (req.method === 'OPTIONS') return new Response(null, { headers: H }); const u = new URL(req.url); if (req.method === 'GET') return out(await board(u.searchParams.get('day') || '', u.searchParams.get('name') || ''));
    const b = await req.json().catch(() => ({})); if (typeof b.key !== 'string' || !/^[0-9a-f]{48}$/.test(b.key)) throw new No('key'); const owner = await hash('sr:' + b.key); if (b.do === 'start') return out(await start(b, owner)); if (b.do === 'lap') return out(await lap(b, owner)); throw new No('bad'); }
  catch (e) { if (e instanceof No) return out({ error: e.code, code: e.code }, e.status); console.error(e); return out({ error: 'offline', code: 'offline' }, 500); }
});
