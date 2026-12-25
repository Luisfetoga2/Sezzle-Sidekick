"""Everything you can pick up, ride, eat or furnish with."""
from tk import *
from pets import flower, royal_mesh, bow_mesh
W1, W2, W3 = '#D8A56E', '#B9824E', '#8F6038'
def wood(c, k=.10, ax=0, f=46, s=0):
    """painted wood grain running along axis ax"""
    o = [i for i in range(3) if i != ax]
    def g(P, N):
        n = np.sin(P[:, o[0]] * f * 2.1 + P[:, o[1]] * f * 1.7 + s + np.sin(P[:, ax] * 6 + s) * 1.1) * .5 + np.sin(P[:, o[0]] * f * 5 + P[:, ax] * 3 + s * 2) * .3
        return np.tile(hx(c), (len(P), 1)) * (1 + k * n[:, None] * .6)
    return g
def leaf(l=.12, w=.05, c='#7DB277', at=(0, 0, 0), rot=None, curl=.25):
    f = lambda p: ell((0, l / 2, 0), (w, l / 2 * 1.06, .006))(p + np.stack([0 * p[:, 0], 0 * p[:, 0], curl * p[:, 1] ** 2 / l], 1))
    return org(f, paint(c, (lambda p: np.abs(p[:, 0]) - .0022, lite(c, -.22), .002), top=.12, y0=0, y1=l), 260, 34, ((-w * 1.3, -.02, -.12), (w * 1.3, l * 1.12, .05))).xf(at, rot)
def blade(l=.12, w=.02, c='#7DB277', at=(0, 0, 0), rot=None, curl=.5, n=5):
    """cheap folded leaf, visible from both sides"""
    v, f, N = [], [], []
    for sd in (1, -1):
        b = len(v)
        for i in range(n + 1):
            t = i / n; ww = w * math.sin(math.pi * (t * .86 + .14)) ** .8; y = l * t; z = -curl * l * t * t
            for x, zz in ((-ww, .35 * ww), (0, 0), (ww, .35 * ww)): v.append((x, y, z + zz)); q = V(-x * .35 / max(ww, .001), 2 * curl * t, 1) * sd; N.append(q / np.linalg.norm(q))
        for i in range(n):
            for k in (0, 1):
                a, d, e, g = b + i * 3 + k, b + i * 3 + k + 1, b + (i + 1) * 3 + k, b + (i + 1) * 3 + k + 1
                f += [(a, d, g), (a, g, e)] if sd > 0 else [(a, g, d), (a, e, g)]
    v = np.array(v); t = np.clip(v[:, 1] / l, 0, 1)[:, None]; return Mesh(v, np.array(N), np.array(f), hx(lite(c, -.10)) * (1 - t) + hx(lite(c, .14)) * t).xf(at, rot)
def model(name, *parts, floor=0, dist=.3, extra=None):
    m = Model(name)
    for p in parts:
        nd = 'root'
        if len(p) == 3 and isinstance(p[0], str) and p[0].startswith('@'): nd = p[0][1:]; m.ix.get(nd) is None and m.node(nd); p = p[1:]
        m.add(nd, p[0], p[1])
    if extra: m.nodes[0]['extra'] = extra
    m._bake = (floor, dist); return m
def weave_wall(R, h, y, c1='#D3A066', c2='#B67F45', n=26, rows=5, r=.009, rx=1, rz=1):
    o = []
    for j in range(rows):
        yy = y + h * (j + .5) / rows; pts = [(math.sin(a) * (R + (.006 if (i + j) % 2 else -.004)) * rx, yy, math.cos(a) * (R + (.006 if (i + j) % 2 else -.004)) * rz) for i, a in enumerate(np.linspace(0, 2 * math.pi, n * 2 + 1)[:-1])]
        o.append(tube(pts, h / rows * .56, 6, c1 if j % 2 else lite(c1, -.06), raw=True, closed=True, flat=1))
    return o + [tube([(math.sin(a) * R * rx, y, math.cos(a) * R * rz), (math.sin(a) * R * rx * 1.01, y + h, math.cos(a) * R * rz * 1.01)], r, 5, c2, 2) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]]
def paw(s, c, at, rot=None, d=.006): return join([org(ell((0, -.15 * s, 0), (.36 * s, .3 * s, d)), c, 200, 26), *[org(ell((x * s, y * s, 0), (.13 * s, .17 * s, d * .9)), c, 90, 18) for x, y in ((-.42, .16), (-.16, .42), (.16, .42), (.42, .16))]]).xf(at, rot)

# ---------------------------------------------------------------- starter kit
def beds():
    R = '#E27C72'; out = []
    base = org(U(.02, tor((0, .10, 0), .36, .095, sx=1.14, sz=.92, ry=1.05), cyl((0, .05, 0), .36, .05, .03)), paint(R, (lambda p: np.abs(p[:, 1] - .118) - .004, '#FBE6D4', .003), top=.05, y0=.1, y1=.2), 4200, 80)
    cush = org(ell((0, .085, 0), (.335, .062, .262)), paint('#FFF1DE', (lambda p: np.abs(np.hypot(p[:, 0] / 1.27, p[:, 2]) - .15) - .003, '#F1D3BA', .003)), 1500, 60)
    out.append(model('bed_dog', ('soft', [base, cush]), ('soft', [paw(.10, '#F0A79C', (0, .142, .10), (-82, 0, 0)), extr([(x * .05, y * .05) for x, y in heart()], .012, .004, '#FBE6D4', (0, .10, .432), (-10, 0, 0))]), extra=dict(y=.12)))
    T = '#5FA9A5'; nest = [tube([(math.sin(a) * (.33 + .02 * j) , .045 + j * .052, math.cos(a) * (.33 + .02 * j)) for a in np.linspace(0, 2 * math.pi, 49)[:-1]], .036, 9, (lambda P, N, j=j: hx(T) * (1 + .13 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 46 + j * 2)[:, None])), raw=True, closed=True) for j in range(4)]
    out.append(model('bed_cat', ('soft', nest), ('soft', [org(ell((0, .08, 0), (.33, .07, .33)), paint('#F6EEDC', (lambda p: np.abs(p[:, 0]) - .003, '#DCCFB4', .003), (lambda p: np.abs(p[:, 2]) - .003, '#DCCFB4', .003)), 1400, 56), ball((.020, .010, .020), '#E2D3B4', (0, .15, 0), None, 12, 8), *[ball(.034, c, (math.sin(a) * .40, .20, math.cos(a) * .40), None, 12, 8) for a, c in ((.5, '#F6C445'), (-.5, '#F28B82'))]]), extra=dict(y=.13)))
    def tray(w, d, fill, wall=.12):
        return [rbox((w, .05, d), .018, 2, W3, base=True), rbox((w, wall, .035), .012, 2, wood(W1), (0, .03, d / 2 - .018), base=True), rbox((w, wall, .035), .012, 2, wood(W1), (0, .03, -d / 2 + .018), base=True), rbox((.035, wall, d - .02), .012, 2, wood(W2, ax=2), (w / 2 - .018, .03, 0), base=True), rbox((.035, wall, d - .02), .012, 2, wood(W2, ax=2), (-w / 2 + .018, .03, 0), base=True),
                grid(w - .06, d - .06, 22, 16, fill, (0, .105, 0), hf=lambda x, z: .010 * np.sin(x * 17 + 1) * np.cos(z * 15))]
    sand = lambda P, N: hx('#EBD3A0') * (1 + .06 * np.sin(P[:, 0] * 190) * np.sin(P[:, 2] * 170))[:, None]
    glass = lambda w, d, h: [rbox((w - .02, h, .008), .003, 1, '#dff5ee', (0, .14, -d / 2 + .02), base=True), rbox((.008, h * .8, d * .55), .003, 1, '#dff5ee', (-w / 2 + .02, .14, -d * .2), base=True), rbox((.008, h * .8, d * .55), .003, 1, '#dff5ee', (w / 2 - .02, .14, -d * .2), base=True)]
    rock = lambda s, at, c='#A9A6B4': org(U(.05, ell((0, .03, 0), (.10, .06, .08)), ell((.05, .05, .02), (.06, .06, .05))), paint(c, bottom=.15, y0=0, y1=.1), 420, 34).xf(at, None, s)
    lamp = [tube([(.40, .10, -.30), (.42, .55, -.30), (.34, .70, -.27), (.22, .66, -.20)], .012, 8, '#5C4A6B', 7), lathe([(.03, .09), (.045, .07), (.085, 0, 'c'), (.078, .0), (.03, .06)], 20, '#6C4CF5', (.22, .57, -.19), (18, 0, 24))]
    out.append(model('bed_turtle', ('wood', tray(.98, .72, sand)), ('vinyl', [rock(.95, (-.34, .09, -.2)), rock(.6, (-.40, .09, .08), '#BDB7C4'), *lamp, leaf(.17, .035, '#6FAE79', (-.22, .10, -.27), (-20, 0, 12)), leaf(.15, .032, '#82BD84', (-.18, .10, -.27), (-26, 30, -18)), leaf(.13, .03, '#6FAE79', (-.26, .10, -.27), (-20, -30, 34))]), ('glow', [ball(.032, '#FFE0A0', (.228, .575, -.185), None, 12, 8)]), ('glass', glass(.98, .72, .3)), extra=dict(y=.10)))
    moss = lambda P, N: hx('#8FB878') * (1 + .10 * np.sin(P[:, 0] * 90) * np.sin(P[:, 2] * 85))[:, None]
    br = [tube([(-.42, .12, -.18), (-.2, .30, -.22), (.1, .36, -.2), (.42, .52, -.24)], [.036, .032, .026, .018], 10, wood('#8C6442', .2, 1, 60), 8), tube([(-.05, .34, -.21), (-.02, .48, -.23), (-.10, .60, -.22)], [.02, .015, .008], 8, wood('#8C6442', .2, 1, 60), 6)]
    out.append(model('bed_snake', ('wood', tray(.98, .72, moss)), ('soft', br), ('vinyl', [rock(.8, (.33, .09, -.17)), *[leaf(.13, .034, c, at, r) for c, at, r in (('#6FAE79', (-.10, .58, -.22), (-20, 20, 40)), ('#82BD84', (-.10, .60, -.22), (-30, -20, -10)), ('#6FAE79', (.38, .50, -.24), (-20, 10, -50)), ('#82BD84', (.42, .51, -.24), (-30, 0, 10)), ('#6FAE79', (.1, .36, -.2), (-40, 0, -20)))]]), ('glass', glass(.98, .72, .42)), extra=dict(y=.10)))
    tub = lathe([(0, .0), (.36, .0), (.40, .03), (.435, .20), (.45, .225), (.455, .245), (.44, .262), (.415, .255), (.40, .225), (.38, .08), (0, .07)], 44, paint('#F7F1E6', (lambda p: np.abs(p[:, 1] - .13) - .028, '#8FC7E8', .003), (lambda p: np.abs(p[:, 1] - .13) - .006 - .014 * np.sin(np.arctan2(p[:, 0], p[:, 2]) * 16), '#FFFFFF', .003)))
    out.append(model('bed_capybara', ('vinyl', [tub, *[ball(.035, '#E0B65A', (math.sin(a) * .33, .015, math.cos(a) * .33), None, 10, 7) for a in (.8, 2.3, 3.9, 5.5)]]), ('@water', 'water', [lathe([(0, .205), (.2, .205), (.408, .205)], 40, '#8FD0E8')]), ('@duck', 'vinyl', [x.xf((.20, .195, .20), (0, 30, 0), 1.25) for x in duck()]), extra=dict(y=.07)))
    out[-1].nodes[out[-1].ix['duck']]['pivot'] = V(.20, .195, .20)
    return out
def duck(s=1.0): return [org(U(.02, ell((0, .035, 0), (.045, .034, .058)), ell((0, .06, -.045), (.018, .012, .025), (30, 0, 0)), ell((0, .085, .03), (.031, .030, .030))), '#FFD24D', 700, 44).xf(sc=s), org(ell((0, .080, .062), (.015, .007, .014)), '#F08A3C', 90, 18).xf(sc=s), *[ball(.0055, '#2b2733', (x * .017 * s, .094 * s, .055 * s), None, 8, 6) for x in (-1, 1)]]
def bowls():
    def bowl(c, c2, r=.12, h=.085, icon=None):
        return [lathe([(0, 0), (r, 0), (r * 1.04, .008), (r * .88, h), (r * .84, h + .008), (r * .76, h), (r * .7, h * .5), (0, h * .42)], 30, paint(c, (lambda p: np.abs(p[:, 1] - h * .45) - .004, c2, .003)))] + ([icon] if icon else [])
    kib = lambda n, r, y, c, s=.016: [ball((s, s * .7, s), lite(c, .12 * (i % 3 - 1)), (math.sin(i * 2.4) * r * math.sqrt((i + .5) / n), y + .018 * (1 - (i + .5) / n), math.cos(i * 2.4) * r * math.sqrt((i + .5) / n)), (i * 40, i * 70, 0), 8, 5) for i in range(n)]
    mk = lambda c, r: extr([(x * r, y * r) for x, y in heart()], .008, .003, c, (0, .042, .121), (12, 0, 0))
    o = [model('bowl_dog', ('gloss', bowl('#5FA9A5', '#E9F6F0', icon=mk('#E9F6F0', .022)) + [x.xf((.27, 0, -.02)) for x in bowl('#5FA9A5', '#E9F6F0', .10, .07)]), ('soft', kib(26, .085, .062, '#B07A48')), ('water', [lathe([(0, .056), (.078, .056)], 24, '#A6DBF0').xf((.27, 0, -.02))]))]
    fish = extr([(-.03, 0), (-.012, .014), (.012, .011), (.024, .0), (.036, .012), (.036, -.012), (.024, 0), (.012, -.011), (-.012, -.014)], .008, .002, '#FFF6E6', (0, .042, .121), (12, 0, 0))
    o.append(model('bowl_cat', ('gloss', bowl('#F0A0A0', '#FFF6E6', icon=fish)), ('soft', kib(22, .085, .062, '#C68F62', .014))))
    leaves = [leaf(.11, .036, c, (math.sin(a) * .03, .05, math.cos(a) * .03), (48, math.degrees(a), 0)) for a, c in zip(np.linspace(0, 5.4, 7), ['#7DB96A', '#93C97B', '#69A85E'] * 3)]
    o.append(model('bowl_turtle', ('gloss', bowl('#EAD9B0', '#B99A62', .13, .05)), ('soft', leaves + [org(U(.01, ell((.02, .085, .03), (.022, .02, .022))), '#E4574B', 160, 24), org(ell((-.04, .08, .02), (.018, .017, .018)), '#F39A34', 160, 24)])))
    o.append(model('bowl_snake', ('vinyl', [org(cut(.02, U(.04, ell((0, .03, 0), (.16, .05, .13)), ell((.1, .03, .05), (.07, .05, .06))), ell((0, .08, 0), (.12, .045, .095)), half((0, -1, 0), 0) if 0 else sph((0, -9, 0), .1)), '#B3AEBE', 1100, 56)]), ('water', [lathe([(0, .052), (.1, .052)], 24, '#A6DBF0', sc=(1.05, 1, .85))])))
    slice_ = lambda at, r: [x.xf(at, r) for x in (extr([(-.075, .0), *[(-.075 * math.cos(t), -.075 * math.sin(t)) for t in np.linspace(0, math.pi, 14)][1:-1], (.075, 0)], .034, .004, '#F0635E'), extr([(-.086, .0), *[(-.086 * math.cos(t), -.086 * math.sin(t)) for t in np.linspace(0, math.pi, 14)][1:-1], (.086, 0)], .028, .003, '#F4F0D2'), extr([(-.094, .0), *[(-.094 * math.cos(t), -.094 * math.sin(t)) for t in np.linspace(0, math.pi, 14)][1:-1], (.094, 0)], .022, .003, '#5FA45B'), *[ball((.004, .006, .019), '#3c2a2a', (x, y, 0), None, 6, 4) for x, y in ((-.035, -.02), (0, -.03), (.035, -.02), (-.017, -.05), (.018, -.05))])]
    o.append(model('bowl_capybara', ('gloss', bowl('#F7E2B8', '#E0954A', .135, .06)), ('vinyl', slice_((0, .135, -.02), (-18, 10, 6)) + slice_((.03, .13, .045), (-28, -25, -10)))))
    return o
def toys():
    P = lambda a: (lambda p: np.abs(np.arctan2(p[:, 1] - .085, p[:, 0])) * 0 + np.abs(p[:, 2] * .35 + p[:, 1] - .085) - .018)
    o = [model('toy_dog', ('@tint', 'vinyl', [org(sph((0, .085, 0), .085), paint('#ffffff', (P(0), '#fffef6', .003, .0)), 1500, 50)]), ('@band', 'vinyl', [org(thin(I(.003, sph((0, .085, 0), .087), P(0), lambda p: .07 - np.linalg.norm(p - V(0, .085, 0), axis=1))), '#FFF6E8', 1500, 70), org(ell((0, .0, 0), (.0, .0, .0)), '#fff', 10, 8) if 0 else ball((.022, .022, .006), '#FFF6E8', (0, .095, .083), (-8, 0, 0), 14, 6)]))]
    mouse = U(.02, ell((0, .055, 0), (.06, .055, .085)), ell((0, .05, .07), (.035, .034, .04)))
    o.append(model('toy_cat', ('@tint', 'soft', [org(mouse, '#ffffff', 1000, 50), *[org(ell((s * .038, .10, .035), (.026, .026, .009)), '#ffffff', 180, 26) for s in (-1, 1)]]), ('@band', 'vinyl', [*[org(ell((s * .038, .10, .042), (.016, .016, .006)), '#F7B9B4', 100, 20) for s in (-1, 1)], ball(.009, '#e07c82', (0, .055, .112), None, 8, 6), *[ball(.0075, '#2b2733', (s * .02, .072, .095), None, 8, 6) for s in (-1, 1)], tube([(0, .05, -.08), (.03, .03, -.14), (-.02, .03, -.19), (.02, .05, -.24)], .006, 6, '#C97B6B', 7), tube([(0, .105, -.02), (0, .16, -.03)], .003, 5, '#8a6a4b', 3), ball((.016, .03, .012), '#F6C445', (0, .185, -.032), (0, 0, 20), 8, 6)])))
    def lett(l, w, at, rot):  # chunky wavy lettuce leaf lying on the floor
        f = lambda p: ell((0, l / 2, 0), (w, l / 2, .017))(np.stack([p[:, 0], p[:, 1], p[:, 2] + .9 * p[:, 0] ** 2 / w - .012 * np.sin(p[:, 1] * 60) * np.abs(p[:, 0]) / w], 1))
        return org(f, paint('#ffffff', (lambda p: np.abs(p[:, 0]) - .007 * (1.3 - p[:, 1] / l), '#FFFBE8', .003), (lambda p: np.abs(np.abs(p[:, 0]) - .55 * np.abs(((p[:, 1] * 16) % 1.0) / 16 + .0)) - .002, '#EEF7E4', .003)), 900, 60, ((-w * 1.3, -.02, -.12), (w * 1.3, l * 1.1, .06))).xf(at, rot)
    lf = [lett(.27, .085, (0, .035, -.13), (80, 0, 0)), lett(.17, .055, (.06, .03, -.10), (78, 38, 0))]
    o.append(model('toy_turtle', ('@tint', 'soft', lf), ('@band', 'soft', [tube([(0, .02, -.09), (0, .035, -.14)], [.008, .005], 6, '#8A6A4B', 3), *[ball((.013, .010, .013), '#E4574B', (x, .013, z), None, 10, 7) for x, z in ((.125, .06), (.15, .03))]])))
    coil = [(math.sin(a) * .07, .03 + a * .021, math.cos(a) * .07) for a in np.linspace(0, 13.5, 60)]
    o.append(model('toy_snake', ('@tint', 'vinyl', [tube(coil, .016, 9, '#ffffff', raw=True)]), ('@band', 'wood', [rcyl(.105, .025, .008, 28, W1), rcyl(.012, .33, .004, 12, W2), ball(.026, '#F6C445', (0, .345, 0), None, 14, 9)])))
    o.append(model('toy_capybara', ('@tint', 'vinyl', [org(lambda p: ell((0, .075, 0), (.08, .075, .08))(p) + .008 * np.exp(-((p[:, 0] ** 2 + p[:, 2] ** 2) / .0005)), lambda P, N: np.tile(hx('#ffffff'), (len(P), 1)) * (1 + .05 * np.sin(P[:, 0] * 340) * np.sin(P[:, 1] * 340) * np.sin(P[:, 2] * 340))[:, None], 1700, 56)]), ('@band', 'soft', [rcyl(.006, .018, .002, 7, '#6B8B4E', (0, .142, 0)), leaf(.075, .02, '#7FB06A', (0, .152, 0), (0, 40, -70), .4)])))
    return o
def carrier():
    C, D = '#A08FD0', '#7C6AB5'; w, h, d = .46, .36, .36
    shell = cut(.02, box((0, h / 2 + .01, 0), (w / 2, h / 2, d / 2), .07), box((0, h / 2, .1), (w / 2 - .075, h / 2 - .085, .2), .04), box((0, h / 2 + .01, 0), (w / 2 - .03, h / 2 - .03, d / 2 - .03), .05))
    bars = [rcyl(.0075, h - .15, .003, 8, '#F3EEFB', (x, .075, d / 2 - .012)) for x in np.linspace(-.13, .13, 6)] + [rbox((w - .17, .014, .012), .004, 1, '#F3EEFB', (0, y, d / 2 - .012)) for y in (.10, .20, .28)]
    return model('carrier', ('vinyl', [org(shell, paint(C, (lambda p: p[:, 1] - .15, D, .003)), 4200, 90), *[rbox((.075, .02, .016), .006, 2, '#F6C445', (sx * (w / 2 - .038), .155, d / 2)) for sx in (-1, 1)], *[rbox((.014, .02, d - .06), .006, 2, '#F6C445', (sx * w / 2, .155, 0)) for sx in (-1, 1)], tube([(-.10, h, 0), (-.08, h + .07, 0), (.08, h + .07, 0), (.10, h, 0)], .017, 9, D, 7), paw(.08, '#F3EEFB', (w / 2 + .002, .25, 0), (0, 90, 0))]), ('metal', bars), ('soft', [org(ell((0, .055, 0), (.18, .03, .13)), '#FFF1DE', 300, 36)]))
def supplies():
    sack = org(U(.03, box((0, .16, 0), (.12, .15, .075), .05), box((0, .335, 0), (.10, .025, .03), .015)), paint('#EFD9AC', (lambda p: np.abs(p[:, 1] - .16) - .075, '#72C69B', .003), (lambda p: np.abs(np.abs(p[:, 1] - .16) - .082) - .003, '#3F8F66', .002), bottom=.08, y0=0, y1=.2), 2600, 70)
    bottle = [lathe([(0, 0), (.05, 0), (.055, .01), (.055, .13), (.04, .16), (.022, .175, 'c'), (.022, .185)], 24, '#8FC7E8', (.2, 0, .03)), lathe([(0, 0), (.026, 0), (.026, .03), (.012, .04), (.01, .07), (0, .072)], 18, '#6C4CF5', (.2, .185, .03)), rcyl(.0565, .06, .001, 24, '#FFF6E6', (.2, .045, .03))]
    brush = [org(box((-.19, .02, .06), (.03, .015, .07), .014), W1, 300, 34), *[tube([(-.19 + x, .03, .06 + z), (-.19 + x, .065, .06 + z)], .004, 5, '#5C4A6B', 2) for x in (-.015, 0, .015) for z in (-.04, -.015, .01, .035)]]
    return model('supplies', ('soft', [sack, extr([(-.09, .355), (.09, .355), (.09, .345), (-.09, .345)], .012, .003, '#3F8F66', (0, 0, .0))]), ('vinyl', [paw(.10, '#FFF6E6', (0, .165, .076)), *bottle, *brush]))

# ---------------------------------------------------------------- scooter
def scooter():
    V1, V2, INK_ = '#7B5CFF', '#5B3BE0', '#2E2B38'; M = Model('scooter'); CR = '#FFF3DF'
    M.node('front', 'root', (0, .34, .30))
    def wheel(nm, par, z):
        M.node(nm, par, (0, .135, z)); M.add(nm, 'matte', org(tor((0, .135, z), .098, .038, (0, 0, 90)), paint(INK_, (lambda p: np.abs(np.sin(np.arctan2(p[:, 1] - .135, p[:, 2] - z) * 14)) * .03 - .006 + np.maximum(0, .118 - np.hypot(p[:, 1] - .135, p[:, 2] - z)), '#46415a', .002)), 1500, 60))
        M.add(nm, 'vinyl', rcyl(.066, .040, .008, 24, CR, (0, .135, z), (0, 0, 90), base=False), rcyl(.026, .058, .008, 16, V1, (0, .135, z), (0, 0, 90), base=False), *[rbox((.046, .012, .046), .004, 1, '#D8CDB8', V(0, .135, z) + V(0, math.cos(a) * .042, math.sin(a) * .042), (math.degrees(a), 0, 0)) for a in np.linspace(0, 2 * math.pi, 6)[:-1]])
    wheel('wheelF', 'front', .40); wheel('wheelB', 'root', -.34)
    cowl = U(.05, ell((0, .30, -.27), (.105, .115, .215)), ell((0, .345, -.18), (.085, .07, .14)), box((0, .2, -.10), (.075, .06, .10), .03)); cowl = cut(.02, cowl, cyl((0, .135, -.34), .150, .2, .0, (0, 0, 90)))
    M.add('root', 'gloss', org(cowl, paint(V1, (mir(lambda p: np.maximum(np.abs(p[:, 1] - .30 - .04 * np.cos(p[:, 2] * 9)) - .010, np.abs(p[:, 2] + .28) - .15)), CR, .003), bottom=.12, y0=.2, y1=.4), 3600, 90))
    M.add('root', 'gloss', org(U(.03, box((0, .155, .06), (.105, .022, .17), .02), box((0, .19, .215), (.095, .05, .02), .018, (-24, 0, 0))), V2, 1100, 60), *[rbox((.15, .007, .014), .003, 1, '#3A2A50', (0, .179, z)) for z in (-.02, .02, .06, .10, .14)])
    M.add('root', 'soft', org(U(.03, box((0, .418, -.205), (.082, .032, .155), .03), ell((0, .437, -.31), (.075, .036, .05))), paint('#4A3563', (lambda p: np.abs(p[:, 1] - .412) - .003, CR, .002)), 1100, 56))
    M.add('root', 'glow', org(ell((0, .345, -.488), (.032, .022, .012)), '#FF6157', 160, 26)); M.add('root', 'metal', lathe([(0, 0), (.022, 0), (.024, .01), (.024, .13), (.018, .15), (0, .15)], 16, '#CFCAD8', (.095, .13, -.30), (-100, 0, 0)))
    sh = lambda p: box((0, .37, .27), (.135, .185, .012), .012, (-15, 0, 0))(p - np.stack([0 * p[:, 0], 0 * p[:, 0], -1.9 * p[:, 0] ** 2], 1) * V(1, 1, 1)); 
    M.add('front', 'gloss', org(I(.02, sh, ell((0, .39, .27), (.145, .215, .2))), paint(V1, (lambda p: np.maximum(np.abs(p[:, 0]) - .012, -p[:, 2] + .24), CR, .003), top=.08, y0=.2, y1=.55), 3000, 90))
    fend = I(.012, lambda p: np.abs(cyl((0, .135, .40), .165, .058, .03, (0, 0, 90))(p)) - .008, half((0, -1, 0), -.17)); M.add('front', 'gloss', org(thin(fend), V2, 1900, 80))
    M.add('front', 'metal', tube([(0, .17, .39), (0, .36, .315), (0, .62, .235)], .017, 9, '#CFCAD8', 5), tube([(-.19, .635, .19), (-.12, .655, .225), (0, .645, .24), (.12, .655, .225), (.19, .635, .19)], .012, 9, '#CFCAD8', 6))
    for s in (-1, 1): M.add('front', 'matte', tube([(s * .15, .647, .21), (s * .225, .628, .165)], .019, 10, '#3A2A50', 3)); M.add('front', 'metal', tube([(s * .11, .655, .225), (s * .15, .75, .23)], .005, 6, '#CFCAD8', 3), org(ell((s * .16, .775, .23), (.038, .030, .010)), '#4A4458', 240, 30)); M.add('front', 'gloss', org(ell((s * .16, .775, .223), (.031, .024, .007)), '#CFE8F2', 160, 26))
    M.add('front', 'gloss', org(U(.02, ell((0, .60, .265), (.07, .065, .06))), V1, 500, 40)); M.add('front', 'metal', ring(.044, .008, 1, '#E8E4EE', (0, .60, .318), (90, 0, 0), 24, 8)); M.add('front', 'glow', org(ell((0, .60, .318), (.041, .041, .016)), '#FFF0B8', 260, 30))
    # basket on the back
    M.node('basket', 'root', (0, .40, -.53)); M.add('root', 'metal', *[tube([(s * .06, .36, -.42), (s * .07, .385, -.52), (s * .07, .385, -.62)], .009, 6, '#CFCAD8', 4) for s in (-1, 1)])
    M.add('basket', 'wood', *weave_wall(.155, .14, .40, n=22, rows=5, r=.007, rx=1.08, rz=.9), rcyl(.15, .012, .004, 28, W3, (0, .395, 0), sc=(1.08, 1, .9)), tube([(math.sin(a) * .168, .545, math.cos(a) * .142) for a in np.linspace(0, 2 * math.pi, 41)[:-1]], .015, 8, W2, raw=True, closed=True))
    b = M.nodes[M.ix['basket']]['parts']['wood']; M.nodes[M.ix['basket']]['parts']['wood'] = [m.xf((0, 0, -.53)) for m in b]
    M.node('stand', 'root', (0, .15, -.1)); M.add('stand', 'metal', tube([(.05, .15, -.1), (.12, .01, -.14)], .009, 6, '#8b84a2', 3)); M._bake = (0, .3); return M

# ---------------------------------------------------------------- pickups and street things
def pickups():
    G1, G2 = '#FFCF4A', '#D99A22'; o = []
    coin = [rcyl(.13, .034, .010, 40, G1, (0, 0, 0), (90, 0, 0), base=False), ring(.108, .009, .8, G2, (0, 0, .017), (90, 0, 0), 40, 8), ring(.108, .009, .8, G2, (0, 0, -.017), (90, 0, 0), 40, 8)] + [text('$', .19, .014, .003, '#B87A12', (0, .0, z), (0, r, 0)) for z, r in ((.018, 0), (-.018, 180))]
    o.append(model('coin', ('metal', coin), floor=None))
    st = [(math.cos(a) * r, math.sin(a) * r) for a, r in [(math.radians(90 + i * 36), .15 if i % 2 == 0 else .082) for i in range(10)]]
    o.append(model('golden', ('metal', [extr(st, .07, .024, '#FFC63A', smooth_n=0, bres=3)]), ('gloss', [ball(.012, '#6b4310', (s * .032, .012, .036), None, 9, 7) for s in (-1, 1)] + [tube([(-.018, -.022, .037), (0, -.032, .038), (.018, -.022, .037)], .004, 5, '#6b4310', 4)]), floor=None))
    bone = U(.02, cap((-.075, 0, 0), (.075, 0, 0), .026), *[sph((s * .09, t * .03, 0), .036) for s in (-1, 1) for t in (-1, 1)]); o.append(model('treat', ('soft', [org(bone, paint('#F2D3A0', *[(sph((x, y, .03), .008), '#D3A566', .003) for x, y in ((-.05, .006), (-.01, -.008), (.035, .008))], bottom=.08, y0=-.05, y1=.05), 1300, 60)]), floor=None))
    ballm = sph((0, 0, 0), .125); o.append(model('ball', ('@tint', 'vinyl', [org(ballm, '#F0716A', 1500, 46)]), ('vinyl', [ring(.1235, .010, 1.0, '#FFF6E8', (0, 0, 0), (0, 0, 24), 44, 8), ring(.1235, .010, 1.0, '#FFF6E8', (0, 0, 0), (90, 30, 0), 44, 8)]), floor=None))
    mud = lambda p: U(.05, ell((0, 0, 0), (.20, .042, .15)), ell((.14, 0, .06), (.10, .03, .08)), ell((-.15, 0, -.03), (.09, .03, .08)), ell((-.05, .01, .10), (.10, .032, .07)))(p)
    o.append(model('mud', ('gloss', [org(I(.004, mud, half((0, -1, 0), .012)), paint('#6B4A30', (sph((-.05, .05, .02), .05), '#8A6544', .03, .8)), 1100, 60), *[ball((r, r * .5, r), '#5b3d26', (x, .002, z), None, 10, 5) for x, z, r in ((.27, .0, .022), (-.26, .07, .018), (.05, -.17, .02), (.2, .15, .015))]])))
    cone = [rbox((.30, .03, .30), .012, 2, '#D9602C', base=True), lathe([(.115, .03), (.108, .045), (.034, .36), (.026, .372), (0, .374)], 28, paint('#F47B3C', (lambda p: np.abs(p[:, 1] - .15) - .03, '#FFF6EA', .002), (lambda p: np.abs(p[:, 1] - .26) - .02, '#FFF6EA', .002)))]
    cone[1] = lathe([(.115, .03), (.108, .045), *[(.108 - (.074) * t, .045 + .315 * t) for t in np.linspace(.03, .97, 26)], (.034, .36), (.026, .372), (0, .374)], 28, paint('#F47B3C', (lambda p: np.abs(p[:, 1] - .15) - .032, '#FFF6EA', .003), (lambda p: np.abs(p[:, 1] - .26) - .022, '#FFF6EA', .003)))
    o.append(model('cone', ('vinyl', cone)))
    pud = U(.08, ell((0, 0, 0), (.27, .03, .20)), ell((.18, 0, .08), (.13, .025, .10)), ell((-.18, 0, -.05), (.13, .025, .10)))
    o.append(model('puddle', ('gloss', [org(I(.003, pud, half((0, -1, 0), .006), half((0, 1, 0), .014)), '#5E7FA0', 900, 60)]), ('water', [org(I(.003, off(pud, -.012), half((0, -1, 0), .006), half((0, 1, 0), .018)), '#A9D8F2', 700, 60)])))
    par = [rbox((.30, .24, .26), .014, 2, wood('#D6A364', .04, 0, 20), base=True), rbox((.304, .244, .045), .006, 1, '#F4E2BC', (0, -.002, 0), base=True), rbox((.09, .06, .004), .002, 1, '#FFFFFF', (.07, .13, .131)), rbox((.06, .006, .003), .001, 1, '#9a8fb8', (.07, .14, .134)), rbox((.045, .006, .003), .001, 1, '#9a8fb8', (.065, .122, .134)), extr([(x * .026, y * .026) for x, y in heart()], .006, .002, '#E8606A', (-.08, .12, .131))]
    o.append(model('parcel', ('soft', par)))
    # finish-style delivery gate, spans one lane
    GV = '#7B5CFF'; g = [rcyl(.045, 1.25, .012, 16, paint(GV, *[(lambda p, y=y: np.abs(p[:, 1] - y + p[:, 0] * .6) - .04, '#FFF6EA', .004) for y in (.25, .55, .85, 1.1)]), (s * .52, 0, 0), None) for s in (-1, 1)]
    g = [lathe([(.045, y) for y in np.linspace(0, 1.25, 40)], 16, paint(GV, *[(lambda p, y=y: np.abs(p[:, 1] - y + p[:, 0] * .0) - .05, '#FFF6EA', .006) for y in (.25, .55, .85, 1.12)]), (s * .52, 0, 0)) for s in (-1, 1)] + [ball(.07, '#F6C445', (s * .52, 1.28, 0), None, 14, 10) for s in (-1, 1)] + [rcyl(.10, .05, .02, 20, '#5B3BE0', (s * .52, 0, 0)) for s in (-1, 1)]
    ban = [rbox((1.10, .27, .05), .024, 3, GV, (0, 1.10, 0)), rbox((1.02, .20, .056), .016, 2, '#FFF6EA', (0, 1.10, 0)), text('DELIVERY', .155, .012, .002, '#5B3BE0', (0, 1.10, .034))]
    o.append(model('gate', ('vinyl', g + ban), floor=0))
    return o
def cars():
    out = []
    for name, c, c2, kind in (('car_red', '#EC6A5E', '#C94C44', 0), ('car_teal', '#55B3AE', '#36898A', 1), ('car_cream', '#F2D27A', '#D3A73F', 2)):
        M = Model(name); body = U(.06, box((0, .24, 0), (.27, .12, .50), .10), box((0, .40, -.04 if kind != 1 else -.12), (.225, .13, .26 if kind != 1 else .34), .10))
        for z in (.30, -.30):
            for s in (-1, 1): body = cut(.015, body, cyl((s * .28, .12, z), .125, .10, .0, (0, 0, 90)))
        win = I(.01, off(body, .004), lambda p: np.abs(p[:, 1] - .425) - .062, lambda p: -body(p) - .02, lambda p: np.minimum(np.minimum(np.abs(np.abs(p[:, 0]) - .3) - .2, 9), 9) * 0 - .01)
        def pil(p): z0 = -.04 if kind != 1 else -.12; L = .26 if kind != 1 else .34; return -np.maximum(np.abs(np.abs(p[:, 0]) - .20) - .035 + 0, np.abs(np.abs(p[:, 2] - z0) - L + .03) - .035)
        M.add('root', 'gloss', org(body, paint(c, (lambda p: p[:, 1] - .155, c2, .004), (lambda p: np.abs(p[:, 1] - .30) - .006 + np.maximum(0, np.abs(p[:, 2]) - .45), '#FFF6EA', .003), top=.06, y0=.3, y1=.52), 4800, 96), org(thin(I(.012, win, pil)), '#3d4a6b', 2600, 90))
        for z in (.30, -.30):
            for s in (-1, 1): M.add('root', 'matte', rcyl(.105, .085, .025, 22, '#2E2B38', (s * .235, .105, z), (0, 0, 90), base=False)); M.add('root', 'vinyl', rcyl(.058, .09, .010, 18, '#F3EDE0', (s * .237, .105, z), (0, 0, 90), base=False), ball((.012, .022, .022), c, (s * .283, .105, z), None, 10, 6))
        for s in (-1, 1): M.add('root', 'glow', org(ell((s * .17, .275, .488), (.045, .04, .018)), '#FFF3C4', 200, 28), org(ell((s * .19, .275, -.49), (.035, .028, .014)), '#FF6157', 160, 24))
        M.add('root', 'vinyl', rbox((.46, .05, .05), .02, 2, '#F3EDE0', (0, .16, .49)), rbox((.46, .05, .05), .02, 2, '#F3EDE0', (0, .16, -.49)), tube([(-.05, .235, .498), (0, .222, .502), (.05, .235, .498)], .006, 6, '#5a2733', 4), *[ball((.03, .022, .02), c, (s * .275, .36, .16), None, 10, 7) for s in (-1, 1)])
        if kind == 0: M.add('root', 'soft', rbox((.30, .10, .24), .03, 2, '#E3B56C', (0, .53, -.04), base=True), rbox((.31, .02, .03), .008, 1, '#8a4f24', (0, .58, .02), base=True), rbox((.31, .02, .03), .008, 1, '#8a4f24', (0, .58, -.10), base=True))
        M._bake = (0, .35); out.append(M)
    return out
def cafe_items():
    o = []; mug = [lathe([(0, 0), (.055, 0), (.066, .01), (.07, .10), (.068, .108), (.060, .106), (.056, .05), (0, .045)], 28, '#A5764C'), tube([(.064, .085, 0), (.108, .08, 0), (.108, .035, 0), (.064, .028, 0)], .011, 8, '#A5764C', 7), lathe([(0, .092), (.0605, .092)], 24, lambda P, N: hx('#6B4226') * (1 - np.clip(1.6 - np.hypot(P[:, 0], P[:, 2]) * 40, 0, 1)[:, None]) + hx('#F4DFC0') * np.clip(1.6 - np.hypot(P[:, 0], P[:, 2]) * 40, 0, 1)[:, None]), extr([(x * .018, y * .018) for x, y in heart()], .004, .001, '#FFF3E0', (0, .094, 0), (-90, 0, 0)), rcyl(.10, .012, .005, 30, '#F6E8D0', (0, -.012, 0))]
    o.append(model('it_coffee', ('gloss', mug), floor=None))
    w = [(0, -.10), (.075, .085), (.05, .098), (0, .104), (-.05, .098), (-.075, .085)]; cake = []
    for y, h, c in ((0, .035, '#F3D9A6'), (.035, .014, '#F48FA0'), (.049, .035, '#F3D9A6'), (.084, .022, '#FBD3D6')): cake.append(extr(w, h, .003, c, (0, y + h / 2, 0), (90, 0, 0)))
    o.append(model('it_cake', ('soft', cake + [ball((.024, .018, .024), '#FFF9F0', (0, .112, .045), None, 12, 8), *[ball((.013, .013, .013), '#FFF9F0', (x, .108, z), None, 8, 6) for x, z in ((-.05, .078), (.05, .078), (0, -.02))]]), ('gloss', [org(ell((0, .138, .045), (.021, .024, .021)), '#E4435A', 260, 30), rcyl(.13, .012, .005, 32, '#FFFFFF', (0, -.012, 0)), tube([(0, .155, .045), (.012, .178, .04)], .002, 5, '#6B8B4E', 3)]), floor=None))
    tea = [lathe([(0, 0), (.035, 0), (.04, .008), (.062, .045), (.07, .085), (.066, .088), (.060, .075), (.045, .035), (0, .03)], 28, paint('#4FA5A2', (lambda p: np.abs(p[:, 1] - .068) - .004, '#E9F6F0', .002))), tube([(.066, .07, 0), (.102, .068, 0), (.098, .032, 0), (.055, .03, 0)], .009, 8, '#4FA5A2', 7), lathe([(0, .07), (.0605, .07)], 24, '#D7A74E'), lathe([(0, -.012), (.06, -.012), (.10, .0), (.104, .004), (.098, .006), (.05, -.002), (0, -.002)], 30, '#E9F6F0'), leaf(.045, .013, '#7FB06A', (0, .072, .0), (-70, 20, 0), .3), leaf(.04, .012, '#93C97B', (0, .072, 0), (-70, 130, 0), .3)]
    o.append(model('it_tea', ('gloss', tea), floor=None))
    bell = [rcyl(.13, .022, .008, 30, '#5C4A6B'), lathe([(.112, .022), (.115, .03), (.108, .07), (.075, .115), (.02, .13), (0, .13)], 32, '#FFC63A'), ball(.018, '#FFC63A', (0, .142, 0), None, 12, 8)]
    o.append(model('bell', ('metal', bell))); return o
def specials(): # things that only turn up during a shift's special moment
    bone = org(U(.014, cap((-.085, 0, 0), (.085, 0, 0), .026), *[sph((sx * .098, sy * .030, 0), .036) for sx in (-1, 1) for sy in (-1, 1)]), paint('#FFF0CC', (sph((.02, .03, .03), .02), '#F3D79B', .02, .6)), 1500, 60)
    a, b = royal_mesh(1.0)
    return [model('bone', ('vinyl', bone), floor=None), model('vip_crown', ('metal', a), ('gloss', b), floor=None), model('vip_tie', ('soft', bow_mesh(1.0, '#F6C445', '#D99A26')), floor=None)]
def papers():
    fl = [rbox((.30, .40, .008), .006, 1, '#FFFDF6'), rbox((.24, .20, .004), .012, 2, '#DDF0E8', (0, .06, .005)), extr([(x * .062, y * .062) for x, y in heart()], .008, .003, '#F28B82', (0, .065, .008)), rbox((.30, .06, .006), .004, 1, '#6C4CF5', (0, .165, .003)), rbox((.18, .010, .003), .001, 1, '#F2A79E', (0, -.085, .005)), rbox((.14, .010, .003), .001, 1, '#d9cfbb', (0, -.115, .005)), rbox((.16, .010, .003), .001, 1, '#d9cfbb', (0, -.142, .005)), paw(.05, '#FFFFFF', (0, .06, .015))]
    tf = [rbox((.30, .40, .008), .006, 1, '#FFFDF6'), rbox((.26, .22, .004), .008, 2, '#BFE1F0', (0, .02, .005)), rbox((.26, .07, .004), .006, 1, '#5FB0BE', (0, -.055, .007)), extr([(-.12, -.03), (-.05, .075), (.0, .0), (.045, .055), (.12, -.03)], .006, .002, '#7C7098', (0, .0, .009)), ball((.024, .024, .004), '#EFC963', (.08, .09, .009), None, 14, 5), rbox((.2, .016, .003), .001, 1, '#6C4CF5', (0, .16, .005)), rbox((.15, .012, .003), .001, 1, '#F28B82', (0, -.13, .005))]
    phone = [rbox((.17, .34, .022), .02, 3, '#2E2842'), rbox((.15, .30, .004), .012, 2, '#F6F0FF', (0, .0, .012)), rbox((.12, .05, .003), .012, 2, '#6C4CF5', (0, .095, .014)), rbox((.12, .10, .003), .010, 2, '#E3DAF9', (0, .005, .014)), rbox((.10, .035, .003), .012, 2, '#6C4CF5', (0, -.095, .014))]
    return [model('flyer', ('vinyl', fl), floor=None), model('tripflyer', ('vinyl', tf), floor=None), model('phone', ('gloss', phone), floor=None), model('duck', ('vinyl', duck(1.6)))]
def finish(out):
    import os
    from concurrent.futures import ThreadPoolExecutor
    for m in out:
        if m.nodes[0]['parts'] or len(m.nodes) > 1: bake_ao(m, 40, m._bake[1], floor=m._bake[0], strength=.3 if m.name in ('coin', 'golden', 'gate', 'flyer', 'tripflyer', 'phone', 'wallprint', 'frame', 'calendar') else .55 if m.name in ('room', 'shelter', 'cafe') else .85)
    return out
def build(): return finish([*beds(), *bowls(), *toys(), carrier(), supplies(), scooter(), *pickups(), *cars(), *cafe_items(), *specials(), *papers()])
if __name__ == '__main__': pack(build(), sys.argv[1])
