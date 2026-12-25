"""Maple Row: every place you can visit, plus filler houses and street furniture."""
from tk import *
from props import wood, leaf, model, W1, W2, W3, paw, scooter, finish as _f
from outdoor import trunk, puff, flower_patch
CR = '#FFF6E6'
def box_(w, h, d, x, y, z, c, r=.03, s=2, div=None): return rbox((w, h, d), r, s, c, (x, y, z), base=True, div=div or (max(1, int(w / .3)), max(1, int(h / .3)), 1))
def window(x, y, z, w=.52, h=.66, fr=CR, gl='#8FC4DC', box=None, lit=False):
    o = [('vinyl', q) for q in [box_(w + .12, .06, .10, x, y - .06, z, fr, .015), box_(w + .10, .06, .08, x, y + h, z, fr, .015), *[box_(.06, h, .07, x + s * (w / 2 + .02), y, z, fr, .012) for s in (-1, 1)], box_(.035, h, .05, x, y, z, fr, .01), box_(w, .035, .05, x, y + h * .52, z, fr, .01)]] + [('gloss', box_(w, h, .03, x, y, z - .005, paint(gl, (lambda p: np.abs((p[:, 0] - x) * 1.1 + (p[:, 1] - y - h / 2)) - .055, lite(gl, .5), .01), top=.25, y0=y, y1=y + h), .004, 1, (8, 10, 1)))]
    if box: o += [('wood', box_(w + .06, .13, .15, x, y - .18, z + .07, box, .02))] + [('soft', ball((.055, .05, .05), c, (x + dx, y - .035, z + .09), None, 8, 6)) for dx, c in zip(np.linspace(-w / 2 + .05, w / 2 - .05, 6), ['#F28B82', '#7DB277', '#F6C445', '#7DB277', '#F2A6B8', '#7DB277'])]
    return o
def awning(x, y, z, w, c, n=None, d=.52):
    n = n or max(5, int(round(w / .26))) | 1; s = w / n; o = []
    for i in range(n):
        col = c if i % 2 == 0 else CR; cx = x - w / 2 + s * (i + .5)
        pts = [(0, 0), (d * .55, -.10), (d, -.26)]
        o.append(rbox((s - .002, .03, math.hypot(d, .26)), .008, 1, col, (cx, y - .13, z + d / 2), (26.5, 0, 0)))
        o.append(extr([(-s / 2 + .001, 0), (s / 2 - .001, 0), (s / 2 - .001, -.10), *[((s / 2 - .001) * math.cos(t), -.10 - .07 * math.sin(t)) for t in np.linspace(0, math.pi, 8)][1:-1], (-s / 2 + .001, -.10)], .022, .005, col, (cx, y - .255, z + d + .005)))
    return [('vinyl', m) for m in o]
def door(x, z, c, w=.62, h=1.28, glass=True, y=.08):
    o = [('vinyl', box_(w, h, .06, x, y, z, c, .015)), *[('vinyl', box_(.07, h + .06, .10, x + s * (w / 2 + .035), y, z, CR, .015)) for s in (-1, 1)], ('vinyl', box_(w + .14, .08, .10, x, y + h, z, CR, .015)), ('metal', ball(.030, '#F1C15A', (x + w * .34, y + h * .46, z + .06), None, 12, 8)), ('vinyl', box_(w + .3, min(y, .14), .34, x, max(0, y - .14), z + .10, '#D9CDBB', .015))]
    if glass: o += [('gloss', box_(w * .62, h * .40, .02, x, y + h * .50, z + .03, paint('#9CCDE2', top=.3, y0=y + h * .5, y1=y + h * .9), .01, 1, (4, 6, 1))), ('vinyl', box_(w * .62, h * .26, .02, x, y + h * .14, z + .03, lite(c, .14), .01))]
    return o
def sign(s, x, y, z, w, size, c, tc=CR, h=.36, c2=None): return [('vinyl', rbox((w, h, .07), .05, 3, c, (x, y, z))), ('vinyl', rbox((w - .08, h - .08, .075), .04, 3, c2 or lite(c, .08), (x, y, z))), ('vinyl', text(s, size, .012, .003, tc, (x, y - size * .02, z + .042)))]
def gable(w, h, d, y, z, c, over=.14, t=.07):
    a = math.atan2(h, w / 2); L = math.hypot(h, w / 2) + over; o = []
    rows = 7
    for s in (-1, 1):
        for i in range(rows):
            u = (i + .5) / rows * L; o.append(('vinyl', rbox((L / rows + .03, t, d + .2), .018, 1, mixc(c, lite(c, .14), (i % 2) * .8), (s * (math.cos(a) * u), y + h - math.sin(a) * u + t * .4 + .012 * (i % 2), z), (0, 0, -s * math.degrees(a)), div=(1, 1, 6))))
    o.append(('vinyl', tube([(0, y + h + t * .9, z - d / 2 - .1), (0, y + h + t * .9, z + d / 2 + .1)], .05, 8, lite(c, -.12), 1))); return o
def gtri(w, h, c, at, n=9):
    g = grid(w, h, 14, n, c, (0, 0, 0), (90, 0, 0)); v = g.v.copy(); t = v[:, 1] / h + .5; v[:, 0] *= 1 - t * .999; v[:, 1] += h / 2; return Mesh(v, g.n, g.f, g.c).xf(at)
def wallbox(w, h, d, c, base='#D9CDBB', z=0): return [('matte', box_(w, h, d, 0, 0, z, paint(c, bottom=.10, y0=0, y1=h * .5), .03, 2, (int(w / .2), int(h / .2), 3))), ('vinyl', box_(w + .06, .16, d + .06, 0, 0, z, base, .02))]
def cornice(w, y, d, c, z=0): return [('vinyl', box_(w + .16, .10, d + .16, 0, y, z, c, .025)), ('vinyl', box_(w + .06, .10, d + .06, 0, y - .09, z, lite(c, -.10), .02))]
def mk(name, parts, dist=.6): return model(name, *parts, dist=dist)
def build():
    o = []; D = 1.5; F = D / 2
    # --- cafe
    W = 3.0; p = wallbox(W, 2.95, D, '#F3D7AE') + cornice(W, 2.95, D, '#8A5A44')
    p += [('gloss', box_(1.62, .98, .03, -.48, .46, F - .0, paint('#8FC4DC', (lambda q: np.abs(q[:, 0] + .9 + (q[:, 1] - 1) * .7) - .09, '#CBE7F2', .01), top=.2, y0=.5, y1=1.4), .004, 1, (18, 10, 1)))] + [('vinyl', box_(1.76, .08, .12, -.48, y, F, '#8A5A44', .02)) for y in (.40, 1.42)] + [('vinyl', box_(.07, 1.02, .10, -.48 + s * .845, .44, F, '#8A5A44', .015)) for s in (-1, 0, 1)] + door(.98, F, '#8A5A44') + awning(-.05, 1.92, F, 2.86, '#E27C72') + window(-.82, 2.12, F, .50, .56, box='#8A5A44') + window(.82, 2.12, F, .50, .56, box='#8A5A44')
    p += sign('CAFE', 0, 3.28, F - .1, 1.15, .27, '#E27C72', h=.42) + [('gloss', m.xf((.0, 0, 0))) for m in [lathe([(0, 0), (.13, 0), (.17, .03), (.20, .26), (.185, .27), (.16, .05), (0, .04)], 28, CR, (-1.0, 3.10, F - .25)), tube([(-.81, 3.30, F - .25), (-.68, 3.29, F - .25), (-.69, 3.17, F - .25), (-.83, 3.15, F - .25)], .025, 8, CR, 6), lathe([(0, .22), (.185, .22)], 24, '#8A5A3A', (-1.0, 3.10, F - .25)), rcyl(.25, .03, .012, 28, '#E27C72', (-1.0, 3.07, F - .25))]]
    for x in (-1.05, .22): p += [('wood', lathe([(0, .46), (.20, .46), (.215, .475), (.20, .49), (0, .49)], 22, W1, (x, 0, F + .62))), ('vinyl', rcyl(.02, .46, .004, 8, '#4A3B5E', (x, 0, F + .62))), ('vinyl', rcyl(.11, .02, .008, 16, '#4A3B5E', (x, 0, F + .62))), *[('vinyl', rcyl(.10, .29, .012, 16, '#E27C72', (x + s * .33, 0, F + .62))) for s in (-1, 1)], ('gloss', lathe([(0, 0), (.028, 0), (.038, .05), (.033, .05), (0, .01)], 14, CR, (x + .06, .49, F + .64)))]
    o.append(mk('b_cafe', p))
    # --- scooter shop
    W = 3.1; p = wallbox(W, 2.7, D, '#EADDF6', '#B9A9D3') + cornice(W, 2.7, D, '#4E8F8F')
    p += [('gloss', box_(1.80, 1.12, .03, -.46, .32, F, paint('#A7D3E6', (lambda q: np.abs(q[:, 0] + .9 + (q[:, 1] - 1) * .7) - .09, '#D9F0F8', .01), top=.2, y0=.4, y1=1.4), .004, 1, (18, 12, 1)))] + [('vinyl', box_(1.94, .08, .12, -.46, y, F, '#4E8F8F', .02)) for y in (.26, 1.42)] + [('vinyl', box_(.07, 1.16, .10, -.46 + s * .935, .30, F, '#4E8F8F', .015)) for s in (-1, 1)] + door(1.06, F, '#4E8F8F') + awning(0, 1.92, F, 2.96, '#4E9A9A') + sign('SCOOTERS', 0, 2.33, F + .05, 2.2, .27, '#6C4CF5', h=.42)
    sc = scooter()
    for n in sc.nodes:
        for m_, L in n['parts'].items(): p += [(m_, q.xf((-.46, .36, F + .04), (0, 62, 0), .98)) for q in L]
    p += [('vinyl', rcyl(.62, .10, .03, 34, CR, (-.46, .26, F - .02), sc=(1, 1, .52)))] + [('metal', ring(.28, .035, 1, '#CFCAD8', (0, 3.15, 0), (90, 0, 0), 32, 8)), ('vinyl', ring(.33, .05, 1, '#2E2B38', (0, 3.15, 0), (90, 0, 0), 36, 10)), *[('metal', tube([(0, 3.15, 0), (math.cos(a) * .27, 3.15 + math.sin(a) * .27, 0)], .012, 6, '#CFCAD8', 1)) for a in np.linspace(0, 6.28, 9)[:-1]], ('vinyl', ball(.06, '#6C4CF5', (0, 3.15, 0), None, 14, 10))]
    o.append(mk('b_scoot', p))
    # --- pet shop
    W = 2.9; p = wallbox(W, 2.2, D, '#CFE7D8', '#A8CDB8') + gable(W, 1.0, D, 2.2, 0, '#E27C72') + [('matte', gtri(W, 1.0, '#CFE7D8', (0, 2.2, F - .002))), ('matte', extr([(-W / 2, 0), (0, 1.0), (W / 2, 0)], .06, .004, '#CFE7D8', (0, 2.2, -F + .05)))]
    p += [('gloss', box_(1.5, .95, .03, -.48, .46, F, paint('#A7D3E6', (lambda q: np.abs(q[:, 0] + .9 + (q[:, 1] - 1) * .7) - .09, '#D9F0F8', .01), top=.2, y0=.5, y1=1.4), .004, 1, (16, 10, 1)))] + [('vinyl', box_(1.64, .08, .12, -.48, y, F, CR, .02)) for y in (.40, 1.40)] + [('vinyl', box_(.07, 1.0, .10, -.48 + s * .785, .44, F, CR, .015)) for s in (-1, 1)] + door(.92, F, '#E27C72') + awning(-.02, 1.88, F, 2.76, '#72B99A') + [('vinyl', rcyl(.38, .07, .02, 40, '#6C4CF5', (0, 2.66, F + .0), (90, 0, 0))), ('vinyl', rcyl(.32, .08, .02, 40, CR, (0, 2.66, F + .0), (90, 0, 0))), ('vinyl', paw(.40, '#6C4CF5', (0, 2.68, F + .085), None, .02))]
    p += [('vinyl', q) for q in (rcyl(.13, .16, .02, 20, '#F28B82', (-.95, .46, F + .05)), ball(.10, '#F6C445', (-.55, .56, F + .06), None, 16, 10), rbox((.24, .32, .14), .03, 2, '#8C78E8', (-.18, .46, F + .05), base=True), paw(.12, CR, (-.18, .62, F + .125)))]
    p += [('vinyl', m) for m in [box_(.66, .40, .46, .30 + 1.35, 0, F + .30, '#E9A28C', .03), rbox((.44, .06, .56), .02, 1, '#6C4CF5', (1.65 - .18, .48, F + .30), (0, 0, 32)), rbox((.44, .06, .56), .02, 1, '#6C4CF5', (1.65 + .18, .48, F + .30), (0, 0, -32)), extr([(-.33, 0), (0, .21), (.33, 0)], .42, .01, '#E9A28C', (1.65, .39, F + .30)), rcyl(.12, .02, .004, 20, '#5a3a4a', (1.65, .19, F + .525), (90, 0, 0))]]
    o.append(mk('b_shop', p))
    # --- park gate
    p = [('vinyl', q) for s in (-1, 1) for q in (box_(.36, 1.55, .36, s * 1.12, 0, 0, '#E9B79C', .03, 2, (3, 9, 3)), box_(.46, .10, .46, s * 1.12, 1.55, 0, CR, .03), ball(.17, CR, (s * 1.12, 1.80, 0), None, 20, 12), box_(.44, .14, .44, s * 1.12, 0, 0, '#C99A82', .02))]
    arc = [(-1.12 + 2.24 * i / 24, 1.72 + .62 * math.sin(math.pi * i / 24), 0) for i in range(25)]; p += [('vinyl', tube(arc, .035, 8, '#4A6B66', raw=True)), ('vinyl', tube([(a, b - .30 * math.sin(math.pi * i / 24) ** .5 if 0 < i < 24 else b, c) for i, (a, b, c) in enumerate(arc)], .025, 8, '#4A6B66', raw=True))] + sign('SUNNY PARK', 0, 2.30, .05, 1.85, .23, '#5FAE8C', h=.40)
    p += [('vinyl', q) for s in (-1, 1) for x in np.linspace(1.42, 2.1, 5) for q in (rcyl(.018, .82, .004, 6, '#4A6B66', (s * x, .1, 0)), ball(.028, '#4A6B66', (s * x, .94, 0), None, 8, 6))] + [('vinyl', rbox((.85, .035, .03), .01, 1, '#4A6B66', (s * 1.72, y, 0))) for s in (-1, 1) for y in (.22, .78)]
    for x, z, s, c in ((-1.55, -.75, 1.12, '#7CBF7A'), (1.62, -.70, 1.2, '#5FAE8C'), (-.25, -1.25, 1.3, '#8CC98A')):
        p += [('wood', q.xf((x, 0, z), None, s)) for q in trunk(1.0, .10)] + [('soft', puff([((0, 1.50, 0), .50), ((-.34, 1.26, .06), .34), ((.36, 1.28, .04), .36), ((.05, 1.80, -.02), .34), ((.06, 1.26, .28), .31)], c, 1300, 56).xf((x, 0, z), (0, x * 60, 0), s))]
    p += [('matte', lathe([(0, .012), (.6, .012), (.62, 0)], 30, '#E8CFA0', (0, 0, .1), sc=(1.3, 1, .9)))] + [('soft', q.xf((s * 1.35, 0, .36))) for s, sd in ((-1, 1), (1, 2)) for q in flower_patch(['#F28B82', '#F6C445', '#FFF6E6', '#A896EE'], sd, 8, .22)]
    o.append(mk('b_park', p))
    # --- downtown: three towers
    p = []
    for x, z, w, h, c, k in ((-1.02, -.1, 1.02, 3.3, '#8C82C9', 0), (.08, -.25, 1.12, 4.3, '#6F66B4', 1), (1.12, -.05, .96, 2.8, '#B58FC4', 2)):
        d = 1.0; p += [('matte', rbox((w, h, d), .03, 2, paint(c, bottom=.14, y0=0, y1=h), (x, 0, z), base=True, div=(3, 14, 3))), ('vinyl', box_(w + .10, .10, d + .10, x, h - .02, z, lite(c, .3), .02)), ('vinyl', box_(w + .06, .20, d + .06, x, 0, z, lite(c, -.2), .02))]
        r = np.random.RandomState(k + 2); n = int((h - 1.0) / .42)
        for j in range(n):
            for i in range(3): lit = r.rand() < .55; p.append(('glow' if lit else 'gloss', box_(.18, .24, .02, x - w / 2 + w * (i + .5) / 3, .85 + j * .42, z + d / 2 + .002, ('#FFE4A0', '#FFD27E')[r.randint(2)] if lit else '#54508C', .01, 1)))
        p += [('vinyl', box_(.40, .52, .04, x, .12, z + d / 2, lite(c, -.35), .02)), ('glow', box_(.32, .40, .02, x, .14, z + d / 2 + .02, '#FFE9B8', .01, 1))]
    p += [('vinyl', q) for q in (tube([(.08, 4.3, -.25), (.08, 4.95, -.25)], [.035, .01], 8, CR, 2), rcyl(.20, .30, .03, 18, '#E27C72', (-1.02, 3.36, -.1)), lathe([(.22, 0), (0, .16)], 18, '#8A5A44', (-1.02, 3.66, -.1)), box_(.34, .22, .30, 1.12, 2.86, -.05, '#8FB9B0', .03))] + [('glow', ball(.045, '#FF7A6B', (.08, 4.98, -.25), None, 12, 8))] + sign('DOWNTOWN', .05, .98 - .02, .62, 2.3, .24, '#4E3D8E', '#FFE4A0', .38)
    o.append(mk('b_town', p))
    # --- home (little apartment house)
    W = 2.3; p = wallbox(W, 3.0, D, '#F2B8A2') + gable(W, .85, D, 3.0, 0, '#7C6AD6') + [('matte', gtri(W, .85, '#F2B8A2', (0, 3.0, F - .002)))] + door(0, F, '#8FB9B0') + awning(0, 1.74, F, 1.0, '#7C6AD6', 5, .42)
    for y in (.62, 2.0): p += [q for s in (-1, 1) for q in window(s * .74, y, F, .42, .58, box='#8A5A44')]
    p += [('vinyl', rcyl(.17, .05, .02, 24, CR, (0, 3.28, F - .02), (90, 0, 0))), ('gloss', rcyl(.12, .06, .01, 24, '#8FC4DC', (0, 3.28, F - .02), (90, 0, 0))), ('vinyl', box_(.24, .55, .24, .62, 3.35, -.2, '#D98A76', .02)), ('vinyl', box_(.30, .08, .30, .62, 3.88, -.2, CR, .02))]
    o.append(mk('b_home', p))
    # --- bank
    W = 2.9; p = wallbox(W, 2.2, D, '#ECE6F7', '#B9B3D6') + [('vinyl', box_(W + .2, .14, D + .5, 0, 2.2, .15, '#D8D0EE', .03)), ('vinyl', extr([(-W / 2 - .1, 0), (0, .72), (W / 2 + .1, 0)], D + .4, .02, '#6E5A9E', (0, 2.33, .15))), ('vinyl', extr([(-W / 2 + .22, 0), (0, .56), (W / 2 - .22, 0)], .02, .004, '#ECE6F7', (0, 2.39, F + .36)))] + [('metal', rcyl(.17, .04, .015, 28, '#F1C15A', (0, 2.61, F + .36), (90, 0, 0))), ('vinyl', text('$', .22, .012, .002, '#7a5a08', (0, 2.61, F + .405)))]
    for x in (-1.2, -.55, .55, 1.2): p += [('vinyl', lathe([(0, 0), (.16, 0), (.16, .08), (.12, .12), (.115, 1.9), (.16, 1.97), (.16, 2.06), (0, 2.06)], 24, lambda P, N, x=x: np.tile(hx('#FFFDF8'), (len(P), 1)) * (1 - .05 * (np.sin(np.arctan2(P[:, 0], P[:, 2]) * 10) > .3))[:, None], (x, .14, F + .26)))]
    p += [('vinyl', box_(W + .3, .14, .9, 0, 0, F + .20, '#CFC9E6', .02)), ('vinyl', box_(W, .08, .3, 0, 0, F + .76, '#B9B3D6', .02))] + door(0, F, '#6E5A9E', .72, 1.42, y=.14)
    o.append(mk('b_bank', p))
    # --- three filler houses (first floor shop fronts, recolour the 'wall' node)
    for k, (W, h, rc) in enumerate(((2.2, 2.9, '#8A6FC0'), (2.5, 3.5, '#4E8F8F'), (2.0, 2.4, '#D9705F'))):
        w_ = [('@wall', 'matte', [box_(W, h, D, 0, 0, 0, paint('#ffffff', bottom=.08, y0=0, y1=h), .03, 2, (10, 14, 3))])]; p = [('vinyl', box_(W + .06, .16, D + .06, 0, 0, 0, '#CDBFAE', .02))]
        if k == 1: p += cornice(W, h, D, rc)
        else: p += gable(W, .8, D, h, 0, rc); w_[0][2].append(gtri(W, .8, '#ffffff', (0, h, F - .002)))
        p += door((-.6, .7, -.45)[k], F, rc) + window((.45, -.5, .42)[k], .62, F, .7, .74, box=None) + awning((.45, -.5, .42)[k], 1.66, F, .98, rc, 5, .36)
        for y in np.arange(1.86, h - .55, .98): p += [q for s in (-1, 1) for q in window(s * W * .24, y, F, .44, .56, box='#8A5A44' if k != 1 else None)]
        m = model('b_fill%d' % (k + 1), *w_, *[(a, [b]) for a, b in p], dist=.6); o.append(m)
    # --- street things
    o.append(model('hydrant', ('vinyl', [lathe([(0, 0), (.13, 0), (.13, .04), (.095, .06), (.09, .30), (.11, .32), (.11, .35), (.08, .40), (.03, .44), (.03, .47), (0, .475)], 22, '#E8604F'), *[rcyl(.045, .07, .012, 14, '#F6C445', (s * .08, .22, 0), (0, 0, -90 * s)) for s in (-1, 1)], rcyl(.05, .06, .012, 14, '#F6C445', (0, .22, .08), (90, 0, 0))])))
    o.append(model('mailbox', ('vinyl', [org(U(.01, box((0, .42, 0), (.14, .16, .13), .02), cyl((0, .56, 0), .13, .14, .02, (0, 0, 90))), '#6C4CF5', 700, 46), *[rcyl(.018, .28, .004, 8, '#4A3B5E', (sx * .10, 0, sz * .09)) for sx in (-1, 1) for sz in (-1, 1)], rbox((.18, .03, .02), .006, 1, '#3A2A70', (0, .56, .13)), rbox((.12, .10, .01), .004, 1, CR, (0, .42, .132))])))
    o.append(model('sign_sun', ('wood', [rcyl(.03, .9, .008, 10, W2), rbox((.62, .22, .05), .02, 2, W1, (.06, .78, .03)), extr([(.36, .11), (.50, 0), (.36, -.11)], .05, .01, W1, (0, .78, .03))])))
    return _f(o)
for nm in ('box_',): pass
def _group(name, parts):  # allow (mat, mesh) pairs
    d = {}
    for a, b in parts: d.setdefault(a, []).append(b)
    return [(a, b) for a, b in d.items()]
_mk = mk
def mk(name, parts, dist=.6): return model(name, *_group(name, parts), dist=dist)
if __name__ == '__main__': pack(build(), sys.argv[1])
