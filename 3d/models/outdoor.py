"""Trees, parks, beaches and mountains."""
from tk import *
from props import wood, leaf, blade, model, W1, W2, W3, paw, finish as _f
def puff(blobs, c, tris=1500, res=60, k=.10, y0=.8, y1=2.2): return org(U(k, *[ell(p, r if isinstance(r, tuple) else (r, r * .92, r)) for p, r in blobs]), lambda P, N: (lambda t: hx(lite(c, -.16)) * (1 - t) + hx(lite(c, .16)) * t)(np.clip((P[:, 1] - y0) / (y1 - y0) * .55 + N[:, 1] * .30 + .18, 0, 1)[:, None]) * (1 + .035 * np.sin(P[:, 0] * 21) * np.sin(P[:, 1] * 23) * np.sin(P[:, 2] * 19))[:, None], tris, res)
def trunk(h, r, c='#9A6B45', roots=4, lean=0): return [tube([(0, 0, 0), (lean * .3, h * .45, 0), (lean, h, 0)], [r * 1.25, r * .9, r * .62], 12, wood(c, .16, 1, 40), 7)] + [tube([(math.sin(a) * r * .5, r * 1.0, math.cos(a) * r * .5), (math.sin(a) * r * 1.7, r * .35, math.cos(a) * r * 1.7), (math.sin(a) * r * 2.4, -.02, math.cos(a) * r * 2.4)], [r * .5, r * .42, r * .2], 8, wood(c, .16, 1, 40), 4) for a in np.linspace(.4, 6.7, roots + 1)[:-1]]
def flower_patch(cols, seed, n=9, R=.34):
    r = np.random.RandomState(seed); o = []
    for i in range(n):
        a, d = r.rand() * 6.28, R * math.sqrt(r.rand()); x, z = math.sin(a) * d, math.cos(a) * d; h = .13 + r.rand() * .12; c = cols[i % len(cols)]
        o += [tube([(x, 0, z), (x + .01, h, z)], .006, 5, '#6FAE79', 2), *[ball((.026, .013, .026), c, (x + .01 + math.sin(k * 1.257) * .030, h + .006, z + math.cos(k * 1.257) * .030), (0, 0, 0), 8, 5) for k in range(5)], ball((.018, .014, .018), '#F6C445' if c != '#F6C445' else '#C98B3C', (x + .01, h + .014, z), None, 8, 6), blade(.09, .016, '#7DB277', (x, .01, z), (38, r.rand() * 360, 0))]
    return o
def grass_tuft(seed, n=7): r = np.random.RandomState(seed); return [blade(.12 + r.rand() * .09, .012, ('#86C07F', '#73B070', '#97CC8C')[i % 3], (r.rand() * .08 - .04, -.01, r.rand() * .08 - .04), (12 + r.rand() * 26, i * 360 / n + r.rand() * 30, 0), .4) for i in range(n)]
def build():
    o = []
    o.append(model('tree_a', ('wood', trunk(1.15, .10)), ('soft', [puff([((0, 1.62, 0), .52), ((-.36, 1.36, .08), .36), ((.38, 1.40, .04), .38), ((.05, 1.95, -.02), .36), ((.08, 1.38, .30), .33), ((-.05, 1.42, -.32), .33)], '#7CBF7A', 1700)])))
    o.append(model('tree_b', ('wood', trunk(1.35, .085, '#A87650', lean=.05)), ('soft', [puff([((.04, 1.75, 0), (.42, .60, .42)), ((-.14, 1.40, .10), .34), ((.22, 1.42, .06), .34), ((.02, 2.16, 0), (.27, .30, .27))], '#5FAE8C', 1500)])))
    o.append(model('tree_c', ('wood', trunk(1.05, .095, '#8F6345')), ('soft', [puff([((0, 1.50, 0), .50), ((-.40, 1.40, .0), .33), ((.40, 1.36, .05), .34), ((.02, 1.80, 0), .34), ((0, 1.34, .32), .32)], '#F2A6B8', 1700), *[ball(.03, '#FFE3EA', (math.sin(a) * r, y, math.cos(a) * r), None, 8, 6) for a, r, y in ((.3, .50, 1.55), (1.2, .52, 1.62), (-.5, .47, 1.74), (-1.1, .56, 1.45), (.0, .40, 1.93), (.7, .62, 1.38), (-.2, .62, 1.38))]])))
    lay = [lathe([(0, y - .02), (.05, y - .02), (r * .8, y + .01), (r, y - .03), (r * .985, y + .015), (r * .55, y + h * .48), (.02, y + h), (0, y + h)], 22, lambda P, N, y=y, h=h: (lambda t: hx('#3F8470') * (1 - t) + hx('#74B89A') * t)(np.clip((P[:, 1] - y) / h * .8 + .12 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 11), 0, 1)[:, None])) for y, r, h in ((.42, .62, .70), (.86, .50, .62), (1.26, .37, .58))]
    o.append(model('pine', ('wood', trunk(.5, .085, '#8F6345', 4)), ('soft', lay)))
    fr = []
    for i in range(9):
        a = i * 40 + (i % 2) * 9; L = .92; t = .42 + (i % 3) * .16
        pts = [(0, 0, 0), (0, .16 * (1.5 - t), L * .35), (0, .08 * (1 - t), L * .7), (0, -.30 * t - .06, L)]
        c = catmull(np.array(pts), 9); rib = tube([tuple(p) for p in c], [.016 * (1 - k / len(c)) + .004 for k in range(len(c))], 5, '#6FAE79', raw=True); lv = [rib]
        for k in range(2, len(c) - 1):
            w = .17 * math.sin(math.pi * min(1, (k + 1.5) / len(c))) + .035
            for s in (-1, 1): lv.append(blade(w * 1.35, .030, ('#69B07A', '#7FC08A')[k % 2], (0, 0, 0), None, .3, 3).xf((0, 0, 0), (62, 0, 0)).xf(tuple(c[k]), (14, s * 62, 0)))
        fr.append(join(lv).xf((0, 0, 0), (0, a, 0)).xf((.34, 2.12, 0)))
    pt = [tube([(0, -.05, 0), (.05, .6, 0), (.16, 1.3, 0), (.34, 2.12, 0)], [.105, .085, .07, .06], 14, lambda P, N: np.tile(hx('#B98A5C'), (len(P), 1)) * (1 + .13 * np.sin(P[:, 1] * 56))[:, None], 10)]
    o.append(model('palm', ('wood', pt), ('soft', fr), ('vinyl', [ball(.075, '#8A5A3A', (.34 + math.sin(a) * .085, 2.04, math.cos(a) * .085), None, 12, 8) for a in (.4, 2.5, 4.6)])))
    o.append(model('bush', ('soft', [puff([((0, .20, 0), .27), ((-.24, .15, .04), .20), ((.25, .16, .02), .21), ((.05, .32, -.02), .18)], '#82C184', 900, 48, .07, 0, .5)])))
    o.append(model('bush_b', ('soft', [puff([((0, .22, 0), .29), ((-.22, .16, .05), .20), ((.24, .17, .03), .20)], '#5FAE8C', 800, 48, .07, 0, .5), *[ball(.030, c, (math.sin(a) * r, y, .02 + math.cos(a) * r), None, 8, 6) for a, r, y, c in ((.2, .29, .28, '#FFF6E6'), (-.6, .33, .24, '#F6B7C4'), (.9, .35, .24, '#F6B7C4'), (.3, .20, .43, '#FFF6E6'), (-.3, .28, .36, '#F6B7C4'))]])))
    o.append(model('flowers_a', ('soft', flower_patch(['#F28B82', '#FFF6E6', '#F6C445'], 1)))); o.append(model('flowers_b', ('soft', flower_patch(['#A896EE', '#FFF6E6', '#F2A6B8'], 2))))
    o.append(model('tuft', ('soft', grass_tuft(3)))); o.append(model('tuft_b', ('soft', grass_tuft(5, 5))))
    o.append(model('rock', ('vinyl', [org(U(.06, ell((0, .10, 0), (.24, .17, .19)), ell((.17, .06, .06), (.14, .11, .13))), paint('#B6B0C2', (lambda p: .16 - p[:, 1], '#A29BB2', .05), top=.1, y0=.1, y1=.28), 460, 38)])))
    o.append(model('fence', ('wood', [q for x in (-.8, 0, .8) for q in (rbox((.09, .56, .09), .022, 2, '#FFF3DE', (x, 0, 0), base=True), org(ell((x, .575, 0), (.055, .03, .055)), '#F1DFC0', 60, 14))] + [rbox((1.62, .07, .035), .014, 2, '#FFF3DE', (0, y, .0), base=True, div=(8, 1, 1)) for y in (.17, .37)])))
    bl = [rbox((1.24, .035, .085), .012, 2, wood(W1, .08), (0, .36, z), base=True, div=(6, 1, 1)) for z in (-.10, 0, .10)] + [rbox((1.24, .085, .03), .012, 2, wood(W1, .08), (0, y, -.17 - (y - .4) * .18), (-10, 0, 0), base=True, div=(6, 1, 1)) for y in (.47, .59, .71)]
    o.append(model('bench', ('wood', bl), ('vinyl', [q for s in (-1, 1) for q in (tube([(s * .52, 0, .14), (s * .52, .34, .12), (s * .52, .345, -.12), (s * .52, .82, -.25)], .022, 8, '#4A6B66', 7), tube([(s * .52, .34, -.10), (s * .52, 0, -.20)], .022, 8, '#4A6B66', 3), tube([(s * .52, .35, .12), (s * .52, .53, .12), (s * .52, .55, -.17)], .018, 8, '#4A6B66', 6))])))
    LP = '#3F5F66'
    o.append(model('lamppost', ('vinyl', [lathe([(0, 0), (.12, 0), (.125, .03), (.09, .06), (.075, .16), (.045, .20), (.035, .24), (.032, 1.9), (.05, 1.94), (.09, 1.96), (.09, 1.99), (0, 1.99)], 20, LP), lathe([(.15, 2.30), (.155, 2.32), (.06, 2.42), (.02, 2.44), (.018, 2.48), (0, 2.49)], 20, LP), *[tube([(math.sin(a) * .085, 1.98, math.cos(a) * .085), (math.sin(a) * .135, 2.32, math.cos(a) * .135)], .008, 5, LP, 1) for a in np.linspace(.4, 6.7, 5)[:-1]]]), ('@bulb', 'glow', [org(ell((0, 2.14, 0), (.075, .10, .075)), '#FFF1C4', 200, 26)])))
    cl = lambda s, b: model(s, ('soft', [org(I(.05, U(.12, *[ell(p, (r, r * .84, r * .8)) for p, r in b]), half((0, -1, 0), .12)), '#FFFFFF', 900, 50)]), floor=None, dist=.5)
    o += [cl('cloud_a', [((0, .1, 0), .42), ((-.48, 0, .03), .30), ((.48, .02, .0), .33), ((.12, .28, -.05), .30), ((-.84, -.05, 0), .17), ((.84, -.05, 0), .19)]), cl('cloud_b', [((0, .06, 0), .36), ((-.36, -.02, 0), .25), ((.38, -.01, .02), .26), ((.66, -.05, 0), .15)])]
    def hills(name, cs, seed):
        r = np.random.RandomState(seed); hs = []
        for k, (c, z, h) in enumerate(cs):
            xs = np.linspace(-14, 14, 90); ph = r.rand(3) * 6; ys = h * (.62 + .24 * np.sin(xs * .42 + ph[0]) + .14 * np.sin(xs * .95 + ph[1])); g = grid(28, 3, 89, 8, '#fff'); v = g.v.copy(); u = v[:, 2] / 3 + .5; yy = np.interp(v[:, 0], xs, ys); v[:, 1] = yy * np.sin((1 - u) * math.pi / 2) ** .8; v[:, 2] = z + np.cos((1 - u) * math.pi / 2) * 2.2
            t = np.clip(v[:, 1] / h, 0, 1)[:, None]; col = (hx(lite(c, -.10)) * (1 - t) + hx(lite(c, .16)) * t); n = np.stack([-np.gradient(ys, xs)[np.clip(((v[:, 0] + 14) / 28 * 89).astype(int), 0, 89)], np.full(len(v), .9), u * .8], 1); n /= np.linalg.norm(n, axis=1)[:, None]; hs.append(Mesh(v, n, g.f, col))
        m = Model(name); m.add('root', 'matte', *hs); m._bake = None; return m
    o += [hills('hills', [('#A9D6B4', -5.2, 3.0), ('#93C9A0', -3.0, 2.1), ('#82BF8D', -1.0, 1.25)], 3), hills('hills_dusk', [('#B99CC9', -5.2, 3.0), ('#9A8CC0', -3.0, 2.1), ('#7FA79A', -1.0, 1.25)], 3)]
    mt = []
    for x, z, w, h, c in ((-4.2, -4, 3.4, 4.6, '#8B87B8'), (.4, -5.5, 4.4, 6.0, '#7B77AC'), (4.8, -4.2, 3.6, 4.4, '#9691C2')):
        f = lambda p, x=x, z=z, w=w, h=h: (np.hypot((p[:, 0] - x), (p[:, 2] - z) * 1.4) + .28 * np.sin(np.arctan2(p[:, 0] - x, p[:, 2] - z) * 5 + x) * (1 - np.clip(p[:, 1] / h, 0, 1)) - w * np.maximum(1 - p[:, 1] / h, 0) ** 1.12 * 1.0) * .62
        f2 = lambda p, f=f, h=h: np.maximum(np.where(p[:, 1] > h * .97, np.maximum(f(p), p[:, 1] - h * .97), f(p)), -p[:, 1])
        mt.append(org(f2, paint(c, (lambda p, h=h, x=x: h * .64 + .30 * np.sin(p[:, 0] * 4.2 + x) + .16 * np.sin(p[:, 0] * 9.5) - p[:, 1], '#FFFBF4', .06), bottom=.0, top=.05, y0=0, y1=h), 2600, 60, ((x - w * 1.25, -.05, z - w), (x + w * 1.25, h * 1.05, z + w))))
    m = Model('mountains'); m.add('root', 'matte', *mt); m._bake = None; o.append(m)
    # picnic
    ch = lambda P, N: np.where(((np.floor(P[:, 0] / .13) + np.floor(P[:, 2] / .13)) % 2 == 0)[:, None], hx('#F28B82'), hx('#FFF6E6'))
    o.append(model('blanket', ('soft', [grid(1.56, 1.17, 60, 45, ch, (0, .016, 0), hf=lambda x, z: .006 * np.sin(x * 9) * np.cos(z * 8))]), floor=None))
    o.append(model('picnic', ('wood', [org(box((0, .13, 0), (.19, .115, .13), .03), wood('#C98F55', .16, 0, 70), 700, 44), rbox((.41, .035, .29), .012, 2, W3, (0, .23, 0), base=True), tube([(-.16, .24, 0), (-.13, .42, 0), (.13, .42, 0), (.16, .24, 0)], .014, 8, W3, 7)]), ('soft', [org(ell((.13, .26, .08), (.10, .012, .09)), '#F28B82', 160, 26)]), ('vinyl', [org(U(.01, sph((.34, .055, .10), .055)), '#E4574B', 200, 26), tube([(.34, .10, .10), (.35, .135, .10)], .004, 5, '#6B4A3A', 2)])))
    for m in o: pass
    return _f([m for m in o if m._bake]) + [m for m in o if not m._bake]
if __name__ == '__main__': pack(build(), sys.argv[1])
