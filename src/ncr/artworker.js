import { soilLayers } from './soilpaint.js'; import { paint } from './bloompaint.js';
self.onmessage = ({ data: k }) => { try { const r = k === 'soil' ? soilLayers() : paint(); self.postMessage({ r }, k === 'soil' ? [r.buffer] : [...new Set(r.map((m) => m.data.buffer))]); } catch (e) { self.postMessage({ err: String(e.message || e) }); } };
