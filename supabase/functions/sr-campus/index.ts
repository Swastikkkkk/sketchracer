// The board of the campus races. Nothing sent by a player is believed: the controls of the run go to /api/campus, which drives it again, and the time it finds is the one stored.
import { createClient } from 'npm:@supabase/supabase-js@2';
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
const CHECK = 'https://www.sketchracer.com/api/campus', OK = /^https:\/\/(www\.)?sketchracer\.com$|^https:\/\/sketchracer-[a-z0-9-]+\.vercel\.app$|^http:\/\/localhost:\d+$/, RACES = ['muj-tour', 'muj-lap', 'muj-ab1'], NAMES = 5; // names one browser may hold
const hash = async (s: string) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map((x) => x.toString(16).padStart(2, '0')).join('');
const nameKey = (s: string) => s.normalize('NFKC').toLowerCase().replace(/\s+/g, ' ').trim(), clean = (s: unknown, n: number) => [...String(s ?? '').normalize('NFKC').replace(/[\p{C}\u200b-\u200f\u2028-\u202e<>"`\\]/gu, '').replace(/\p{M}{3,}/gu, '').replace(/\s+/g, ' ').trim()].slice(0, n).join('').trim();
class No extends Error { constructor(public code: string, public status = 400) { super(code); } }
const must = <T>(r: { data: T; error: unknown }) => { if (r.error) throw r.error; return r.data; };
// words that stay off a public board, English and Hindi. ANY: wherever they stand, also spelt with digits or spaces. WORD: only as a word of their own, because ordinary names hold them
const ANY = /fuck|fuk+(er|ing)|bullshit|bitch|cunt|nigg(a|e)|faggot|whore|slut|dildo|penis|vagina|pussy|porn|rapist|hitler|ch(u+|oo+)ti?ya|mad[ae]rchod|b(eh|he|ah)[ae]?n?chod|bh?o+sd|bhosad|gaandu|randi(ke|baaz)|jhaa?tu|jhant|haraa?mzad|kutt[ei]ya|chinaal|hijd[ae]/, WORD = /^(shit|shitty|sex|sexy|rape|raped|cock|dick|tits|cum|fag|nazi|anal|anus|arse|ass|asshole|boobs?|mc|bc|bkl|mkc|tmkc|gandu|randi|gand|gaand|lund|lodu|loda|loday|lauda|laude|lavda|lavde|lawda|lawde|chut|choot|tatti|kutta|kutti|kamina|kamini|harami|haraami|chakka|chamar|bhangi|bhadwa|bhadwe|bsdk|jhat|laudu)$/;
const leet: Record<string, string> = { '0': 'o', '1': 'i', '3': 'e', '4': 'a', '5': 's', '7': 't', '@': 'a', $: 's', '!': 'i' };
export const rude = (s: string) => { const t = s.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(/[013457@$!]/g, (c) => leet[c]), j = t.replace(/[^\p{L}]/gu, ''); return ANY.test(j) || ANY.test(j.replace(/(.)\1+/g, '$1')) || t.split(/[^\p{L}]+/u).some((w) => WORD.test(w)) || /https?:|www\.|[a-z0-9]{3,}\.(com|in|net|org|xyz|me|io)\b/.test(s.toLowerCase()) || /\d{6,}/.test(s.replace(/[\s-]/g, '')); }; // nor links and phone numbers
// a whole hostel can sit behind one address, so this only stops a flood
const seen = new Map<string, number[]>(); const flood = (ip: string, n: number) => { const t = Date.now(), L = (seen.get(ip) || []).filter((x) => t - x < 6e4); L.push(t); seen.set(ip, L); if (seen.size > 5000) seen.clear(); return L.length > n; };
async function start(b: any, owner: string) {
  if (!RACES.includes(b.race)) throw new No('bad'); const { count } = await db.from('sr_campus_starts').select('id', { count: 'exact', head: true }).eq('owner', owner).gt('at', new Date(Date.now() - 36e5).toISOString()); if ((count || 0) > 240) throw new No('busy', 429);
  if (Math.random() < .03) await db.from('sr_campus_starts').delete().lt('at', new Date(Date.now() - 2 * 864e5).toISOString());
  return { run: must(await db.from('sr_campus_starts').insert({ race: b.race, owner }).select('id').single())!.id };
}
async function post(b: any, owner: string) {
  if (typeof b.tape !== 'string' || b.tape.length > 400000 || typeof b.run !== 'string' || !/^[0-9a-f-]{36}$/.test(b.run) || typeof b.car !== 'string' || b.car.length > 20) throw new No('bad');
  const name = clean(b.name, 14), key = nameKey(name), course = clean(b.course, 24); if (!key || !/\p{L}/u.test(name)) throw new No('name'); if (!Number.isInteger(b.year) || b.year < 0 || b.year > 6) throw new No('year'); if (rude(name) || rude(course)) throw new No('words');
  const S = must(await db.from('sr_campus_starts').select('*').eq('id', b.run).maybeSingle()); if (!S || S.owner !== owner || S.race !== b.race) throw new No('run'); if (S.tries > 7) throw new No('busy', 429); await db.from('sr_campus_starts').update({ tries: S.tries + 1 }).eq('id', b.run);
  const held = must(await db.from('sr_campus').select('owner').eq('name_key', key).limit(4))!; if (held.some((n) => n.owner !== owner)) throw new No('taken', 409);
  if (!held.length) { const mine = must(await db.from('sr_campus').select('name_key').eq('owner', owner).limit(60))!; if (new Set(mine.map((n) => n.name_key)).size >= NAMES) throw new No('many', 429); }
  const r = await fetch(CHECK, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ race: b.race, car: b.car, trees: b.trees, sim: b.sim, tape: b.tape }) }), j = await r.json().catch(() => ({})); if (!r.ok) throw new No(j.code || (r.status >= 500 ? 'offline' : 'bad'), r.status >= 500 ? 502 : r.status);
  if (!j.ms) throw new No('bad'); if (j.sim_ms > Date.now() - Date.parse(S.at) + 4000) throw new No('fast'); // more driving than there was time for: it was not driven live
  const H = await hash(b.tape), had = must(await db.from('sr_campus').select('ms').eq('race', b.race).eq('name_key', key).maybeSingle()), row = { race: b.race, name_key: key, name, owner, year: b.year, course };
  const { error } = !had || j.ms < had.ms ? await db.from('sr_campus').upsert({ ...row, car: b.car, ms: j.ms, tape: b.tape, tape_hash: H, sim_ms: j.sim_ms, at: new Date().toISOString() }, { onConflict: 'race,name_key' }) : await db.from('sr_campus').update({ name, year: b.year, course }).eq('race', b.race).eq('name_key', key); if (error) throw error.code === '23505' ? new No('copy', 409) : error;
  const best = Math.min(j.ms, had?.ms ?? 1e9), [a, c] = await Promise.all([all(b.race).lt('ms', best), all(b.race)]); return { ms: j.ms, best, rank: (a.count || 0) + 1, players: c.count || 0 };
}
const all = (race: string) => db.from('sr_campus').select('id', { count: 'exact', head: true }).eq('race', race).eq('hidden', false);
async function board(race: string, name: string) {
  if (!RACES.includes(race)) throw new No('bad'); const [top, n, me] = await Promise.all([db.from('sr_campus').select('name,year,course,car,ms').eq('race', race).eq('hidden', false).order('ms').order('at').limit(20), all(race), name ? db.from('sr_campus').select('ms').eq('race', race).eq('hidden', false).eq('name_key', nameKey(name).slice(0, 40)).maybeSingle() : null]);
  let rank = null; if (me?.data) rank = ((await all(race).lt('ms', me.data.ms)).count || 0) + 1; return { top: must(top), players: n.count || 0, rank };
}
Deno.serve(async (req) => {
  const o = req.headers.get('origin') || '', H: Record<string, string> = { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', Vary: 'Origin', 'Access-Control-Allow-Origin': OK.test(o) ? o : 'https://www.sketchracer.com', 'Access-Control-Allow-Headers': 'content-type', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Max-Age': '86400' };
  const out = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status, headers: H }), ip = (req.headers.get('x-forwarded-for') || '').split(',')[0].trim();
  try { if (req.method === 'OPTIONS') return new Response(null, { headers: H }); const u = new URL(req.url); if (req.method === 'GET') return out(await board(u.searchParams.get('race') || '', u.searchParams.get('name') || ''));
    if (flood(ip, 90)) throw new No('busy', 429); const b = await req.json().catch(() => ({})); if (typeof b.key !== 'string' || !/^[0-9a-f]{48}$/.test(b.key)) throw new No('key'); const owner = await hash('sr:' + b.key); if (b.do === 'start') return out(await start(b, owner)); if (b.do === 'post') return out(await post(b, owner)); throw new No('bad'); }
  catch (e) { if (e instanceof No) return out({ error: e.code, code: e.code }, e.status); console.error(e); return out({ error: 'offline', code: 'offline' }, 500); }
});
