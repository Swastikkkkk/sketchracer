// The start page's own drawing pad: draw a loop right there and it opens as a circuit. Until a hand touches it, it shows how
import { useEffect, useRef, useState } from 'react'; import gsap from 'gsap'; import { Icon } from './bits.jsx';
const MAP = (import.meta.env.BASE_URL || '/') + 'a/land/map_valdorna.webp?v=1', d = (p) => 'M' + p.map((q) => q[0].toFixed(0) + ' ' + q[1].toFixed(0)).join('L');
const DEMO = 'M-560 330C-760 60-700-420-330-430S60-120 330-250S760-90 610 230S180 260-60 420S-420 520-560 330Z';
export default function Pad({ open, className = '' }) {
  const svg = useRef(), ink = useRef(), demo = useRef(), S = useRef(null), [on, setOn] = useState(false);
  useEffect(() => { const g = demo.current, l = g.querySelector('[data-l]'), r = g.querySelectorAll('[data-r]'); if (matchMedia('(prefers-reduced-motion:reduce)').matches) { gsap.set(r, { opacity: 1 }); gsap.set(l, { opacity: 0 }); return; } const n = l.getTotalLength(), t = gsap.timeline({ repeat: -1, repeatDelay: .5, delay: .8 }); gsap.set(l, { strokeDasharray: n, strokeDashoffset: n }); t.set(l, { opacity: 1 }).to(l, { strokeDashoffset: 0, duration: 2.8, ease: 'power1.inOut' }).to(r, { opacity: 1, duration: .5 }, '+=.1').to(l, { opacity: 0, duration: .4 }, '<').to(r, { opacity: 0, duration: .6 }, '+=2.6').set(l, { strokeDashoffset: n }); return () => t.kill(); }, []);
  const at = (e) => { const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(svg.current.getScreenCTM().inverse()); return [p.x, p.y]; };
  const down = (e) => { if (e.button > 0) return; e.currentTarget.setPointerCapture(e.pointerId); S.current = [at(e)]; };
  const move = (e) => { const s = S.current; if (!s) return; for (const v of e.nativeEvent.getCoalescedEvents?.() || [e]) { const p = at(v), l = s[s.length - 1]; if (Math.hypot(p[0] - l[0], p[1] - l[1]) > 8) s.push(p); } if (s.length > 2) { setOn(true); ink.current.setAttribute('d', d(s)); } };
  const up = (e) => { const s = S.current; S.current = null; if (!s) return; let L = 0; for (let i = 1; i < s.length; i++) L += Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1]); if (e.type === 'pointercancel') { setOn(false); ink.current.setAttribute('d', ''); } else open(L > 700 && s.length > 8 ? s : null); };
  return (<section aria-label="Draw your own track" className={`pointer-events-auto relative overflow-hidden rounded-2xl border border-white/25 bg-ink ${className}`}>
    <svg ref={svg} viewBox="-1090 -1000 2180 2000" preserveAspectRatio="xMidYMid slice" className="absolute inset-0 size-full cursor-crosshair touch-none select-none" onPointerDown={down} onPointerMove={move} onPointerUp={up} onPointerCancel={up} role="img" aria-label="Land from above. Draw a loop on it to make a track.">
      <image href={MAP} x="-1280" y="-1280" width="2560" height="2560" /><rect x="-1300" y="-1300" width="2600" height="2600" fill="#08090b" opacity=".2" />
      <g ref={demo} fill="none" strokeLinejoin="round" strokeLinecap="round" style={{ opacity: on ? 0 : 1, transition: 'opacity .2s' }}><path data-r d={DEMO} stroke="#f3f3f0" strokeWidth="58" opacity="0" /><path data-r d={DEMO} stroke="#24262a" strokeWidth="42" opacity="0" /><path data-l d={DEMO} stroke="#fff" strokeWidth="24" opacity="0" /></g>
      <path ref={ink} fill="none" stroke="#fff" strokeWidth="26" strokeLinejoin="round" strokeLinecap="round" />
    </svg>
    <div className="pointer-events-none absolute inset-x-0 top-0 bg-gradient-to-b from-ink/85 to-transparent px-4 pb-8 pt-3.5"><h2 className="text-[clamp(18px,1.6vw,23px)] font-bold leading-tight">Draw your own track</h2><p className="mt-0.5 text-[13px] text-white/80 [@media(max-height:500px)]:hidden">Draw a loop here, then race on it</p></div>
    <button onClick={() => open(null)} className="absolute bottom-3 right-3 flex min-h-11 items-center gap-1.5 rounded-xl bg-white px-4 text-[15px] font-semibold text-ink transition-colors hover:bg-white/85">Open the map<Icon d="M9 5l7 7-7 7" s={16} /></button>
  </section>);
}
