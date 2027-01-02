// The blindfold mode: two people, one car. The driver sees nothing, the other one has the map, and they talk. Messages go through the room relay (worker/), the voices straight from one browser to the other.
import { RELAY, samplePeer } from './net.js'; import { PAINTS, LIVERIES, colourOf, liveryOf } from './carview.js'; import { clamp, lerp } from './noise.js'; import { HANDLING } from './assist.js'; import { carById } from './cars.js'; import { LIGHTS } from './sky.js';
const rid = (n) => { const a = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', b = crypto.getRandomValues(new Uint8Array(n)); return Array.from(b, (x) => a[x % 32]).join(''); };
export const duoCode = () => rid(6);
export const PACE = { slow: ['40 km/h', 40], mid: ['60 km/h', 60], fast: ['90 km/h', 90], free: ['No limit', 0] };
export const CALLS = { hl: 'Hard left', l: 'Left', s: 'Straight', r: 'Right', hr: 'Hard right', g: 'Faster', b: 'Slow down', x: 'Stop' };
export const COST = { hit: 2, peek: 5, reset: 5 }; // seconds added to the time; off the trail every second counts twice
// keys are softened as in the other modes, but nothing steers or brakes for a driver who cannot see
export const BLIND = { ...HANDLING.easy, label: 'Blind', pull: 0, brake: 0, edge: 0, idle: 0, grip: 1.1, sc: 1.3, hs: .2, bh: .3 };
const ICE = [{ urls: ['stun:stun.l.google.com:19302', 'stun:stun.cloudflare.com:3478'] }];
export class Duo {
  constructor(game, code, name) {
    this.g = game; this.code = code.toUpperCase(); this.id = rid(10); this.tok = rid(20); this.j = Date.now(); this.name = name || 'Driver'; this.tries = 0; this.buf = []; this.x = null; this.set_ = { n: 0, driver: this.id, map: 'blind-lanes', pace: 'slow', light: '', laps: 1 };
    this.s = { code: this.code, net: 'connecting', peer: null, mic: 'off', voice: 'none', muted: false, phase: 'lobby', loaded: false, result: null, call: null, ...this.view() };
    this.key = (e) => { if (e.code === 'KeyV' && !e.repeat) this.peek(); }; addEventListener('keydown', this.key); this.open(); this.hi = setInterval(() => this.beat(), 2000); this.emit({}); this.mic(); this.wake = () => this.out?.play().catch(() => {}); addEventListener('pointerdown', this.wake); this.bye = () => this.tx('bye'); addEventListener('pagehide', this.bye); /* two people who talk: the microphone is asked for at the door */
  }
  get drives() { return this.set_.driver === this.id; }
  get host() { return !this.p || this.j < this.p.j || (this.j === this.p.j && this.id < this.p.id); }
  view() { const S = this.set_; return { map: S.map, pace: S.pace, light: S.light, laps: S.laps, role: S.driver === this.id ? 'drive' : 'map' }; }
  emit(o) { Object.assign(this.s, o, this.view()); this.g.emit({ duo: { ...this.s } }); }
  // ---- the relay
  open() { const w = this.ws = new WebSocket(`${RELAY()}/rooms/${this.code}/ws?pid=${this.id}&role=p&tok=${this.tok}`); w.onopen = () => { this.tries = 0; this.emit({ net: 'up' }); this.hello(1); }; w.onmessage = (e) => { let m; try { m = JSON.parse(e.data); } catch { return; } if (m?.id && m.id !== this.id) this.got(m); }; w.onclose = (e) => { if (this.closed) return; if (e.code === 4001) return this.emit({ net: 'full' }); this.emit({ net: this.tries > 5 ? 'down' : 'retry' }); this.rt = setTimeout(() => this.open(), Math.min(5000, 500 * 1.7 ** this.tries++)); }; }
  tx(t, o) { if (this.ws?.readyState === 1) this.ws.send(JSON.stringify({ k: 'spec', id: this.id, t, ...o })); }
  hello(ask) { this.tx('hi', { n: this.name, car: this.g.profile.car, pt: this.g.profile.paint, j: this.j, w: this.p?.id || null, ask: ask ? 1 : 0, set: this.set_ }); }
  beat() { this.hello(); if (this.p && Date.now() - this.p.seen > 8000) this.gone(); }
  gone() { this.old = this.p?.id; this.p = null; this.hang(); this.emit({ peer: null, voice: 'none' }); }
  got(m) {
    if (m.k === 's') { if (m.id === this.p?.id && m.p && m.q) { this.p.seen = Date.now(); this.buf.push({ t: performance.now(), p: m.p, q: m.q, v: m.v || [0, 0, 0], a: m.a || [0, 0, 0, 0] }); if (this.buf.length > 14) this.buf.shift(); this.x = m.x; } return; }
    if (m.k !== 'spec') return;
    if (m.t === 'hi') {
      if (this.p && this.p.id !== m.id) { if (Date.now() - this.p.seen < 5000) return m.ask && this.tx('full', { to: m.id }); this.hang(); this.old = this.p.id; this.p = null; }
      if (m.w && m.w !== this.id) return; /* that one plays with somebody else */ const fresh = !this.p; if (fresh) { this.p = { id: m.id }; this.cand = []; } Object.assign(this.p, { j: +m.j || 0, seen: Date.now(), car: String(m.car || '').slice(0, 16), paint: PAINTS[colourOf(+m.pt | 0)] && LIVERIES[liveryOf(+m.pt | 0)] ? +m.pt | 0 : 0 }); const name = String(m.n || 'Driver').slice(0, 14);
      if (fresh) { const S = this.set_; if (S.driver !== this.id && S.driver !== m.id) this.set_ = { ...S, driver: m.id }; if (this.s.phase === 'run' && this.old && this.old !== m.id) this.lobby(); } // someone who reloaded the page comes back with a new id, and the run begins again
      if (m.set && m.set.n !== undefined) this.take(m.set, m.id); if (fresh || this.s.peer?.name !== name) this.emit({ peer: { name } }); if (fresh) { this.hello(); if (this.host) this.dial(); } return; }
    if (m.t === 'full') { if (m.to === this.id && !this.p) { this.emit({ net: 'full' }); this.close(true); } return; }
    if (m.id !== this.p?.id) return; this.p.seen = Date.now();
    if (m.t === 'set') this.take(m.set, m.id); else if (m.t === 'go') this.begin(); else if (m.t === 'ready') { this.far = true; this.both(); } else if (m.t === 'end') { this.emit({ phase: 'done', result: m.r }); } else if (m.t === 'lobby') this.lobby(true); else if (m.t === 'call') this.hear(m.c); else if (m.t === 'reset') { if (this.drives && this.s.phase === 'run') this.g.resetCar(); }
    else if (m.t === 'rtc') this.rtc(m).catch((e) => console.warn('voice', e.message)); else if (m.t === 'bye') this.gone();
  }
  // who drives, where and how fast: whoever changed it last is right
  take(S, from) { const A = this.set_, ok = S.n > A.n || (S.n === A.n && !this.host); if (!ok || this.s.phase === 'run') return; if (S.driver !== this.id && S.driver !== from) S = { ...S, driver: from }; this.set_ = { n: +S.n || 0, driver: S.driver, map: String(S.map), pace: PACE[S.pace] ? S.pace : 'slow', light: LIGHTS[S.light] ? S.light : '', laps: [1, 2, 3, 5].includes(+S.laps) ? +S.laps : 1 }; this.emit({}); }
  change(o) { this.set_ = { ...this.set_, ...o, n: this.set_.n + 1 }; this.tx('set', { set: this.set_ }); this.emit({}); }
  swap() { if (this.p) this.change({ driver: this.drives ? this.p.id : this.id }); }
  // ---- voice
  async mic() { if (this.stream) return; this.emit({ mic: 'ask' }); try { this.stream = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: true, noiseSuppression: true, autoGainControl: true } }); if (this.closed) return this.stream.getTracks().forEach((t) => t.stop()); this.send?.replaceTrack(this.stream.getAudioTracks()[0]); this.emit({ mic: 'on' }); this.out?.play().catch(() => {}); } catch (e) { this.emit({ mic: e.name === 'NotFoundError' ? 'none' : 'denied' }); } }
  mute() { const on = !this.s.muted; this.stream?.getAudioTracks().forEach((t) => { t.enabled = !on; }); this.emit({ muted: on }); }
  line() { this.hang(); const pc = this.pc = new RTCPeerConnection({ iceServers: ICE }); this.cand = []; pc.onicecandidate = (e) => { if (e.candidate) this.tx('rtc', { ice: e.candidate.toJSON() }); }; pc.ontrack = (e) => { const A = this.out ||= new Audio(); A.autoplay = true; A.srcObject = e.streams[0] || new MediaStream([e.track]); A.play().catch(() => {}); this.ear(A.srcObject); };
    pc.onconnectionstatechange = () => { if (pc !== this.pc) return; const c = pc.connectionState; this.emit({ voice: c === 'connected' ? 'live' : c === 'failed' ? 'failed' : c === 'closed' ? 'none' : 'connecting' }); if (c === 'failed' && this.host && !this.again) { this.again = true; setTimeout(() => this.p && this.dial(), 800); } }; this.emit({ voice: 'connecting' }); return pc; }
  async dial() { const pc = this.line(), T = pc.addTransceiver('audio', { direction: 'sendrecv' }); this.send = T.sender; if (this.stream) T.sender.replaceTrack(this.stream.getAudioTracks()[0]); await pc.setLocalDescription(await pc.createOffer()); this.tx('rtc', { sdp: pc.localDescription.toJSON() }); }
  async rtc(m) {
    if (m.sdp?.type === 'offer') { const pc = this.line(); await pc.setRemoteDescription(m.sdp); const T = pc.getTransceivers()[0]; T.direction = 'sendrecv'; this.send = T.sender; if (this.stream) await T.sender.replaceTrack(this.stream.getAudioTracks()[0]); await pc.setLocalDescription(await pc.createAnswer()); this.tx('rtc', { sdp: pc.localDescription.toJSON() }); await this.flush(); }
    else if (m.sdp) { await this.pc?.setRemoteDescription(m.sdp); await this.flush(); } else if (m.ice) { if (this.pc?.remoteDescription) await this.pc.addIceCandidate(m.ice); else (this.cand ||= []).push(m.ice); } }
  async flush() { for (const c of (this.cand || []).splice(0)) await this.pc.addIceCandidate(c).catch(() => {}); }
  // how loud the other one is, 0 to 1, for the light beside the name
  ear(st) { try { const c = this.actx ||= new AudioContext(); c.resume?.(); this.src?.disconnect(); this.src = c.createMediaStreamSource(st); const a = this.an = c.createAnalyser(); a.fftSize = 512; this.src.connect(a); this.ad = new Uint8Array(a.fftSize); } catch {} }
  get loud() { if (!this.an) return 0; this.an.getByteTimeDomainData(this.ad); let m = 0; for (const v of this.ad) m = Math.max(m, Math.abs(v - 128)); return Math.min(1, m / 50); }
  hang() { if (this.pc) { const p = this.pc; this.pc = null; p.onconnectionstatechange = null; p.close(); } this.send = null; this.an = null; }
  // ---- calls, only for when the voices do not get through: words on the blindfold, nothing is spoken by the game
  call(c) { this.tx('call', { c }); this.emit({ call: { c, t: Date.now() } }); }
  hear(c) { if (CALLS[c]) this.emit({ call: { c, t: Date.now() } }); }
  // ---- the run
  go() { if (!this.p) return; this.tx('go'); this.begin(); }
  async begin() { if (this.s.phase === 'run') return; this.buf = []; this.x = null; this.pen = this.hits = this.peeks = this.off = this.resets = 0; this.hitT = 0; this.up = 0; this.again = false; this.here = this.far = false; this.emit({ phase: 'run', loaded: false, result: null, call: null });
    { const S = this.set_, mine = this.drives, who = mine ? this.g.profile : this.p || this.g.profile, { trackById } = await import('./tracks.js'); await this.g.play('time', { id: 'duo', duo: true, ride: !mine, paint: who.paint, name: 'Duo Blindfolded', mode: 'time', track: S.map, light: S.light || trackById(S.map).light, car: carById(who.car).id, laps: S.laps }); if (this.closed || this.s.phase !== 'run') return; this.here = true; this.tx('ready'); this.both(); } }
  // nobody sets off before both sit in the car
  both() { if (this.here && this.far && !this.s.loaded) this.emit({ loaded: true }); }
  // the navigator's picture: the car goes where the driver's browser says it is
  ride(dt) { const g = this.g, c = g.me, T = g.world.track, L = this.lv ||= [0, 0, 0]; g.time += dt; if (samplePeer({ buf: this.buf }, c, performance.now())) { c.rot(); T.surface(c.p[0], c.p[2], c.hint, c.o); c.hint = c.o.hint; c.s = c.o.s; c.d = c.o.d; c.speed = Math.hypot(c.v[0], c.v[1], c.v[2]); const R = c.R, x = this.x || {}, k = 1 - Math.exp(-dt * 6), ax = (c.v[0] - L[0]) / dt / 9.81, az = (c.v[2] - L[2]) / dt / 9.81, far = Math.hypot(ax, az) > 4, h = Math.atan2(R[2], R[8]), dh = Math.atan2(Math.sin(h - (this.lh ?? h)), Math.cos(h - (this.lh ?? h))); this.lv = [...c.v]; this.lh = h; if (!far) { c.lonG = lerp(c.lonG || 0, ax * R[2] + az * R[8], k); c.latG = lerp(c.latG || 0, ax * R[0] + az * R[6], k); } c.w[1] = lerp(c.w[1], clamp(dh / dt, -2, 2), k); c.vf = c.v[0] * R[2] + c.v[2] * R[8]; c.bump = x.b || 0; if (x.g !== undefined) c.gear = x.g; for (const w of c.wh) { w.gy = c.o.h; w.ang += c.vf / w.R * dt; w.comp = w.comp0; w.steer = w.z > 0 ? c.steer : 0; } c.save(); } g.rig.ride?.tick(dt, c, this.x, { mph: g.settings.units === 'mph' }); }
  lobby(far) { if (!far) this.tx('lobby'); const was = this.s.phase; this.emit({ phase: 'lobby', result: null, loaded: false }); if (was !== 'lobby') this.g.menu(); }
  // the driver's car keeps to the pace that was agreed on
  hold(I, c) { if (!this.s.loaded) { I.throttle = 0; I.brake = 1; I.nos = false; return; } const k = PACE[this.set_.pace][1] / 3.6; if (k) { const o = c.speed - k; if (o > -1) I.throttle *= clamp(-o, 0, 1); if (o > 1.5) I.brake = Math.max(I.brake, clamp(o * .12, 0, .5)); } I.nos = false; }
  get dark() { return this.s.phase === 'run' && this.drives && performance.now() > (this.up || 0) && !this.g.finished; }
  peek() { if (this.s.phase !== 'run' || !this.drives || !this.s.loaded || this.g.paused || !this.dark) return; this.up = performance.now() + 1300; this.peeks++; this.pen += COST.peek; this.emit({ peek: this.up }); setTimeout(() => this.emit({ peek: 0 }), 1320); }
  put() { this.resets++; this.pen += COST.reset; }
  bang(f) { const t = performance.now(); if (f < 2.2 || t - this.hitT < 1500) return; this.hitT = t; this.hits++; this.pen += COST.hit; }
  // every picture of the driver's: sends where the car is, and sounds the sensors when the edge comes near
  tick(dt) { const g = this.g, c = g.me, A = g.audio; if (!c || this.s.phase !== 'run' || !this.drives) return; if (!g.paused && !g.finished && c.off > 2) { this.off += dt; this.pen += dt; }
    const near = Math.min(4.5, ((c.lim || 9) - c.dim.halfWid) * .5), gap = (c.lim || 9) - Math.abs(c.d || 0) - c.dim.halfWid; this.bt = (this.bt || 0) - dt; if (!g.finished && !g.paused && c.speed > .6 && gap < near && this.bt <= 0 && A.ready) { this.bt = lerp(.09, .55, clamp(gap / near, 0, 1)); this.ping(c.d > 0 ? -.9 : .9, gap); }
    this.pt = (this.pt || 0) + dt; if (this.pt > 1 / 15) { this.pt = 0; const r = (x) => Math.round(x * 1000) / 1000, e = g.mine; this.ws?.readyState === 1 && this.ws.send(JSON.stringify({ k: 's', id: this.id, p: c.p.map(r), q: c.q.map(r), v: c.v.map(r), a: [r(c.steer), r(c.throttle), r(c.brakeIn), Math.round(c.rpm)], x: { b: r(Math.min(1, c.bump || 0)), g: c.gear, t: e.lap > 0 ? r(e.laps.reduce((a, b) => a + b, 0) + g.raceT - e.t0) : 0, of: this.set_.laps, pen: r(this.pen), hits: this.hits, off: c.off > 2 ? 1 : 0, peeks: this.peeks, lap: e.lap } })); } }
  ping(side, gap) { const c = this.g.audio.ctx, t = c.currentTime, o = c.createOscillator(), a = c.createGain(), p = c.createStereoPanner?.(); o.type = 'sine'; o.frequency.value = side < 0 ? 620 : 880; a.gain.setValueAtTime(0, t); a.gain.linearRampToValueAtTime(.10, t + .006); a.gain.exponentialRampToValueAtTime(.001, t + .07); o.connect(a); if (p) { p.pan.value = side; a.connect(p).connect(c.destination); } else a.connect(c.destination); o.start(t); o.stop(t + .08); }
  done(time) { const r = { t: Math.round(time * 1000) / 1000, pen: Math.round(this.pen * 1000) / 1000, hits: this.hits, peeks: this.peeks, resets: this.resets, off: Math.round(this.off * 10) / 10, map: this.set_.map, pace: this.set_.pace, laps: this.set_.laps, light: this.set_.light }; r.total = r.t + r.pen; this.tx('end', { r }); this.emit({ phase: 'done', result: r }); }
  close(quiet) { this.closed = true; removeEventListener('keydown', this.key); removeEventListener('pointerdown', this.wake); removeEventListener('pagehide', this.bye); clearInterval(this.hi); clearTimeout(this.rt); if (!quiet) this.tx('bye'); this.hang(); this.stream?.getTracks().forEach((t) => t.stop()); this.stream = null; if (this.out) this.out.srcObject = null; this.actx?.close().catch(() => {}); setTimeout(() => this.ws?.close(1000), 80); }
}
