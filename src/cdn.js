// The big files (land, cars, sound, streets) come from jsDelivr, which mirrors this repository and stands close to most people. Some networks reach the host of the page at a few kilobytes a second only.
// Whatever it cannot give within five seconds is fetched from our own host, as before. Loaded first in the page and in every worker
const SHA = __SHA__, L = self.location;
if (SHA && !/^(localhost|127\.)/.test(L.hostname)) {
  const raw = self.fetch.bind(self), CDN = `https://cdn.jsdelivr.net/gh/Swastikkkkk/sketchracer@${SHA}/public`; let bad = 0;
  self.fetch = async (u, o = {}) => {
    if (bad > 2 || typeof u !== 'string' || (o.method && o.method !== 'GET') || o.cache === 'no-store') return raw(u, o); const U = new URL(u, L.href); if (U.origin !== L.origin || !/^\/(a|ncr|muj)\/.+\.\w+$/.test(U.pathname)) return raw(u, o);
    const c = new AbortController(), stop = () => c.abort(); if (o.signal?.aborted) stop(); o.signal?.addEventListener('abort', stop); const t = setTimeout(stop, 5000);
    try { const r = await raw(CDN + U.pathname, { ...o, signal: c.signal, credentials: 'omit' }); clearTimeout(t); if (r.ok) { bad = 0; return r; } bad++; } catch (e) { clearTimeout(t); if (o.signal?.aborted) throw e; bad++; }
    return raw(u, o);
  };
}
