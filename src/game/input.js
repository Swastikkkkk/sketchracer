// Keyboard, gamepad and touch into one set of controls.
import { clamp } from './noise.js';
export class Input {
  constructor() { this.k = new Set(); this.t = { steer: 0, gas: 0, brake: 0, hand: 0 }; this.on = {}; this.steer = 0; this.padOn = false; this.prev = []; this.enabled = true;
    addEventListener('keydown', (e) => { if (/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return; if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code) && this.enabled) e.preventDefault(); if (e.repeat) return; this.k.add(e.code); const a = { KeyC: 'camera', KeyR: 'reset', Escape: 'pause', KeyP: 'pause', KeyE: 'up', KeyQ: 'down', KeyM: 'mute', KeyH: 'horn', KeyL: 'line', KeyB: 'back' }[e.code]; if (a) this.on[a]?.(true); });
    addEventListener('keyup', (e) => { this.k.delete(e.code); if (e.code === 'KeyH') this.on.horn?.(false); }); addEventListener('blur', () => this.k.clear()); }
  read(out, dt, speed) {
    const K = this.k, d = (...c) => c.some((q) => K.has(q)); let thr = d('ArrowUp', 'KeyW') ? 1 : 0, br = d('ArrowDown', 'KeyS') ? 1 : 0, hand = d('Space') ? 1 : 0, st = (d('ArrowLeft', 'KeyA') ? 1 : 0) - (d('ArrowRight', 'KeyD') ? 1 : 0), analog = false; this.look = d('KeyB') ? -1 : 0;
    const T = this.t; thr = Math.max(thr, T.gas); br = Math.max(br, T.brake); hand = Math.max(hand, T.hand); if (T.steer) st = T.steer;
    // keys ramp toward full lock and snap back faster, softer at speed
    const rate = st === 0 || Math.sign(st) !== Math.sign(this.steer) ? 9 : 3.7 - 1.4 * clamp(speed / 70, 0, 1); this.steer += clamp(st - this.steer, -rate * dt, rate * dt); let s = this.steer;
    const pads = navigator.getGamepads?.() || []; for (const p of pads) { if (!p || !p.connected) continue; const dz = (v) => (Math.abs(v) < .08 ? 0 : (v - Math.sign(v) * .08) / .92), ax = dz(p.axes[0] || 0), b = (i) => p.buttons[i]?.value || 0; const act = Math.abs(ax) + b(7) + b(6) + b(0); if (act > .05) this.padOn = true; if (this.padOn && !st) { analog = true; s = -Math.sign(ax) * Math.abs(ax) ** 1.35; } thr = Math.max(thr, b(7)); br = Math.max(br, b(6)); hand = Math.max(hand, b(0) > .5 || b(1) > .5 ? 1 : 0); if ((p.axes[3] || 0) > .6) this.look = -1;
      const map = { 3: 'camera', 9: 'pause', 5: 'up', 4: 'down', 2: 'reset' }; for (const i in map) { const v = b(+i) > .5; if (v && !this.prev[i]) this.on[map[i]]?.(true); this.prev[i] = v; } this.pad = p; break; }
    out.throttle = thr; out.brake = br; out.hand = hand; out.steer = clamp(s, -1, 1); out.analog = analog;
  }
  rumble(strong, weak, ms = 60) { const a = this.padOn && this.pad?.vibrationActuator; if (a) a.playEffect?.('dual-rumble', { duration: ms, strongMagnitude: clamp(strong, 0, 1), weakMagnitude: clamp(weak, 0, 1) }).catch?.(() => {}); }
}
