import { fetchTile } from './decode.js'; import { build, buffers } from './mesh.js'; import { index } from './city.js';
self.onmessage = async ({ data: { id, url } }) => { try { const t = index(await fetchTile(url)), m = build(t); self.postMessage({ id, t, m }, buffers([t, m])); } catch (e) { self.postMessage({ id, err: String(e.message || e) }); } };
