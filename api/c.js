// The page behind a challenge link: the game itself, with the title and picture that a chat app shows for it. If anything here fails the friend still gets the game.
import { fmt, get, trackName } from './_challenge.js';
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
export default async function handler(req, res) {
  const host = req.headers['x-forwarded-host'] || req.headers.host, code = String(req.query.code || ''), base = `https://${host}`; let html;
  try { const r = await fetch(base + '/index.html', { headers: req.headers.cookie ? { cookie: req.headers.cookie } : {} }); if (!r.ok) throw new Error('index ' + r.status); html = await r.text(); } catch (e) { console.error(e); res.statusCode = 302; res.setHeader('Location', '/'); return res.end(); }
  const c = await get(code).catch(() => null);
  if (c) {
    const title = esc(`Can you beat ${c.name}? ${fmt(c.ms / 1000)}`), text = esc(`${trackName(c.track)}, same car, same weather. Race ${c.name}’s ghost in your browser.`), img = `${base}/api/card?code=${code}`;
    const set = (k, v) => { html = html.replace(new RegExp(`(<meta (?:property|name)="${k}" content=")[^"]*`), (_, a) => a + v); };
    html = html.replace(/<title>[^<]*/, () => '<title>' + title); set('og:title', title); set('twitter:title', title); set('description', text); set('og:description', text); set('twitter:description', text); set('og:image', img); set('twitter:image', img); set('og:url', `${base}/c/${code}`);
  }
  html = html.replace('</head>', '<meta name="robots" content="noindex"></head>');
  res.setHeader('Content-Type', 'text/html; charset=utf-8'); res.setHeader('Cache-Control', c ? 'public, max-age=0, s-maxage=600' : 'no-store'); res.end(html);
}
