// "Beat my lap" links. The time is the sender's word, so it is shown to the friend who opens the link and never on a board.
import { createClient } from 'npm:@supabase/supabase-js@2';
const db = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
const OK = /^https:\/\/(www\.)?sketchracer\.com$|^https:\/\/sketchracer-[a-z0-9-]+\.vercel\.app$|^http:\/\/localhost:\d+$/;
const hash = async (s: string) => [...new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s)))].map((x) => x.toString(16).padStart(2, '0')).join('');
const clean = (s: unknown, n: number) => [...String(s ?? '').normalize('NFKC').replace(/[\p{C}\u200b-\u200f\u2028-\u202e<>"`\\]/gu, '').replace(/\p{M}{3,}/gu, '').replace(/\s+/g, ' ').trim()].slice(0, n).join('').trim();
class No extends Error { constructor(public code: string, public status = 400) { super(code); } }
// words that stay off a public board, English and Hindi. ANY: wherever they stand, also spelt with digits or spaces. WORD: only as a word of their own, because ordinary names hold them
const ANY = /fuck|fuk+(er|ing)|bullshit|bitch|cunt|nigg(a|e)|faggot|whore|slut|dildo|penis|vagina|pussy|porn|rapist|hitler|ch(u+|oo+)ti?ya|mad[ae]rchod|b(eh|he|ah)[ae]?n?chod|bh?o+sd|bhosad|gaandu|randi(ke|baaz)|jhaa?tu|jhant|haraa?mzad|kutt[ei]ya|chinaal|hijd[ae]/, WORD = /^(shit|shitty|sex|sexy|rape|raped|cock|dick|tits|cum|fag|nazi|anal|anus|arse|ass|asshole|boobs?|mc|bc|bkl|mkc|tmkc|gandu|randi|gand|gaand|lund|lodu|loda|loday|lauda|laude|lavda|lavde|lawda|lawde|chut|choot|tatti|kutta|kutti|kamina|kamini|harami|haraami|chakka|chamar|bhangi|bhadwa|bhadwe|bsdk|jhat|laudu)$/;
const leet: Record<string, string> = { '0': 'o', '1': 'i', '3': 'e', '4': 'a', '5': 's', '7': 't', '@': 'a', $: 's', '!': 'i' };
export const rude = (s: string) => { const t = s.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase().replace(/[013457@$!]/g, (c) => leet[c]), j = t.replace(/[^\p{L}]/gu, ''); return ANY.test(j) || ANY.test(j.replace(/(.)\1+/g, '$1')) || t.split(/[^\p{L}]+/u).some((w) => WORD.test(w)) || /https?:|www\.|[a-z0-9]{3,}\.(com|in|net|org|xyz|me|io)\b/.test(s.toLowerCase()) || /\d{6,}/.test(s.replace(/[\s-]/g, '')); }; // nor links and phone numbers
const seen = new Map<string, number[]>(); const flood = (ip: string, n: number) => { const t = Date.now(), L = (seen.get(ip) || []).filter((x) => t - x < 6e4); L.push(t); seen.set(ip, L); if (seen.size > 5000) seen.clear(); return L.length > n; };
const ABC = 'abcdefghjkmnpqrstuvwxyz23456789', newCode = () => [...crypto.getRandomValues(new Uint8Array(8))].map((x) => ABC[x % ABC.length]).join('');
async function make(b: any, src: string) {
  if (typeof b.track !== 'string' || !/^([a-z]{3,16}|x1[A-Za-z0-9_-]{26,1400}(\.[\p{L}\p{N} '\-]{0,20})?)$/u.test(b.track) || typeof b.light !== 'string' || !/^[a-z]{2,12}$/.test(b.light) || typeof b.car !== 'string' || !/^[a-z]{2,16}$/.test(b.car) || !Number.isInteger(b.ms) || b.ms < 10000 || b.ms > 1200000 || typeof b.g !== 'string' || b.g.length < 100 || b.g.length > 120000 || !/^[A-Za-z0-9+/=]+$/.test(b.g) || !Array.isArray(b.a) || b.a.length !== 8 || !b.a.every((x: unknown) => Number.isInteger(x) && Math.abs(x as number) < 1e6)) throw new No('bad');
  const { count } = await db.from('sr_challenge').select('code', { count: 'exact', head: true }).eq('src', src).gt('at', new Date(Date.now() - 864e5).toISOString()); if ((count || 0) >= 200) throw new No('busy', 429);
  let name = clean(b.name, 14) || 'A friend'; if (rude(name)) name = 'A friend'; const [id, tn] = b.track.split('.'), track = tn && rude(tn) ? id : b.track;
  if (Math.random() < .02) await db.from('sr_challenge').delete().lt('seen', new Date(Date.now() - 180 * 864e5).toISOString()); // nobody has opened it for half a year
  for (let i = 0; i < 3; i++) { const code = newCode(), { error } = await db.from('sr_challenge').insert({ code, track, light: b.light, car: b.car, ms: b.ms, name, a: b.a, g: b.g, src }); if (!error) return { code }; if (error.code !== '23505') throw error; }
  throw new No('busy', 503);
}
async function read(code: string, card: boolean) {
  if (!/^[a-z0-9]{5,12}$/.test(code)) throw new No('gone', 404); const { data, error } = await db.from('sr_challenge').select(card ? 'track,light,car,ms,name' : 'track,light,car,ms,name,a,g,opens').eq('code', code).maybeSingle(); if (error) throw error; if (!data) throw new No('gone', 404); const d = data as any;
  if (!card) { await db.from('sr_challenge').update({ opens: d.opens + 1, seen: new Date().toISOString() }).eq('code', code); delete d.opens; } return d;
}
Deno.serve(async (req) => {
  const o = req.headers.get('origin') || '', H: Record<string, string> = { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', Vary: 'Origin', 'Access-Control-Allow-Origin': OK.test(o) ? o : 'https://www.sketchracer.com', 'Access-Control-Allow-Headers': 'content-type', 'Access-Control-Allow-Methods': 'GET, POST, OPTIONS', 'Access-Control-Max-Age': '86400' };
  const out = (b: unknown, status = 200) => new Response(JSON.stringify(b), { status, headers: H }), ip = (req.headers.get('x-forwarded-for') || '').split(',')[0].trim();
  try { if (req.method === 'OPTIONS') return new Response(null, { headers: H }); const u = new URL(req.url); if (flood(ip, 120)) throw new No('busy', 429); if (req.method === 'GET') return out(await read(u.searchParams.get('code') || '', u.searchParams.has('card'))); if (req.method !== 'POST') throw new No('bad', 405);
    return out(await make(await req.json().catch(() => ({})), await hash('src:' + ip + new Date().toISOString().slice(0, 7)))); }
  catch (e) { if (e instanceof No) return out({ error: e.code }, e.status); console.error(e); return out({ error: 'offline' }, 500); }
});
