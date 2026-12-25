// Keyboard, gamepad and touch into one set of controls.
import { clamp } from './noise.js';
export class Input {
  constructor() { this.k = new Set(); this.t = { steer: 0, gas: 0, brake: 0, hand: 0, nos: 0 }; this.on = {}; this.steer = 0; this.padOn = false; this.prev = []; this.live = () => true;
    addEventListener('keydown', (e) => { if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return; if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code) && this.live()) e.preventDefault(); if (e.repeat) return; this.k.add(e.code); const a = { KeyC: 'camera', KeyR: 'reset', Escape: 'pause', KeyP: 'pause', KeyE: 'up', KeyQ: 'down', KeyM: 'mute', KeyH: 'horn', KeyL: 'line', KeyB: 'back' }[e.code]; if (a) this.on[a]?.(true); });
    addEventListener('keyup', (e) => { this.k.delete(e.code); if (e.code === 'KeyH') this.on.horn?.(false); }); addEventListener('blur', () => this.k.clear()); }
  // touch buttons that vanished under a finger must not stay pressed
  release() { for (const k in this.t) this.t[k] = 0; this.steer = 0; }
  held(a, b) { return this.k.has(a) || this.k.has(b); }
  read(out, dt, speed) {
    const K = this.k; let thr = this.held('ArrowUp', 'KeyW') ? 1 : 0, br = this.held('ArrowDown', 'KeyS') ? 1 : 0, hand = K.has('Space') ? 1 : 0, st = (this.held('ArrowLeft', 'KeyA') ? 1 : 0) - (this.held('ArrowRight', 'KeyD') ? 1 : 0), analog = false; this.look = K.has('KeyB') ? -1 : 0;
    const T = this.t; out.nos = this.held('ShiftLeft', 'ShiftRight') || K.has('KeyN') || T.nos > 0 || this.padNos; thr = Math.max(thr, T.gas); br = Math.max(br, T.brake); hand = Math.max(hand, T.hand); if (T.steer) st = T.steer;
    const W = !st && this.mouse?.steer(this.mw ||= {}, dt) ? this.mw : null; if (W) { thr = Math.max(thr, W.gas); br = Math.max(br, W.brake); if (br || hand) thr = this.held('ArrowUp', 'KeyW') ? 1 : 0; } out.mouse = !!W;
    // keys ramp toward full lock and snap back faster, softer at speed
    const rate = st === 0 || Math.sign(st) !== Math.sign(this.steer) ? 9 : 3.7 - 1.4 * clamp(speed / 70, 0, 1); this.steer += clamp(st - this.steer, -rate * dt, rate * dt); let s = this.steer; if (W) { s = W.steer; analog = true; }
    if (!this.pad && (this.pn = (this.pn || 0) + 1) % 30) { out.throttle = thr; out.brake = br; out.hand = hand; out.steer = clamp(s, -1, 1); out.analog = analog; out.key = analog ? null : st; return; } // look for a new pad twice a second
    let seen = false; const pads = navigator.getGamepads?.() || []; for (const p of pads) { if (!p || !p.connected) continue; const dz = (v) => (Math.abs(v) < .08 ? 0 : (v - Math.sign(v) * .08) / .92), ax = dz(p.axes[0] || 0), b = (i) => p.buttons[i]?.value || 0; const act = Math.abs(ax) + b(7) + b(6) + b(0); if (act > .05) this.padOn = true; if (this.padOn && !st) { analog = true; s = -Math.sign(ax) * Math.abs(ax) ** 1.35; } thr = Math.max(thr, b(7)); br = Math.max(br, b(6)); hand = Math.max(hand, b(0) > .5 ? 1 : 0); this.padNos = b(1) > .5; out.nos ||= this.padNos; if ((p.axes[3] || 0) > .6) this.look = -1;
      const map = { 3: 'camera', 9: 'pause', 5: 'up', 4: 'down', 2: 'reset' }; for (const i in map) { const v = b(+i) > .5; if (v && !this.prev[i]) this.on[map[i]]?.(true); this.prev[i] = v; } this.pad = p; seen = true; break; } if (!seen) { this.pad = null; this.padNos = false; this.padOn = false; }
    out.throttle = thr; out.brake = br; out.hand = hand; out.steer = clamp(s, -1, 1); out.analog = analog; out.key = analog ? null : st;
  }
  rumble(strong, weak, ms = 60) { const a = this.padOn && this.pad?.vibrationActuator; if (a) a.playEffect?.('dual-rumble', { duration: ms, strongMagnitude: clamp(strong, 0, 1), weakMagnitude: clamp(weak, 0, 1) }).catch?.(() => {}); }
}
