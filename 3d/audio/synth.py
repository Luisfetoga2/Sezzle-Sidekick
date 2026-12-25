"""Tiny music studio: note lists -> SoundFont voices -> mix -> seamless loops.
Needs numpy, scipy, tinysoundfont and MuseScore_General.sf3 (MIT); path in $SF."""
import os, re, subprocess, numpy as np, tinysoundfont as tsf
from scipy.signal import fftconvolve, butter, sosfilt, lfilter
SR = 44100; SF = os.environ.get('SF', 'MuseScore_General.sf3')
NN = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def pit(s):
    m = re.match(r'([A-G])([#b]?)(-?\d)$', s); return NN[m[1]] + {'#': 1, 'b': -1, '': 0}[m[2]] + 12 * (int(m[3]) + 1)
QUAL = {'': (0, 4, 7), 'm': (0, 3, 7), '7': (0, 4, 7, 10), 'maj7': (0, 4, 7, 11), 'm7': (0, 3, 7, 10), '6': (0, 4, 7, 9), 'm6': (0, 3, 7, 9), 'sus': (0, 5, 7), '7sus': (0, 5, 7, 10), 'add9': (0, 2, 4, 7), '9': (0, 4, 10, 14), 'm9': (0, 3, 10, 14), 'maj9': (0, 4, 11, 14), 'dim': (0, 3, 6), '69': (0, 4, 9, 14), '13': (0, 4, 10, 21)}
def chord(s):
    b = None
    if '/' in s: s, b = s.split('/')
    m = re.match(r'([A-G][#b]?)(.*)$', s); r = pit(m[1] + '0') % 12; return dict(root=r, pcs=[(r + q) % 12 for q in QUAL[m[2]]], bass=pit(b + '0') % 12 if b else r)
def voice(c, center, n=3, prev=None):  # smooth, close voicing around a centre note
    best = None
    pcs = c['pcs'] if len(c['pcs']) <= n else [p for p in c['pcs'] if p != c['root']] + [c['root']]; pcs = pcs[:n] if len(pcs) >= n else (pcs * 2)[:n]
    for inv in range(n):
        for o in range(-2, 3):
            v = [];x = center - 8 + o * 6
            for p in pcs[inv:] + pcs[:inv]:
                while x % 12 != p: x += 1
                v.append(x); x += 1
            sc = abs(np.mean(v) - center) + (np.abs(np.array(v) - np.array(prev)).sum() * .5 if prev is not None and len(prev) == len(v) else 0)
            if best is None or sc < best[0]: best = (sc, v)
    return best[1]
def low(pc, lo=28): return lo + (pc - lo) % 12
class Tune:
    def __init__(s, bpm, prog, bpb=4, swing=0, seed=1):
        s.bpm, s.bpb, s.swing = bpm, bpb, swing; s.bars = [b.split() for b in prog.replace('\n', '|').split('|') if b.strip()]; s.n = len(s.bars); s.beats = s.n * bpb; s.L = s.beats * 60 / bpm; s.ch = {}; s.rng = np.random.default_rng(seed)
        s.seq = []
        for i, b in enumerate(s.bars):
            for j, c in enumerate(b): s.seq.append((i * bpb + j * bpb / len(b), bpb / len(b), chord(c), c))
    def at(s, beat): return [q for q in s.seq if q[0] <= beat % s.beats + 1e-6][-1][2]
    def add(s, name, prog, notes, vol=1., pan=0., rev=.2, bank=0, hum=.006, vh=5, eq=None, octave=0, legato=1.): s.ch[name] = dict(prog=prog, notes=notes, vol=vol, pan=pan, rev=rev, bank=bank, hum=hum, vh=vh, eq=eq, oct=octave, leg=legato)
    def mel(s, txt, vel=88, start=0, tr=0):  # 'C5:1.5 -:1 E5:1' durations in beats, '!' accents
        t, o = start, []
        for w in txt.replace('|', ' ').split():
            p, _, d = w.partition(':'); d = float(d or 1); a = p.endswith('!'); p = p.rstrip('!')
            if p != '-': o.append((t, d, pit(p) + tr, vel + (12 if a else 0) + (4 if abs(t % s.bpb) < .01 else 0)))
            t += d
        s.last = t; return o
    def chords(s, pat, center=60, n=3, vel=70, bars=None, roll=0.):  # pat: [(beat, dur, vel±)] inside each bar
        o, prev = [], None
        for b in range(s.n):
            if bars and not bars(b): continue
            for t, d, dv in pat:
                c = s.at(b * s.bpb + t); prev = voice(c, center, n, prev)
                o += [(b * s.bpb + t + i * roll, d, p, vel + dv - i * 2) for i, p in enumerate(prev)]
        return o
    def arp(s, order, step=.5, center=60, n=3, vel=66, bars=None, dur=None):
        o, prev = [], None
        for b in range(s.n):
            if bars and not bars(b): continue
            k = 0; t = 0
            while t < s.bpb - 1e-6:
                c = s.at(b * s.bpb + t); prev = voice(c, center, n, prev); v = prev + [p + 12 for p in prev]; q = order[k % len(order)]
                if q is not None: o.append((b * s.bpb + t, dur or step * 1.6, v[q], vel + (8 if t % 2 < 1e-6 else 0)))
                k += 1; t += step
        return o
    def bass(s, pat, lo=28, vel=86, bars=None):  # pat: (beat, dur, interval name)
        o = []
        for b in range(s.n):
            if bars and not bars(b): continue
            for t, d, k in pat:
                c = s.at(b * s.bpb + t); p = low(c['bass'], lo); q = c['pcs']; f = (q[2] - c['root']) % 12 if len(q) > 2 else 7; th = (q[1] - c['root']) % 12
                p += {'r': 0, '5': f, '3': th, '8': 12, '-5': f - 12}.get(k, 0)
                if k == 'a': nx = low(s.at((b + 1) * s.bpb)['bass'], lo); p = nx - 1 if nx - 1 >= lo else nx + 1
                o.append((b * s.bpb + t, d, p, vel + (6 if t == 0 else 0)))
        return o
    def walk(s, lo=28, vel=86):
        o = []; r = s.rng; p = low(s.seq[0][2]['bass'], lo)
        for i, (t, d, c, _) in enumerate(s.seq):
            nx = low(s.seq[(i + 1) % len(s.seq)][2]['bass'], lo); nb = int(round(d)); root = low(c['bass'], lo); tones = [root + (q - c['root']) % 12 for q in c['pcs']]; line = [root]
            for k in range(1, nb): line.append(tones[k % len(tones)] if k < nb - 1 else nx + (1 if nx < line[-1] else -1))
            o += [(t + k, .92, p, vel + (5 if k % 2 == 0 else 0)) for k, p in enumerate(line)]
        return o
    def drums(s, lanes, bars=None):  # {'36': 'x...x...'} 16 steps a bar, X loud x normal o ghost
        o = []
        for note, pat in lanes.items():
            pats = pat if isinstance(pat, list) else [pat]
            for b in range(s.n):
                if bars and not bars(b): continue
                p = pats[b % len(pats)].replace(' ', ''); st = s.bpb / len(p)
                for i, ch in enumerate(p):
                    if ch in 'xXo': o.append((b * s.bpb + i * st, .2, int(note), {'x': 88, 'X': 112, 'o': 52}[ch]))
        return o
    def render(s, names=None):
        out = np.zeros((int((s.L + 5) * SR), 2)); wet = np.zeros_like(out)
        for k, c in s.ch.items():
            if names and k not in names: continue
            if not c['notes']: continue
            y = play(s, c); a = (c['pan'] + 1) * np.pi / 4; y = y / (np.sqrt((y ** 2).mean() + 1e-12)) * .05
            if c['prog'] in (32, 33) and c['bank'] == 0: y = np.tanh(y * 9) / 9 * 1.25  # harmonics, so small speakers still carry the bass
            if c['eq']: y = eq(y, **c['eq'])
            y = y * c['vol'] * np.array([np.cos(a), np.sin(a)]) * 1.41; out += y; wet += y * c['rev']
        out += reverb(wet); n = int(round(s.L * SR)); tail = out[n:].copy(); out = out[:n]; m = min(len(tail), n); out[:m] += tail[:m]  # wrap tails: perfect loop
        return out
_s = None
def play(tn, c):
    global _s
    S = tsf.Synth(samplerate=SR, gain=0) if _s is None else _s[0]
    if _s is None: _s = (S, S.sfload(SF))
    S.sounds_off(0); ch = 9 if c['bank'] == 128 else 0
    if ch == 9: S.program_select(9, _s[1], 128, c['prog'], True)
    else: S.program_select(0, _s[1], 0, c['prog'])
    spb = 60 / tn.bpm; ev = []; r = np.random.default_rng(len(c['notes']) * 7 + c['prog'])
    for t, d, p, v in c['notes']:
        if tn.swing and abs((t % 1) - .5) < .02: t += tn.swing * .5
        a = max(0, t * spb + r.normal() * c['hum']); v = int(np.clip(v + r.normal() * c['vh'], 12, 126)); ev += [(a, 1, p + c['oct'], v), (a + max(.04, d * spb * c['leg'] * .97), 0, p + c['oct'], 0)]
    ev.sort(key=lambda e: (e[0], e[1])); out = []; pos = 0; N = int((tn.L + 5) * SR)
    for t, on, p, v in ev:
        n = min(int(t * SR), N) - pos
        if n > 0: out.append(np.frombuffer(bytes(S.generate(n)), np.float32).reshape(-1, 2)); pos += n
        S.noteon(ch, p, v) if on else S.noteoff(ch, p)
    if N > pos: out.append(np.frombuffer(bytes(S.generate(N - pos)), np.float32).reshape(-1, 2))
    S.sounds_off(ch); S.generate(256); return np.concatenate(out).astype(np.float64)
def eq(y, lo=None, hi=None):
    if lo: y = sosfilt(butter(2, lo, 'high', fs=SR, output='sos'), y, axis=0)
    if hi: y = sosfilt(butter(2, hi, 'low', fs=SR, output='sos'), y, axis=0)
    return y
_ir = None
def reverb(x, t=1.7, pre=.018):
    global _ir
    if _ir is None:
        r = np.random.default_rng(5); n = int(t * 1.3 * SR); e = np.exp(-6.9 * np.arange(n) / (t * SR))[:, None]; h = r.normal(size=(n, 2)) * e
        a = eq(h, hi=5200, lo=180); a[:int(.01 * SR)] *= np.linspace(0, 1, int(.01 * SR))[:, None]; _ir = np.concatenate([np.zeros((int(pre * SR), 2)), a]); _ir /= np.sqrt((_ir ** 2).sum(0))
    return np.stack([fftconvolve(x[:, i], _ir[:, i])[:len(x)] for i in (0, 1)], 1)
def master(y, rms=.11, ceil=.89):  # glue, level and a soft ceiling
    y = y - y.mean(0); r = np.sqrt((y ** 2).mean()); y = y * rms / max(r, 1e-9); return np.tanh(y / ceil * 1.0) * ceil
def mp3(y, path, kbps=80, loop=True, mono=False):  # a loop carries its neighbours on both sides, so any decoder offset is inaudible
    if loop: m = int(.25 * SR); y = np.concatenate([y[-m:], y, y[:m * 2]])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', *(['-ac', '1'] if mono else []), '-c:a', 'libmp3lame', '-b:a', f'{kbps}k', '-joint_stereo', '1', '-map_metadata', '-1', path], input=y.astype(np.float32).tobytes(), check=True)
