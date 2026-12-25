"""Sound effects sprite + ambience loops. CC0 recordings in src/, SoundFont one-shots and synthesis. SF=... python sfx.py"""
import os, json, subprocess, numpy as np
from synth import *
from synth import _s
import synth
H = os.path.dirname(os.path.abspath(__file__)); rs = np.random.default_rng(11)
def load(n, a=0, b=None):
    y = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{H}/src/{n}', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).astype(float); y = y[int(a * SR):int(b * SR) if b else None]; return trim(y)
def trim(y, th=.02):
    i = np.where(abs(y) > th * abs(y).max())[0]; y = y[max(0, i[0] - 60):i[-1] + 400].copy(); n = min(200, len(y) // 8); y[:n] *= np.linspace(0, 1, n); m = min(900, len(y) // 4); y[-m:] *= np.linspace(1, 0, m); return y
def rate(y, r): x = np.arange(0, len(y) - 1, r); return np.interp(x, np.arange(len(y)), y)
def T(d): return np.arange(int(d * SR)) / SR
def norm(y, p=.7): return y / (abs(y).max() + 1e-9) * p
def notes(prog, seq, bank=0, L=None):  # seq: (time s, dur s, note, vel) one instrument, mono
    if synth._s is None: S = tsf.Synth(samplerate=SR, gain=0); synth._s = (S, S.sfload(SF))
    S, i = synth._s; ch = 9 if bank else 0; S.sounds_off(ch); S.program_select(ch, i, bank, prog, bool(bank)); ev = sorted([(t, 1, n, v) for t, d, n, v in seq] + [(t + d, 0, n, 0) for t, d, n, v in seq], key=lambda e: (e[0], e[1])); out = []; pos = 0; N = int((L or max(t + d for t, d, *_ in seq) + 1.6) * SR)
    for t, on, n, v in ev:
        k = min(int(t * SR), N) - pos
        if k > 0: out.append(np.frombuffer(bytes(S.generate(k)), np.float32).reshape(-1, 2)); pos += k
        S.noteon(ch, n, v) if on else S.noteoff(ch, n)
    if N > pos: out.append(np.frombuffer(bytes(S.generate(N - pos)), np.float32).reshape(-1, 2))
    S.sounds_off(ch); S.generate(128); return norm(np.concatenate(out).mean(1).astype(float), 1)
def mix(*L):  # (signal, gain, start)
    N = max(int(s * SR) + len(y) for y, g, s in L); o = np.zeros(N)
    for y, g, s in L: i = int(s * SR); o[i:i + len(y)] += y * g
    return o
def sweep(f0, f1, d, curve=1., harm=((1, 1),), env=None, vib=0):
    t = T(d); u = t / d; f = f0 * (f1 / f0) ** (u ** curve); f = f * (1 + vib * np.sin(2 * np.pi * 6 * t)); ph = 2 * np.pi * np.cumsum(f) / SR; y = sum(a * np.sin(k * ph) for k, a in harm); e = np.minimum(1, t / .006) * (1 - u) ** 1.5 if env is None else env(u); return y * e
def noise(d, lo, hi, env, seed=1): y = np.random.default_rng(seed).normal(size=int(d * SR)); y = eq(y[:, None], lo=lo, hi=hi)[:, 0]; return norm(y * env(np.linspace(0, 1, len(y))), 1)
def wet(y, k=.2, tail=1.2):
    x = np.concatenate([y, np.zeros(int(tail * SR))]); return x + reverb(np.stack([x, x], 1) * k).mean(1)
def formant(f, vow, d, env, br=.02, seed=2):  # small creature voices: glottal pulses through moving vowel formants
    t = T(d); u = t / d; ff = np.interp(u, np.linspace(0, 1, len(f)), f) * (1 + .012 * np.sin(2 * np.pi * 7 * t)); ph = np.cumsum(ff) / SR; src = 2 * (ph % 1) - 1; src = lfilter([1], [1, -.75], src) + np.random.default_rng(seed).normal(size=len(t)) * br * 8; o = np.zeros(len(t)); B = 128; zs = [np.zeros(2) for _ in range(3)]
    for i in range(0, len(t), B):
        for k in range(3):
            fc = np.interp(u[i], np.linspace(0, 1, len(vow)), [v[k] for v in vow]); bw = 90 + fc * .07; r = np.exp(-np.pi * bw / SR); a = [1, -2 * r * np.cos(2 * np.pi * fc / SR), r * r]; y, zs[k] = lfilter([1 - r], a, src[i:i + B], zi=zs[k]); o[i:i + B] += y * (1, .7, .35)[k]
    return norm(o * env(u), 1)
hump = lambda a=.12, p=1.4: (lambda u: np.minimum(1, u / a) * np.clip(1 - u, 0, 1) ** p)
G = {}
wood = lambda n, v=90: notes(12, [(0, .12, n, v)], L=.5)
G['tap'] = (mix((trim(wood(79)), .7, 0), (load('drop_002.ogg'), .5, 0)), .34)
G['select'] = (wet(mix((trim(wood(76)), .7, 0), (trim(wood(83)), .8, .055), (notes(9, [(.055, .2, 95, 60)], L=.9), .18, 0)), .12, .5), .36)
G['pop'] = (mix((sweep(320, 980, .075, .7), 1, 0), (sweep(700, 1500, .04), .4, .02)), .34)
G['tick'] = (trim(notes(0, [(0, .1, 76, 96)], 128, .3)), .30)
G['buzz'] = (mix((trim(wood(55)), .8, 0), (trim(wood(50)), .9, .11), (sweep(150, 120, .20, harm=((1, 1), (2, .5), (3, .35), (5, .2))), .30, 0)), .38)
ch = notes(9, [(0, .3, 88, 92), (.07, .6, 93, 100)], L=1.1); G['coin'] = (mix((ch, .75, 0), (load('handleCoins2.ogg'), .30, 0), (notes(11, [(0, .2, 76, 70), (.07, .4, 81, 80)], L=.8), .30, 0)), .42)
G['combo'] = (wet(mix((notes(9, [(i * .06, .3, n, 84 + i * 6) for i, n in enumerate((76, 80, 83, 88))], L=1), .8, 0), (notes(12, [(i * .06, .2, n - 12, 90) for i, n in enumerate((76, 80, 83, 88))], L=.8), .5, 0)), .15, .5), .42)
G['flourish'] = (wet(mix((notes(46, [(i * .035, .8, n, 74 + i * 3) for i, n in enumerate((67, 71, 74, 79, 83, 86, 91))], L=1.6), .8, 0), (notes(9, [(.22, .7, 91, 90), (.30, .7, 95, 84)], L=1.6), .5, 0)), .25, .8), .44)
G['ability'] = (wet(mix((notes(46, [(i * .028, .7, 60 + n, 70 + i * 3) for i, n in enumerate((0, 4, 7, 12, 16, 19, 24, 28, 31, 36))], L=1.6), .8, 0), (noise(.55, 1200, 7000, lambda u: u ** 1.5 * (1 - u) ** .6), .16, 0)), .25, .8), .42)
G['adopt'] = (wet(mix((notes(48, [(0, 1.5, n, 74) for n in (60, 64, 67, 72)] + [(.5, 1.4, 76, 80)], L=2.4), .5, 0), (notes(46, [(i * .09, 1, n, 84) for i, n in enumerate((60, 64, 67, 72, 76, 79, 84))], L=2.4), .75, 0), (notes(9, [(.63, .9, 88, 84), (.78, 1, 91, 84)], L=2.4), .4, 0)), .3, 1), .46)
G['pay'] = (wet(mix((load('handleCoins.ogg'), .45, 0), (notes(9, [(.16, .5, 96, 104), (.16, .5, 91, 80)], L=1.2), .55, 0), (notes(12, [(.0, .2, 72, 90), (.08, .2, 76, 90), (.16, .3, 79, 96), (.24, .4, 84, 100)], L=1.1), .75, 0)), .16, .7), .46)
G['win'] = (wet(mix((notes(61, [(0, .14, 67, 96), (.15, .14, 72, 98), (.30, .14, 76, 100)] + [(.46, .9, n, 98) for n in (67, 72, 76, 79)], L=2.2), .55, 0), (notes(9, [(i * .07 + .46, .5, n, 88) for i, n in enumerate((84, 88, 91, 96))], L=2.2), .5, 0), (notes(0, [(0, .2, 38, 60), (.46, .3, 49, 74), (.46, .2, 36, 100)], 128, 2.2), .35, 0)), .25, .9), .48)
G['shortfall'] = (wet(notes(71, [(0, .30, 64, 70), (.32, .30, 60, 66), (.64, .8, 57, 62)], L=1.8), .3, .8), .36)
G['relief'] = (wet(mix((notes(73, [(0, .22, 67, 74), (.2, .7, 72, 82)], L=1.4), .5, 0), (notes(46, [(0, .8, 60, 70), (.07, .8, 64, 70), (.14, .8, 67, 74), (.21, 1, 72, 80)], L=1.6), .7, 0)), .25, .8), .42)
bo = lambda d=.42: (lambda t: np.sin(2 * np.pi * np.cumsum(170 + 60 * np.sin(2 * np.pi * 21 * t) * np.exp(-t * 6) + 60 * t / d) / SR) * np.exp(-t * 7))(T(d))
G['collide'] = (mix((notes(0, [(0, .3, 43, 112)], 128, .7), .8, 0), (bo(), .5, .02), (notes(0, [(0, .2, 37, 90)], 128, .4), .4, 0)), .50)
G['jump'] = (mix((sweep(300, 760, .20, .8, ((1, 1), (2, .25))), .5, 0), (noise(.26, 700, 5000, lambda u: np.sin(np.pi * u) ** 1.5), .28, 0)), .30)
G['whoosh'] = (sum(noise(.38, lo, hi, lambda u, c=c: np.exp(-((u - c) / .2) ** 2), 3 + i) * g for i, (lo, hi, c, g) in enumerate(((300, 900, .3, .5), (900, 2400, .45, .6), (2400, 6000, .6, .35)))), .30)
G['paper'] = (load('bookFlip2.ogg'), .34); G['door'] = (load('doorOpen_1.ogg'), .34); G['cloth'] = (load('cloth1.ogg'), .32)
G['yawn'] = (formant([330, 430, 400, 260, 210], [(500, 1300, 2600), (850, 1500, 2700), (700, 1200, 2500), (380, 900, 2300)], .95, lambda u: np.sin(np.pi * u ** .7) ** 1.2, .06), .30)
G['cup'] = (wet(mix((load('glass_001.ogg'), .7, 0), (load('glass_002.ogg'), .35, .07)), .10, .3), .34)
G['bell'] = (wet(mix((notes(9, [(0, .8, 100, 96), (.11, .9, 97, 84)], L=1.6), .8, 0), (notes(14, [(0, .5, 88, 60)], L=1.4), .16, 0)), .2, .5), .34)
G['shutter'] = (mix((noise(.03, 1500, 8000, lambda u: (1 - u) ** 2, 5), .9, 0), (noise(.05, 800, 5000, lambda u: (1 - u) ** 2, 6), .7, .085), (trim(wood(60)), .2, .0)), .36)
G['splat'] = (mix((noise(.22, 180, 1300, lambda u: np.minimum(1, u / .05) * (1 - u) ** 2 * (1 + .6 * np.sin(u * 70)), 8), .9, 0), (sweep(210, 80, .16), .7, 0)), .42)
G['step'] = (mix((sweep(180, 90, .06), .6, 0), (noise(.05, 500, 2500, lambda u: (1 - u) ** 3, 9), .25, 0)), .16)
G['crowd'] = (wet(mix(*[(formant([260 * k, 330 * k, 290 * k], [(700, 1200, 2600), (800, 1300, 2700)], .5, hump(.2, .8), .05, i), .3, i * .02) for i, k in enumerate((1, 1.26, 1.5))]), .3, .6), .20)
b1 = load('dog_bark.wav'); G['dog'] = (wet(mix((rate(b1, 1.04), .9, 0), (rate(b1, 1.12), .8, .21)), .05, .2), .46); G['dog2'] = (wet(rate(b1, .97), .05, .2), .44)
G['cat'] = (wet(trim(eq(load('kitten_mew.wav')[:, None], lo=300)[:, 0]), .08, .3), .40); G['cat2'] = (wet(trim(eq(load('cat_mew.wav', .5)[:, None], lo=300)[:, 0]), .08, .3), .40)
pr = load('cat_purr.wav', .1, 1.7); pr = np.tanh(eq(pr[:, None], lo=60)[:, 0] * 5); G['purr'] = (pr * np.interp(np.arange(len(pr)), [0, .25 * SR, len(pr) - .4 * SR, len(pr)], [0, 1, 1, 0]), .30)
fl = lambda s: noise(.045, 2500, 9000, lambda u: (1 - u) ** 2, s); hs = noise(.62, 4200, 9800, lambda u: np.minimum(1, u / .16) * (1 - u) ** .8 * (.8 + .2 * np.sin(u * 55)), 12)
G['snake'] = (mix((hs, .8, 0), (fl(4), .4, .66), (fl(5), .4, .73)), .24); G['snake2'] = (mix((fl(6), .5, 0), (fl(7), .5, .07), (noise(.34, 4600, 9800, hump(.25, 1), 13), .7, .16)), .22)
sq = lambda f, d=.13: formant(f, [(620, 1900, 3300), (460, 2300, 3500)], d, hump(.15, 1), .015)
G['turtle'] = (wet(mix((sq([520, 700, 660]), .9, 0), (sq([640, 860, 780], .19), .9, .17)), .08, .3), .36); G['turtle2'] = (wet(sq([600, 640, 520], .24), .08, .3), .34)
wh = lambda f0, f1, d: sweep(f0, f1, d, .8, ((1, 1), (2, .22), (3, .06)), hump(.12, 1.0), .01)
G['capybara'] = (wet(mix((wh(1350, 1950, .10), .8, 0), (wh(1450, 2150, .11), .85, .13), (wh(1500, 1250, .17), .7, .27)), .10, .3), .30); G['capybara2'] = (wet(mix(*[(wh(980 + i * 60, 1220 + i * 60, .05), .6, i * .065) for i in range(5)]), .08, .3), .28)
def loop(y, x=.8):  # crossfade the ends so noise beds repeat without a seam
    n = int(x * SR); a, b = y[:n], y[-n:]; w = np.linspace(0, 1, n); y = y[:-n].copy(); y[:n] = a * np.sqrt(w) + b * np.sqrt(1 - w); return y
def rain():
    d = 11; y = eq(rs.normal(size=(int(d * SR), 1)), lo=500, hi=6500)[:, 0] * .5 + eq(rs.normal(size=(int(d * SR), 1)), lo=120, hi=500)[:, 0] * .5
    y = norm(y, .30)
    for _ in range(420): t = rs.uniform(0, d - .1); f = rs.uniform(900, 3200); p = sweep(f, f * 1.25, .022); i = int(t * SR); y[i:i + len(p)] += p * rs.uniform(.03, .20)
    return loop(y)
def birds():
    d = 13; y = norm(eq(rs.normal(size=(int(d * SR), 1)), lo=200, hi=900)[:, 0], .05)
    for t0, f, k, st, g in ((.6, 3600, 3, .13, .5), (3.1, 4700, 5, .09, .35), (5.4, 3100, 2, .22, .45), (7.4, 4200, 4, .11, .4), (9.6, 3500, 3, .13, .5), (11.0, 5200, 4, .08, .25)):
        c = mix(*[(sweep(f * (1 + .07 * (i % 2)), f * (1.22 - .1 * (i % 3)), st * .8, .7, env=lambda u: np.sin(np.pi * u) ** 1.2), g, i * st) for i in range(k)]); c = wet(c, .5, .8); i = int(t0 * SR); y[i:i + len(c)] += c[:len(y) - i] * .5
    return loop(y)
def waves():
    d = 13; t = T(d); w = .5 + .5 * np.sin(2 * np.pi * t / 6.1 - 1); n = rs.normal(size=(len(t), 1)); return loop(norm(eq(n, lo=90, hi=600)[:, 0] * (.35 + .65 * w) * 1.4 + eq(n, lo=900, hi=5200)[:, 0] * w ** 2.4 * .55, .5))
def fire():
    d = 11; y = norm(eq(rs.normal(size=(int(d * SR), 1)), lo=70, hi=420)[:, 0], .16)
    for _ in range(150): t = rs.uniform(0, d - .1); p = noise(rs.uniform(.006, .022), 900, 7000, lambda u: (1 - u) ** 3, int(t * 1e4)); i = int(t * SR); y[i:i + len(p)] += p * rs.uniform(.05, .5) ** 1.5
    for t0 in np.arange(.4, d - 1, 1.7): c = np.concatenate([sweep(4300, 4250, .035, env=lambda u: np.sin(np.pi * u)), np.zeros(int(.03 * SR))] * 4); i = int(t0 * SR); y[i:i + len(c)] += c * .05
    return loop(y)
if __name__ == '__main__':
    out = [np.zeros(int(.12 * SR))]; out[0][int(.05 * SR)] = 0; mk = sweep(2000, 2000, .012, env=lambda u: np.sin(np.pi * u)) * .5; out[0][int(.05 * SR):int(.05 * SR) + len(mk)] = mk; pos = len(out[0]); M = {}
    for k, (y, p) in G.items():
        y = trim(y, .006); y = norm(y, p * 1.5); gap = np.zeros(int(.09 * SR)); M[k] = [round(pos / SR, 4), round(len(y) / SR + .02, 4)]; out += [y, gap]; pos += len(y) + len(gap)
    y = np.concatenate(out); print('sprite', round(len(y) / SR, 1), 's', len(M), 'sounds, peak', round(abs(y).max(), 2)); mp3(np.stack([y, y], 1), f'{H}/out/sfx.mp3', 72, loop=False, mono=True); json.dump(M, open(f'{H}/out/sfx.json', 'w'))
    for n, f in dict(rain=rain, birds=birds, waves=waves, fire=fire).items(): y = norm(f(), .6); json.dump(dict(L=len(y) / SR), open(f'{H}/out/a_{n}.json', 'w')); mp3(np.stack([y, y], 1), f'{H}/out/a_{n}.mp3', 48, mono=True); print(n, round(len(y) / SR, 1))
