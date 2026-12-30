import { trackById } from '../src/game/tracks.js';
import '../src/game/draw.js'; // hand-drawn tracks are read through it
export const fmt = (t) => `${Math.floor(t / 60)}:${(t % 60).toFixed(3).padStart(6, '0')}`;
export const get = async (code) => { if (!/^[a-z0-9]{5,12}$/.test(code)) return null; const r = await fetch(`https://oceaylrebzflgyxfjqfb.supabase.co/functions/v1/sr-challenge?card&code=${code}`, { signal: AbortSignal.timeout(6000) }); return r.ok ? r.json() : null; };
export const trackName = (id) => { const n = trackById(id).name; return n === 'Your circuit' ? 'A hand-drawn track' : n; };
