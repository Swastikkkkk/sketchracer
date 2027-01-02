// The big files (land, cars, sound, streets) come from jsDelivr, which mirrors this repository and stands close to most people. Some networks reach the host of the page at a few kilobytes a second only.
// Whatever it cannot give within five seconds is fetched from our own host, as before. Loaded first in the page and in every worker
const SHA = __SHA__, L = self.location;
if (SHA && !/^(localhost|127\.)/.test(L.hostname)) {
  const raw = self.fetch.bind(self), CDN = `https://cdn.jsdelivr.net/gh/Swastikkkkk/sketchracer@${SHA}/public`; let bad = 0;
  self.fetch = async (u, o = {}) => {
    // three.js hands over a Request, not an address: both count. A part of a file (Range) is left to our own host
    const R = u instanceof Request ? u : null, how = (k) => o[k] ?? R?.[k], from = how('signal'); if (bad > 2 || (how('method') || 'GET').toUpperCase() !== 'GET' || how('cache') === 'no-store' || new Headers(how('headers') || {}).has('range')) return raw(u, o);
    let U; try { U = new URL(R ? R.url : u, L.href); } catch { return raw(u, o); } if (U.origin !== L.origin || !/^\/(a|ncr|muj)\/.+\.\w+$/.test(U.pathname)) return raw(u, o);
    const c = new AbortController(), stop = () => c.abort(); if (from?.aborted) stop(); from?.addEventListener('abort', stop); const t = setTimeout(stop, 5000);
    try { const r = await raw(CDN + U.pathname, { ...o, signal: c.signal, credentials: 'omit' }); clearTimeout(t); if (r.ok) { bad = 0; return r; } bad++; } catch (e) { clearTimeout(t); if (from?.aborted) throw e; bad++; }
    return raw(u, o);
  };
}
