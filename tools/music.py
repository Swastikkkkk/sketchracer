# The two songs of the Lab, written here note by note, so nobody else owns a part of them. python3 tools/music.py out_dir
import numpy as np, sys, wave
from scipy.signal import butter, sosfilt, fftconvolve
R = 44100; rng = np.random.default_rng(11); hz = lambda n: 440 * 2 ** ((np.asarray(n) - 69) / 12)
lp = lambda x, f, o=2: sosfilt(butter(o, min(f, 20000) / (R / 2), output='sos'), x, axis=0); hp = lambda x, f, o=2: sosfilt(butter(o, f / (R / 2), 'high', output='sos'), x, axis=0)
def saw(f, t, ph=0):  # band limited enough: a polynomial smooths the jump
    p = (f * t + ph) % 1; d = f / R; y = 2 * p - 1; a = p < d; b = p > 1 - d; y[a] -= -(p[a] / d - 1) ** 2; y[b] -= ((p[b] - 1) / d + 1) ** 2; return y
def env(n, a, d, s, r, hold):
    t = np.arange(n) / R; e = np.minimum(1, t / a) * (s + (1 - s) * np.exp(-np.maximum(0, t - a) / d)); return e * np.clip(1 - (t - hold) / r, 0, 1) ** 1.5
class Song:
    def __init__(s, bpm, bars): s.q = 60 / bpm; s.n = int(bars * 4 * s.q * R); s.tail = 3 * R; s.b = {}; s.kicks = []
    def bus(s, k): return s.b.setdefault(k, np.zeros((s.n + s.tail, 2)))
    def put(s, k, beat, y, g=1, pan=0):
        i = int(beat * s.q * R); B = s.bus(k); y = y[:max(0, len(B) - i)]; B[i:i + len(y), 0] += y * g * np.cos((pan + 1) * np.pi / 4) * 1.414; B[i:i + len(y), 1] += y * g * np.sin((pan + 1) * np.pi / 4) * 1.414
    def kick(s, beat, g=1): t = np.arange(int(.42 * R)) / R; y = np.sin(2 * np.pi * (47 * t + 34 * (1 - np.exp(-t * 34)) / 6.2)) * np.exp(-t * 7.5) + .25 * rng.uniform(-1, 1, len(t)) * np.exp(-t * 320); s.put('kick', beat, np.tanh(y * 1.6), g); s.kicks.append(beat)
    def snare(s, beat, g=1, big=0): t = np.arange(int((.5 if big else .28) * R)) / R; n = hp(rng.uniform(-1, 1, len(t)), 900); y = n * np.exp(-t * (9 if big else 17)) * .75 + np.sin(2 * np.pi * (185 * t + 3 * (1 - np.exp(-t * 40)))) * np.exp(-t * 20) * .7; s.put('snare', beat, y, g)
    def hat(s, beat, g=1, op=0): t = np.arange(int((.24 if op else .06) * R)) / R; s.put('hat', beat, hp(rng.uniform(-1, 1, len(t)), 7500) * np.exp(-t * (14 if op else 75)), g, .25)
    def bass(s, beat, note, l, g=1, cut=900): n = int((l * s.q + .05) * R); t = np.arange(n) / R; f = hz(note); y = saw(f, t) * .6 + saw(f * 1.006, t, .3) * .5; lo = lp(y, 260); hi = lp(y, cut); k = np.exp(-t * 11); s.put('bass', beat, (lo * (1 - k) + hi * k + .55 * np.sin(2 * np.pi * f * t)) * env(n, .004, .3, .75, .05, l * s.q - .01), g)
    def pad(s, beat, notes, l, g=1, cut=2200, att=.25):
        n = int((l * s.q + .7) * R); t = np.arange(n) / R; e = env(n, att, 9, 1, .6, l * s.q)
        for sd in (-1, 1):
            y = sum(saw(hz(k) * (1 + d * .0021), t, rng.random()) for k in notes for d in (-2.6, -.9 + .3 * sd, 1.4, 3.1)) / 9; s.put('pad', beat, lp(y, cut) * e, g, .8 * sd)
    def pluck(s, beat, note, g=1, pan=0, br=1): n = int(.55 * R); t = np.arange(n) / R; f = hz(note); m = np.exp(-t * 13); y = np.sin(2 * np.pi * f * t + 2.6 * br * m * np.sin(2 * np.pi * 2 * f * t)) + .4 * lp(saw(f, t), 1200 + 2600 * br) * m; s.put('pluck', beat, y * np.exp(-t * 7), g, pan)
    def lead(s, beat, note, l, g=1, cut=4200):
        n = int((l * s.q + .16) * R); t = np.arange(n) / R; v = 1 + .0045 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - .18) * 5, 0, 1); ph = np.cumsum(hz(note) * v) / R; y = sum(((ph * d + o) % 1) * 2 - 1 for d, o in ((1, 0), (1.0045, .3), (.9958, .7))) / 3 + .35 * np.sign(np.sin(2 * np.pi * ph)); s.put('lead', beat, lp(y, cut) * env(n, .008, .5, .72, .14, l * s.q), g)
    def keys(s, beat, note, l, g=1): n = int((l * s.q + 1.1) * R); t = np.arange(n) / R; f = hz(note); y = sum(np.sin(2 * np.pi * f * h * t * (1 + .0004 * h * h)) * np.exp(-t * (1.5 + .9 * h)) / h ** 1.35 for h in range(1, 7)); s.put('keys', beat, y * np.minimum(1, t / .003) * np.clip((l * s.q + 1 - t) / .8, 0, 1), g, (note - 66) / 40)
    def riser(s, beat, l, g=1): n = int(l * s.q * R); t = np.linspace(0, 1, n); x = hp(rng.uniform(-1, 1, n), 700); y = lp(x, 1500) * (1 - t) + hp(x, 3000) * t; s.put('fx', beat, y * t ** 2.4, g)
    def crash(s, beat, g=1): t = np.arange(int(2.2 * R)) / R; s.put('fx', beat, hp(rng.uniform(-1, 1, len(t)), 3800) * np.exp(-t * 2.1), g)
    def mix(s, lev, wet, duck, path):
        N = s.n + s.tail; e = np.ones(N); L = int(.30 * R); c = 1 - np.cos(np.linspace(0, np.pi, L)); c /= 2
        for k in s.kicks: i = int(k * s.q * R); m = min(L, N - i); e[i:i + m] = np.minimum(e[i:i + m], c[:m])
        t = np.arange(int(2.3 * R)) / R; ir = np.stack([lp(hp(rng.normal(size=len(t)), 260), 5200) * np.exp(-t * 2.7) for _ in (0, 1)], 1); ir[:int(.018 * R)] = 0; ir /= np.sqrt((ir ** 2).sum(0)); dry = np.zeros((N, 2)); send = np.zeros((N, 2))
        for k, B in s.b.items():
            B = B * lev.get(k, .5) * (1 - duck.get(k, 0) * (1 - e))[:, None]
            if k in ('lead', 'pluck', 'keys'): d = int(s.q * .75 * R); E = np.zeros_like(B); E[d:] += B[:-d, ::-1] * .30; E[2 * d:] += B[:-2 * d] * .13; B = B + hp(E, 300)
            dry += B; send += B * wet.get(k, 0)
        o = dry + np.stack([fftconvolve(send[:, c], ir[:, c])[:N] for c in (0, 1)], 1) * .5; o = hp(o, 28); o[:s.tail] += o[s.n:s.n + s.tail]; o = o[:s.n]  # what still rings at the end belongs under the beginning: it is a loop
        o /= np.percentile(np.abs(o), 99.7); o = np.tanh(o * .95); o = o / np.abs(o).max() * .93
        w = wave.open(path, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((o * 32767).astype('<i2').tobytes()); w.close(); print(path, round(s.n / R, 1), 's')

def overdrive(path):  # Beat: four on the floor, F sharp minor, 124
    s = Song(124, 64); CH = [([54, 57, 61, 66], 30), ([50, 57, 62, 66], 26), ([52, 57, 61, 64], 33), ([52, 56, 59, 64], 28)]
    M1 = [[(0, 73, .5), (.75, 76, .5), (1.5, 78, .9), (2.5, 76, .5), (3, 73, .9)], [(0, 74, .5), (.75, 78, .5), (1.5, 81, .9), (2.5, 78, .5), (3, 74, .9)], [(0, 76, .5), (.75, 73, .5), (1.5, 76, .9), (2.5, 81, .5), (3, 80, .9)], [(0, 80, 1.4), (1.5, 78, .5), (2, 76, .9), (3, 75, .9)]]
    M2 = [[(0, 78, 1.4), (1.5, 81, .5), (2, 85, 1.4), (3.5, 83, .5)], [(0, 81, 1.4), (1.5, 78, .5), (2, 81, 1.9)], [(0, 80, .9), (1, 81, .5), (1.5, 83, .9), (2.5, 85, .5), (3, 83, .9)], [(0, 80, 1.9), (2, 78, .5), (2.5, 80, .5), (3, 76, .9)]]
    for b in range(64):
        B = b * 4; notes, root = CH[b % 4]; drop = 16 <= b < 32 or 48 <= b < 64; br = 32 <= b < 40; bu = 40 <= b < 48; intro = b < 8
        s.pad(B, notes, 4, 1 if not drop else .8, 700 + 260 * b if intro else 4200 if drop else 1500 if br else 1200 + 450 * (b - 40) if bu else 2400)
        if not br:
            for i in range(16):
                a = [0, 2, 1, 3, 2, 0, 3, 1, 0, 2, 3, 1, 2, 3, 1, 2][i]; s.pluck(B + i / 4, notes[a] + 12, .8 if i % 4 else 1, .55 * np.sin(b * 16 + i), min(1, .25 + b / 14) if intro else 1)
        if (8 <= b < 32 or b >= 48):
            for k in range(4): s.kick(B + k); s.hat(B + k + .5, .9, 1)
            for i in range(16):
                if i % 4 != 2: s.hat(B + i / 4, .35 if i % 2 else .55)
            for k in (1, 3): s.snare(B + k, .9)
            for i in range(16):
                if i % 4: s.bass(B + i / 4, root + (12 if i % 8 == 7 else 0), .24, 1, 1500 if drop else 700)
        if drop:
            for t, n, l in (M1 if b % 8 < 4 else M2)[b % 4]: s.lead(B + t, n, l); 
            if b >= 48:
                for t, n, l in (M1 if b % 8 < 4 else M2)[b % 4]: s.lead(B + t, n - 12, l, .5)
        if br or bu:
            for t, n, l in (M1 if b % 8 < 4 else M2)[b % 4]: s.keys(B + t, n - (0 if bu else 12), l + .6)
            s.keys(B, root + 12, 4, .9); s.bass(B, root + 12, 3.9, .5, 300)
        if bu:
            st = 1 if b < 44 else .5 if b < 46 else .25
            for i in range(int(4 / st)): s.snare(B + i * st, .25 + .6 * (b - 40 + i * st / 4) / 8)
            if b < 47: s.kick(B); s.kick(B + 2)
        if b in (15, 31): 
            for i in range(8): s.snare(B + 2 + i / 4, .3 + i * .08)
        if b in (8, 16, 32, 48): s.crash(B)
        if b in (12, 28): s.riser(B, 16, .6)
        if b == 40: s.riser(B, 32, 1)
    s.mix(dict(kick=1.0, snare=.42, hat=.16, bass=.50, pad=.42, pluck=.17, lead=.27, keys=.34, fx=.20), dict(pad=.5, pluck=.5, lead=.45, keys=.7, snare=.25, fx=.5, hat=.08), dict(pad=.8, bass=.75, pluck=.45, lead=.25, fx=.4), path)

def midnight(path):  # Neon and Fold: slower, wide, A minor, 104
    s = Song(104, 52); CH = [([57, 60, 64, 69], 33), ([53, 57, 60, 65], 29), ([55, 60, 64, 67], 36), ([55, 59, 62, 67], 31)]; C2 = [([53, 57, 60, 64], 29), ([55, 59, 62, 67], 31), ([57, 60, 64, 69], 33), ([52, 56, 59, 64], 28)]
    A = [[(0, 76, 1.4), (1.5, 74, .5), (2, 72, .9), (3, 69, .9)], [(0, 72, 1.9), (2, 69, .9), (3, 72, .9)], [(0, 74, 1.4), (1.5, 76, .5), (2, 79, 1.9)], [(0, 74, 2.4), (2.5, 71, .5), (3, 74, .9)]]
    Bm = [[(0, 81, 1.9), (2, 79, .9), (3, 76, .9)], [(0, 79, 1.9), (2, 74, .9), (3, 76, .9)], [(0, 76, 2.9), (3, 72, .9)], [(0, 71, .9), (1, 74, .9), (2, 76, .9), (3, 80, .9)]]
    for b in range(52):
        B = b * 4; sec = 'in' if b < 8 else 'a' if b < 24 else 'b' if b < 32 else 'br' if b < 40 else 'b2'; cr = C2 if sec in ('b', 'b2') else CH; notes, root = cr[b % 4]
        s.pad(B, notes, 4, 1, 600 + 200 * b if sec == 'in' else 3000 if sec[0] == 'b' and sec != 'br' else 1900)
        if sec != 'br':
            for i in range(8): s.bass(B + i / 2, root + (12 if i in (3, 6) else 0), .42, 1 if b >= 4 else .5, 500 + 60 * b if sec == 'in' else 1500)
        for i in range(16):
            if sec == 'in' and b < 4 and i % 2: continue
            s.pluck(B + i / 4, notes[[0, 1, 2, 3, 2, 1, 2, 3][i % 8]] + 12 + (12 if i % 8 == 7 else 0), .75 if i % 4 else 1, .6 * np.sin(i * .8 + b), .5 if sec in ('in', 'br') else .9)
        if sec not in ('in', 'br') :
            s.kick(B); s.kick(B + 2); s.kick(B + 2.75, .7) if b % 2 else None; s.snare(B + 1, 1, 1); s.snare(B + 3, 1, 1)
            for i in range(8): s.hat(B + i / 2, .8 if i % 2 else .5, i == 7)
        if sec == 'a' and b >= 12 or sec in ('b', 'b2'):
            for t, n, l in (Bm if sec[0] == 'b' else A)[b % 4]: s.lead(B + t, n, l, 1, 3400)
        if sec == 'br':
            for t, n, l in A[b % 4]: s.keys(B + t, n, l + .8)
            s.keys(B, root + 12, 4, .8)
        if b in (7, 23, 39):
            for i, g in enumerate((.5, .6, .7, .8, .9, 1)): s.snare(B + 2.5 + i / 4, g * .8)
        if b in (8, 24, 40): s.crash(B)
        if b in (4, 36): s.riser(B, 16, .8)
    s.mix(dict(kick=1.0, snare=.46, hat=.14, bass=.52, pad=.46, pluck=.16, lead=.26, keys=.36, fx=.18), dict(pad=.55, pluck=.55, lead=.55, keys=.75, snare=.55, fx=.5, hat=.08), dict(pad=.55, bass=.6, pluck=.3, lead=.15), path)
if __name__ == '__main__': d = sys.argv[1]; overdrive(d + '/overdrive.wav'); midnight(d + '/midnight.wav')
