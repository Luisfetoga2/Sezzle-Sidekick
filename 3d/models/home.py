"""The apartment: shell, window, door and every furniture style the shop sells."""
from tk import *
from props import wood, leaf, model, W1, W2, W3, paw, weave_wall, finish as _f
CRM, TRIM = '#FFF6E6', '#FBF1DF'
X, ZB, ZF, H = 2.15, -2.0, 2.7, 4.4
def wall(x0, x1, y0, y1, z=0, c='#ffffff', n=.11): return grid(x1 - x0, y1 - y0, max(2, int((x1 - x0) / n)), max(2, int((y1 - y0) / n)), c, ((x0 + x1) / 2, (y0 + y1) / 2, z), (90, 0, 0))
def holed(x0, x1, y0, y1, hx0, hx1, hy0, hy1, z, c='#ffffff'): return [wall(x0, hx0, y0, y1, z, c), wall(hx1, x1, y0, y1, z, c), wall(hx0, hx1, y0, hy0, z, c), wall(hx0, hx1, hy1, y1, z, c)]
def side(m, s): return m.xf((s * X, 0, (ZB + ZF) / 2), (0, -90 * s, 0))
def planks(x0, x1, z0, z1, w=.36, col='#ffffff', k=.09, gap='#b9a48a', seed=3):
    r = np.random.RandomState(seed); o = []; n = int(round((x1 - x0) / w)); w = (x1 - x0) / n
    for i in range(n):
        z = z0 - r.rand() * 1.2
        while z < z1:
            L = 1.5 + r.rand() * .9; a, b = max(z, z0), min(z + L, z1); z += L
            if b - a < .05: continue
            t = 1 - r.rand() * .11; cc = hx(col) * t; s_ = r.rand() * 9
            f = lambda P, N, cc=cc, s_=s_: np.tile(cc, (len(P), 1)) * (1 + k * .5 * np.sin(P[:, 0] * 70 + s_ + np.sin(P[:, 2] * 3 + s_) * 1.4) + k * .3 * np.sin(P[:, 0] * 160 + P[:, 2] * 2))[:, None]
            o.append(rbox((w - .008, .03, b - a - .008), .006, 1, f, (x0 + w * (i + .5), -.030, (a + b) / 2), base=True, div=(4, 1, max(2, int((b - a) / .16)))))
    o.append(grid(x1 - x0, z1 - z0, 2, 2, gap, ((x0 + x1) / 2, -.018, (z0 + z1) / 2))); return o
def shell(name, wx, dy=True):
    wd = holed(-X, X, 0, H, *wx, ZB) if wx else [wall(-X, X, 0, H, ZB)]
    sd = [side(wall(-(ZF - ZB) / 2, (ZF - ZB) / 2, 0, H), s) for s in (-1, 1)]
    trim = [rbox((2 * X, .17, .035), .012, 2, TRIM, (0, 0, ZB + .015), base=True), rbox((2 * X, .10, .06), .02, 2, TRIM, (0, H - .4, ZB + .03), base=True)] + [rbox((.035, .17, ZF - ZB), .012, 2, TRIM, (s * (X - .015), 0, (ZF + ZB) / 2), base=True) for s in (-1, 1)]
    return wd, sd, trim
def room():
    w = (-1.72, -.42, 1.42, 2.86); wd, sd, trim = shell('room', w)
    # beadboard wainscot
    wn = [rbox((2 * X, .045, .05), .014, 2, TRIM, (0, .92, ZB + .02), base=True)] + [rbox((.045, .045, ZF - ZB), .014, 2, TRIM, (s * (X - .02), .92, (ZF + ZB) / 2), base=True) for s in (-1, 1)]
    bead = lambda ax: (lambda P, N: np.tile(hx('#FBF1DF'), (len(P), 1)) * (1 - .09 * np.exp(-((((P[:, ax] + 50) % .17) - .085) / .010) ** 2))[:, None])
    def bd(L, ax): return grid(L, .76, int(L / .0212), 5, bead(ax))
    wn += [rbox((.166, .74, .014), .005, 1, '#FBF1DF', (x, .175, ZB + .006), base=True, div=(1, 4, 1)) for x in np.arange(-X + .085, X, .172)] + [rbox((.014, .74, .164), .005, 1, '#FBF1DF', (s * (X - .006), .175, z), base=True, div=(1, 4, 1)) for s in (-1, 1) for z in np.arange(ZB + .085, ZF, .17)]
    shell_ = model('room', ('@walls', 'matte', wd + sd), ('vinyl', trim + wn), dist=.7)
    (x0, x1, y0, y1) = w; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; fr = []
    for x in (x0, x1): fr.append(rbox((.09, y1 - y0 + .16, .10), .02, 2, CRM, (x, cy, ZB)))
    for y in (y0, y1): fr.append(rbox((x1 - x0 + .16, .09, .10), .02, 2, CRM, (cx, y, ZB)))
    fr += [rbox((.04, y1 - y0, .05), .01, 1, CRM, (cx, cy, ZB)), rbox((x1 - x0, .04, .05), .01, 1, CRM, (cx, cy + .1, ZB)), rbox((x1 - x0 + .34, .05, .24), .02, 2, CRM, (cx, y0 - .07, ZB + .10))]
    rod = [rcyl(.018, x1 - x0 + .62, .006, 10, W2, (cx - (x1 - x0 + .62) / 2, y1 + .22, ZB + .12), (0, 0, -90)), *[ball(.04, W1, (cx + s * ((x1 - x0) / 2 + .32), y1 + .22, ZB + .12), None, 12, 8) for s in (-1, 1)]]
    def curtain(s):
        def hf(x, z): return .035 * np.sin(x * 48) * (.6 + .4 * (z + .85) / 1.7)
        g = grid(.44, 1.84, 44, 26, lambda P, N: np.tile(hx('#ffffff'), (len(P), 1)) * (1 + .03 * np.sin(P[:, 0] * 48))[:, None], hf=hf); v = g.v.copy(); t = v[:, 2] / 1.84 + .5  # 0 top..1 bottom
        pinch = 1 - .46 * np.exp(-((t - .66) / .16) ** 2); v[:, 0] = (v[:, 0] + .22) * pinch - .22; v[:, 0] *= -s if s > 0 else 1
        if s > 0: v[:, 0] *= 1; f = g.f[:, ::-1]
        else: f = g.f
        n = g.n.copy()
        if s > 0: n[:, 0] *= -1
        return Mesh(v, n, f, g.c).xf((cx + s * ((x1 - x0) / 2 + .04), y1 + .20 - .92, ZB + .13), (90, 0, 0))
    tie = [org(ell((cx + s * ((x1 - x0) / 2 + .13), y1 + .20 - 1.84 * .66, ZB + .13), (.10, .022, .055)), '#F6C445', 160, 26) for s in (-1, 1)]
    for m in (curtain(-1),): pass
    win = model('window', ('vinyl', fr), ('wood', rod), ('@curtain', 'soft', [curtain(-1), curtain(1)]), ('soft', tie), ('glass', [rbox((x1 - x0, y1 - y0, .006), .001, 1, '#e8f7ff', (cx, cy, ZB - .01))]), ('vinyl', [rcyl(.07, .10, .012, 18, '#F0A79C', (cx + .42, y0 - .045, ZB + .13), None, R2=.085)]), ('soft', [leaf(.17, .035, c, (cx + .42, y0 + .05, ZB + .13), (a, b, 0), .4) for a, b, c in ((-18, 0, '#7DB277'), (-26, 80, '#69A064'), (-22, 160, '#7DB277'), (-28, 240, '#8FC487'), (-10, 300, '#69A064'))]), dist=.4, floor=None)
    # view outside: rooftops of Maple Row and a hill
    out = []; r = np.random.RandomState(4); pal = ['#E9A28C', '#F2CB8D', '#A9C9C6', '#C9B4DE', '#F0B9A9']
    for i, x in enumerate(np.linspace(-3.2, 1.0, 8)):
        h = .9 + r.rand() * .8; c = pal[i % 5]; out += [rbox((.50, h, .4), .02, 1, c, (x, 0, -4.2 - (i % 2) * .5), base=True), extr([(-.31, 0), (0, .30), (.31, 0)], .5, .01, lite(c, -.35), (x, h, -4.2 - (i % 2) * .5)), *[rbox((.10, .13, .02), .01, 1, '#FFF3C9', (x + dx, h - .3 - dy, -3.99 - (i % 2) * .5), base=True) for dx in (-.12, .12) for dy in (0, .3)]]
    out += [org(ell((-1.2, .1, -6.2), (4, 1.6, .8)), '#A9CFAE', 300, 30), org(ell((1.6, .1, -6), (3, 1.2, .8)), '#93C09C', 300, 30)] + [org(U(.06, ell((x, .75, -3.5), (.26, .3, .22)), ell((x + .16, .6, -3.45), (.18, .2, .16))), '#7FB585', 300, 30) for x in (-2.0, -.55)]
    view = model('outside', ('matte', out), floor=None)
    dr = [rbox((.95, 2.06, .06), .012, 2, '#B98BD8' if 0 else '#8FB9B0', (0, 0, 0), base=True)]
    pan = [rbox((.30, h, .02), .012, 2, '#A5CBC2', (sx * .20, y, .032), base=True) for sx in (-1, 1) for y, h in ((.14, .68), (.95, .58))]
    dfr = [rbox((.11, 2.2, .11), .02, 2, CRM, (sx * .53, 0, 0), base=True) for sx in (-1, 1)] + [rbox((1.17, .12, .11), .02, 2, CRM, (0, 2.08, 0), base=True)]
    arch = [extr([(-.30, 0), *[(-.30 * math.cos(t), .20 * math.sin(t)) for t in np.linspace(0, math.pi, 14)][1:-1], (.30, 0)], .02, .004, '#CDE9F2', (0, 1.66, .035)), rbox((.03, .20, .03), .006, 1, '#FFF6E6', (0, 1.66, .04), base=True)]
    door = model('door', ('vinyl', dr + pan + dfr + arch), ('metal', [ball(.042, '#F1C15A', (.38, .98, .085), None, 14, 10), rcyl(.022, .05, .004, 12, '#F1C15A', (.38, .98, .03), (90, 0, 0))]), ('soft', [rbox((.86, .022, .46), .010, 2, paint('#C98B63', (lambda p: np.abs(np.abs(p[:, 0]) - .37) - .012, CRM, .004)), (0, 0, .42), base=True, div=(30, 1, 6)), *[x for x in [paw(.16, CRM, (0, .026, .42), (-90, 0, 0))]]]), dist=.4)
    fl = [model('floor_wood', ('@floor', 'wood', planks(-X, X, ZB, ZF)), floor=None)]
    n = 10; tl = []
    for i in range(n):
        for j in range(11):
            tl.append(rbox((.424, .02, .424), .008, 1, '#FFF8EA' if (i + j) % 2 else '#8FB9B0' if 0 else '#D3B78C', (-X + .215 + i * .43, -.02, ZB + .215 + j * .43), base=True, div=(2, 1, 2)))
    fl.append(model('floor_checker', ('@floor', 'gloss', tl + [grid(2 * X, ZF - ZB, 2, 2, '#b6a184', (0, -.012, .35))]), floor=None))
    pile = lambda P, N: np.tile(hx('#ffffff'), (len(P), 1)) * (1 + .035 * np.sin(P[:, 0] * 37 + np.sin(P[:, 2] * 23) * 2) * np.sin(P[:, 2] * 41 + np.sin(P[:, 0] * 19) * 2) + .060 * np.tanh(7 * np.sin(P[:, 0] * np.pi / .43)))[:, None]
    fl.append(model('floor_carpet', ('@floor', 'soft', [grid(2 * X, ZF - ZB, 96, 104, pile, (0, -.004, .35), hf=lambda x, z: .004 * np.sin(x * 37) * np.sin(z * 41))]), floor=None))
    return [shell_, win, view, door, *fl]
def legs(w, d, h, r=.024, c=W2, splay=.04, tip='#7A4E2C'): return [tube([(sx * (w + splay), 0, sz * (d + splay)), (sx * (w + splay * .85), h * .16, sz * (d + splay * .85)), (sx * w, h, sz * d)], [r * .72, r * .78, r], 12, paint(c, (lambda p: p[:, 1] - h * .15, tip, .004)), 8) for sx in (-1, 1) for sz in (-1, 1)]
def furniture():
    o = []
    # chairs
    cush = org(box((0, .47, .02), (.23, .035, .22), .035), paint('#E9A28C', (lambda p: np.abs(p[:, 1] - .47) - .004, '#C97B6B', .003)), 900, 56)
    slats = [tube([(x, .47, -.21), (x * 1.04, .72, -.25), (x * 1.08, .97, -.30)], .015, 10, W1, 6) for x in (-.13, 0, .13)]
    o.append(model('chair', ('wood', legs(.19, .18, .42) + [rbox((.48, .045, .46), .02, 3, wood(W1), (0, .41, 0), base=True)] + slats + [tube([(x * .22, .44, -.20), (x * .235, .75, -.26), (x * .245, 1.0, -.31)], .022, 12, W2, 6) for x in (-1, 1)] + [org(box((0, 1.0, -.305), (.275, .055, .020), .02, (8, 0, 0)), wood(W1), 700, 60)]), ('soft', [cush])))
    PL, PD = '#E58C80', '#C96F66'; arm = mir(lambda p: box((.40, .42, .04), (.075, .16, .30), .07)(p))
    pf = U(.035, box((0, .33, .05), (.34, .12, .33), .06), arm); bk = U(.03, box((0, .72, -.25), (.40, .36, .10), .09, (8, 0, 0)))
    tuft = [ball((.016, .016, .008), PD, (x, y, -.152 - (y - .72) * .14 + .008), (8, 0, 0), 9, 6) for y, xs in ((.86, (-.2, 0, .2)), (.74, (-.1, .1))) for x in xs]
    o.append(model('chair_plush', ('soft', [org(U(.03, pf, bk), paint(PL, bottom=.10, y0=.2, y1=.6), 4200, 92), org(box((0, .47, .07), (.30, .065, .29), .055), paint('#F2A79A', (lambda p: np.abs(p[:, 1] - .47) - .004, PD, .003)), 1300, 60), *tuft, org(U(.02, box((-.17, .66, -.05), (.14, .14, .045), .045, (-18, 14, 10))), paint('#F6C445', (lambda p: np.abs(p[:, 0] + .17) - .02, '#FFE7A6', .003), (lambda p: np.abs(p[:, 0] + .17) * 0 + np.abs(np.abs(p[:, 0] + .17) - .07) - .008, '#FFE7A6', .003)), 900, 50)]), ('wood', [rcyl(.03, .2, .01, 12, W3, (sx * .33, 0, sz * .26 + .03), R2=.036) for sx in (-1, 1) for sz in (-1, 1)])))
    bean = U(.10, ell((0, .25, .05), (.42, .26, .40)), ell((0, .52, -.14), (.33, .30, .24)), ell((0, .80, -.20), (.12, .10, .10))); bean = cut(.12, bean, ell((0, .60, .20), (.27, .20, .24)))
    seam = lambda p: np.abs(np.abs(np.arctan2(p[:, 0], p[:, 2] + .06)) % 1.047 - .52) * np.hypot(p[:, 0], p[:, 2] + .06) - .005
    o.append(model('chair_bean', ('soft', [org(I(.02, bean, half((0, -1, 0), 0)), paint('#8C78E8', (lambda p: np.abs(p[:, 0]) - .006, '#6F5AD0', .006), bottom=.12, y0=.05, y1=.4, top=.06), 4200, 84), org(tor((0, .89, -.20), .035, .010), '#F6C445', 200, 30)])))
    # tables (top height .74; x span .8)
    vase = lambda x, y, z: [lathe([(0, 0), (.035, 0), (.055, .04), (.05, .085), (.028, .12), (.034, .14), (.028, .138), (.02, .12), (0, .1)], 20, '#8FC7E8', (x, y, z))]
    stems = lambda x, y, z, cs: [q for i, (a, b, c) in enumerate(cs) for q in (tube([(x, y + .1, z), (x + a * .5, y + .2, z + b * .4), (x + a, y + .27 + (i % 2) * .04, z + b)], .0045, 5, '#6FAE79', 4), *[ball((.022, .013, .022), c, (x + a + math.sin(k * 1.257) * .022, y + .275 + (i % 2) * .04, z + b + math.cos(k * 1.257) * .022), None, 8, 6) for k in range(5)], ball(.013, '#F6C445', (x + a, y + .285 + (i % 2) * .04, z + b), None, 8, 6))]
    FL = [(-.05, .02, '#F28B82'), (.045, .03, '#FFF6E6'), (0, -.03, '#C9B4F0')]
    book = lambda y, x=-.22: [rbox((.20, .035, .15), .006, 1, '#6C4CF5', (x, y, .03), (0, 12, 0), base=True), rbox((.18, .03, .14), .006, 1, '#F28B82', (x + .01, y + .035, .03), (0, -8, 0), base=True)]
    o.append(model('table', ('wood', legs(.33, .19, .70, .026) + [rbox((.86, .05, .52), .022, 3, wood(W1, .08), (0, .70, 0), base=True, div=(6, 1, 8)), rbox((.66, .09, .36), .01, 1, W2, (0, .62, 0), base=True)]), ('vinyl', vase(.18, .75, -.02) + book(.75)), ('soft', stems(.18, .75, -.02, FL))))
    OAK = '#C98F55'
    o.append(model('table_oak', ('wood', [lathe([(0, .70), (.42, .70), (.455, .712), (.46, .73), (.45, .748), (.42, .753), (.3, .753), (0, .753)], 44, wood(OAK, .14, 0, 40)), lathe([(.05, .70), (.055, .6), (.09, .5), (.05, .38), (.045, .25), (.075, .16), (.05, .12)], 22, '#A96F3D')] + [tube([(0, .17, 0), (math.sin(a) * .16, .12, math.cos(a) * .16), (math.sin(a) * .30, .025, math.cos(a) * .30)], [.04, .034, .026], 10, '#A96F3D', 7) for a in (0, 2.094, 4.189)] ), ('soft', [lathe([(0, .757), (.22, .757), (.235, .755)], 32, paint('#FFF6E6', (lambda p: np.abs(np.hypot(p[:, 0], p[:, 2]) - .19) - .006, '#F28B82', .004))), *stems(.05, .75, 0, FL + [(.07, -.05, '#F28B82'), (-.07, -.05, '#FFD9A0')])]), ('vinyl', vase(.05, .757, 0)), ('gloss', [rcyl(.04, .07, .008, 18, '#FFF6E6', (-.2, .757, .12)), rcyl(.055, .008, .003, 20, '#8FC7E8', (-.2, .753, .12))])))
    kb = [org(box((x, .06, z), (.17, .055, .17), .05), c, 700, 46) for x, z, c in ((-.52, .02, '#F28B82'), (.52, .02, '#5FA9A5'))]
    pot = [org(U(.012, ell((-.10, .43, 0), (.085, .068, .085)), cap((-.02, .44, 0), (.03, .475, 0), .014)), '#F2E3C4', 600, 44), ball(.014, '#D98A76', (-.10, .503, 0), None, 10, 7), tube([(-.17, .46, 0), (-.225, .47, 0), (-.225, .41, 0), (-.175, .40, 0)], .010, 7, '#D98A76', 6), *[lathe([(0, 0), (.022, 0), (.034, .045), (.030, .045), (.018, .01), (0, .01)], 16, '#F2E3C4', (x, .365, z)) for x, z in ((.10, .08), (.18, -.05))]]
    o.append(model('table_tea', ('wood', [rbox((.72, .045, .50), .02, 3, wood('#8C5A3A', .12), (0, .32, 0), base=True, div=(5, 1, 8))] + [rbox((.055, .32, .055), .012, 2, '#6F442B', (sx * .29, 0, sz * .18), base=True) for sx in (-1, 1) for sz in (-1, 1)]), ('soft', kb), ('gloss', pot)))
    # lamps: node 'bulb' glows
    o.append(model('lamp', ('wood', [rcyl(.15, .035, .014, 28, W2), rcyl(.016, 1.36, .004, 10, W1, (0, .03, 0))]), ('@shade', 'vinyl', [lathe([(.205, 1.34), (.21, 1.35), (.135, 1.66), (.128, 1.66), (.198, 1.35), (.205, 1.34)], 32, paint('#FFE9BE', (lambda p: np.abs(p[:, 1] - 1.375) - .010, '#F28B82', .003)))]), ('@bulb', 'glow', [ball(.055, '#FFF1C4', (0, 1.47, 0), None, 14, 10)])))
    BR = '#EDB945'
    o.append(model('lamp_brass', ('gloss', [lathe([(0, 0), (.15, 0), (.155, .012), (.13, .03), (.03, .045), (.02, .08)], 32, BR), rcyl(.013, 1.45, .003, 10, BR, (0, .03, 0)), tube([(0, 1.46, 0), (.02, 1.62, .0), (.12, 1.72, .02), (.24, 1.68, .04), (.27, 1.58, .05)], .013, 10, BR, 9), lathe([(.03, .17), (.045, .15), (.12, .06), (.155, 0), (.147, 0), (.11, .06), (.03, .145)], 32, BR, (.27, 1.42, .05)), ball(.022, BR, (0, .85, 0), None, 12, 8)]), ('@bulb', 'glow', [ball(.052, '#FFF1C4', (.27, 1.455, .05), None, 14, 10)])))
    cr = lambda P, N: np.tile(hx('#FFF2C6'), (len(P), 1)) * (1 - .10 * sum(np.exp(-np.linalg.norm(P - V(*c), axis=1) ** 2 / r ** 2) for c, r in (((.10, 1.36, .16), .06), ((-.08, 1.24, .19), .045), ((.03, 1.18, .20), .03), ((-.13, 1.40, .14), .035), ((.14, 1.22, .13), .035))))[:, None]
    o.append(model('lamp_moon', ('wood', [rcyl(.16, .03, .012, 28, '#6F5AD0'), tube([(0, .03, -.02), (-.02, .5, -.06), (-.03, .95, -.10), (0, 1.10, -.03)], .016, 10, '#6F5AD0', 9), lathe([(0, 1.09), (.09, 1.095), (.105, 1.115), (.095, 1.115), (.08, 1.105), (0, 1.10)], 24, '#6F5AD0')]), ('@bulb', 'glow', [org(sph((0, 1.30, 0), .215), cr, 1600, 56)]), ('metal', [extr([(x * .04, y * .04) for x, y in star(5, 1, .5)], .012, .003, '#F6C445', (.18, 1.55, .02)), tube([(.18, 1.59, .02), (.10, 1.66, -.02), (0, 1.55, -.08), (-.02, 1.1, -.11)], .003, 5, '#6F5AD0', 6)])))
    # rugs
    fr = lambda R, c: [tube([(math.sin(a) * R, .006, math.cos(a) * R), (math.sin(a) * (R + .05), .004, math.cos(a) * (R + .05))], .007, 4, c, 1) for a in np.linspace(0, 2 * math.pi, 65)[:-1]]
    disc = lambda R, c, n=40: lathe([(0, .016), *[(R * i / n, .016) for i in range(1, n)], (R - .004, .014), (R, .006), (R, 0)], 72, c)
    rr = lambda p: np.hypot(p[:, 0], p[:, 2])
    o.append(model('rug', ('soft', [disc(.95, paint('#E3A79A', (lambda p: np.abs(rr(p) - .84) - .035, '#FFF1DE', .01), (lambda p: np.abs(rr(p) - .62) - .02, '#C97B6B', .01), (lambda p: rr(p) - .42, '#EFC0AE', .01)))]), ('soft', fr(.94, '#FFF1DE')), floor=None))
    RB = ['#F28B82', '#F7B267', '#F6D365', '#8FCF9B', '#7FC4DD', '#A896EE']
    # half-round rainbow rug
    def rain(p):
        r = np.hypot(p[:, 0], p[:, 2] - .55); return np.clip(((1.12 - r) / .135).astype(int), 0, 6)
    hr = 1.12; ring_ = []
    for i, c in enumerate(RB + ['#FFF6E6']):
        a, b = hr - .135 * i, hr - .135 * (i + 1) if i < 6 else .001
        ring_.append(lathe([(a, 0), (a, .010), (a - .004, .02), ((a + b) / 2, .024), (b + .004, .02)], 48, c, (0, 0, .55), (0, 90, 0), arc=180))
    o.append(model('rug_rainbow', ('soft', ring_), floor=None))
    o.append(model('rug_paw', ('soft', [org(I(.01, U(.05, ell((0, 0, .18), (.62, .06, .50)), *[ell((x, 0, z), (r, .05, r * 1.2)) for x, z, r in ((-.68, -.30, .20), (-.25, -.58, .22), (.25, -.58, .22), (.68, -.30, .20))]), half((0, 1, 0), .022), half((0, -1, 0), 0)), paint('#FFF4E2', (ell((0, 0, .2), (.44, .5, .34)), '#F5B9B0', .035), *[(ell((x, 0, z), (.12, .5, .15)), '#F5B9B0', .035) for x, z in ((-.68, -.30), (-.25, -.58), (.25, -.58), (.68, -.30))]), 5200, 96)]), floor=None))
    return o
def monstera(l=.3, w=.13, c='#5FA061'):
    f = lambda p: ell((0, l * .52, 0), (w, l * .5, .007))(p + np.stack([0 * p[:, 0], 0 * p[:, 0], .9 * p[:, 1] ** 2 + .8 * p[:, 0] ** 2], 1))
    g = f
    for s in (-1, 1):
        for k, y in enumerate((.34, .52, .70)): g = cut(.006, g, cap((s * w * .42, l * y, 0), (s * w * 1.3, l * (y + .06), 0), .009, .016))
    return org(g, paint(c, (lambda p: np.abs(p[:, 0]) - .0035, lite(c, .3), .003), top=.10, y0=0, y1=l), 900, 60, ((-w * 1.2, -.02, -.25), (w * 1.2, l * 1.1, .05)))
def decor():
    o = []; pot = lambda c, r=.15, h=.24: [lathe([(0, 0), (r * .72, 0), (r * .76, .01), (r, h - .03), (r * 1.08, h - .03), (r * 1.10, h), (r * .98, h), (r * .9, h - .04), (0, h - .045)], 30, paint(c, (lambda p: np.abs(p[:, 1] - h * .45) - .012, '#FFF6E6', .003)))]
    soil = lambda r, h: [lathe([(0, h - .03), (r * .92, h - .035)], 20, '#6B4A38')]
    lv = []
    for a, b, t, L in ((0, 20, 28, .30), (62, 18, 38, .27), (130, 24, 30, .30), (200, 30, 40, .26), (260, 20, 26, .31), (315, 40, 50, .23), (30, 60, 12, .28)):
        h = .24 + .46 * (1 - t / 80); x, z = math.sin(math.radians(a)) * t / 170, math.cos(math.radians(a)) * t / 170; lv += [tube([(0, .2, 0), (x * .5, h * .7, z * .5), (x, h, z)], .009, 6, '#6FA864', 5), monstera(L, L * .46, '#5FA061' if a % 60 else '#76B36C').xf((x, h - .015, z), None if 0 else (t + 18, a, 0) if 0 else (0, 0, 0)).xf((0, 0, 0))]
        m = lv[-1]; base = V(x, h - .015, z); m.v -= base; m2 = m.xf((0, 0, 0), (t + 24, 0, 0)).xf((0, 0, 0), (0, a, 0)); m2.v += base; lv[-1] = m2
    o.append(model('plant_big', ('vinyl', pot('#7C6AD6', .17, .26)), ('soft', soil(.17, .26) + lv)))
    sp = []
    for i in range(13): a = i * 2.4; t = 14 + (i % 4) * 14; sp.append(leaf(.34 - (i % 3) * .05, .038, ('#7DB277', '#69A064', '#8FC487')[i % 3], (0, .17, 0)).xf((0, -.17, 0)).xf((0, 0, 0), (t, 0, 0)).xf((0, .17, 0), (0, math.degrees(a), 0)))
    o.append(model('plant', ('vinyl', pot('#E9A28C', .12, .19)), ('soft', soil(.12, .19) + sp)))
    frame = lambda w, h, c=W2, d=.035: [rbox((w, .04, d), .012, 2, c, (0, y, 0)) for y in (h / 2 - .02, -h / 2 + .02)] + [rbox((.04, h - .04, d), .012, 2, c, (x, 0, 0)) for x in (w / 2 - .02, -w / 2 + .02)]
    art = [rbox((.46, .60, .012), .002, 1, '#FCEBD2', (0, 0, -.008)), ball((.10, .10, .006), '#F28B82', (.06, .12, .0), None, 24, 5), extr([(-.23, -.30), (-.23, -.05), *[(x, -.05 + .10 * math.sin((x + .23) * 7.5)) for x in np.linspace(-.23, .23, 14)][1:], (.23, -.30)], .008, .002, '#8FB9A0', (0, 0, .004)), extr([(-.23, -.30), *[(x, -.17 + .06 * math.sin((x + .1) * 9)) for x in np.linspace(-.23, .23, 14)], (.23, -.30)], .008, .002, '#5F8F86', (0, 0, .010))]
    o.append(model('wallprint', ('wood', frame(.52, .66, '#8C5A3A')), ('matte', art), floor=None))
    o.append(model('frame', ('wood', frame(.46, .46, W1)), ('matte', [rbox((.42, .42, .010), .002, 1, '#FFFDF6', (0, 0, -.008))]), floor=None))
    cal = [rbox((.42, .50, .02), .012, 2, '#FFFDF6'), rbox((.42, .13, .026), .012, 2, '#F28B82', (0, .185, .0)), *[ball((.018, .018, .01), '#FFF6E6', (x, .225, .014), None, 10, 6) for x in (-.12, .12)]]
    o.append(model('calendar', ('vinyl', cal), floor=None))
    pts = lambda s: [(-1.95 + s * i / 1, 0) for i in range(1)]
    line = [(x, 3.62 - .22 * (1 - (((x + 2.05) % 1.366) / .683 - 1) ** 2), ZB + .06) for x in np.linspace(-2.05, 2.05, 61)]
    cols = ['#FFD88A', '#FFB4A6', '#BFE8C8', '#C7B8FF', '#FFE7B0']
    o.append(model('garland', ('vinyl', [tube(line, .006, 5, '#6B5A7A', raw=True)] + [rcyl(.014, .03, .003, 8, '#6B5A7A', (line[i][0], line[i][1] - .035, line[i][2])) for i in range(2, 60, 4)]), ('@bulb', 'glow', [org(ell((line[i][0], line[i][1] - .075, line[i][2]), (.032, .043, .032)), cols[(i // 4) % 5], 90, 18) for i in range(2, 60, 4)]), floor=None))
    # bookshelf
    bk = [rbox((.86, .04, .30), .01, 2, wood(W1, .08), (0, y, 0), base=True) for y in (.06, .48, .90, 1.32)] + [rbox((.045, 1.38, .32), .012, 2, wood(W2, .08, 1), (s * .43, 0, 0), base=True) for s in (-1, 1)] + [rbox((.86, 1.3, .02), .004, 1, '#9A6C42', (0, .05, -.15), base=True, div=(5, 7, 1))]
    r = np.random.RandomState(8); items = []; BC = ['#F28B82', '#6C4CF5', '#F6C445', '#5FA9A5', '#8FC7E8', '#C97B6B', '#A896EE', '#72C69B']
    for y, x0, x1 in ((.10, -.39, .02), (.52, -.10, .39), (.94, -.39, .10)):
        x = x0
        while x < x1: w = .032 + r.rand() * .030; h = .22 + r.rand() * .10; items.append(rbox((w - .004, h, .19), .006, 1, (lambda P, N, c=BC[r.randint(8)], y=y, h=h: np.where((np.abs(P[:, 1] - y - h * .75) < .02)[:, None], hx('#FFF6E6'), hx(c))), (x + w / 2, y, -.01), base=True, div=(1, 9, 1))); x += w
    items += [org(U(.02, ell((.24, .17, 0), (.075, .08, .07)), ell((.24, .28, .02), (.055, .05, .05)), mir(lambda p: 9 + 0 * p[:, 0]) if 0 else ell((.20, .325, .02), (.02, .02, .015)), ell((.28, .325, .02), (.02, .02, .015))), '#D9A97A', 800, 50), *[ball(.006, '#2b2733', (.24 + s * .02, .29, .067), None, 8, 5) for s in (-1, 1)], ball((.02, .015, .01), '#F6E5CC', (.24, .27, .07), None, 9, 6), rcyl(.07, .13, .012, 20, '#F6C445', (.28, .94, 0)), rcyl(.05, .09, .01, 18, '#F0A79C', (-.27, .52, 0)), ball((.11, .11, .11), '#8FC7E8', (-.02 + .02, 1.50, 0), None, 20, 14), rcyl(.05, .04, .01, 16, W3, (0, 1.36, 0))]
    items += [leaf(.16, .03, '#7DB277', (-.27, .60, 0)).xf((.27, -.60, 0)).xf((0, 0, 0), (t, 0, 0)).xf((-.27, .60, 0), (0, a, 0)) for a, t in ((0, 30), (72, 34), (144, 28), (216, 36), (288, 30), (30, 8))] + [org(U(.01, ell((0.03, 1.53, .06), (.07, .035, .07)), ell((-.04, 1.47, .075), (.04, .05, .045))), '#8FCF9B', 200, 26)]
    o.append(model('bookshelf', ('wood', bk), ('vinyl', items)))
    st = [rbox((.80, .05, .40), .014, 2, wood(W1, .08), (0, .55, 0), base=True), *[rbox((.05, .55, .05), .012, 2, W2, (sx * .34, 0, sz * .15), base=True) for sx in (-1, 1) for sz in (-1, 1)], rbox((.70, .035, .32), .01, 1, W1, (0, .16, 0), base=True), rcyl(.09, .12, .02, 18, '#F0A79C', (-.18, .195, 0)), rbox((.22, .11, .2), .02, 2, '#8C78E8', (.14, .195, 0), base=True)]
    grv = lambda P, N: hx('#F0CFA0') * (1 + .16 * np.sin(P[:, 0] * 160) * np.sin(P[:, 2] * 170))[:, None]
    ins = [grid(.70, .30, 36, 16, grv, (0, .645, 0), hf=lambda x, z: .012 * np.sin(x * 14)), org(U(.03, ell((.20, .66, -.05), (.09, .07, .07)), ell((.12, .65, .0), (.06, .045, .05))), '#B3A8C6', 400, 36), rbox((.12, .12, .1), .02, 2, '#F28B82', (-.16, .64, -.05), base=True), rcyl(.035, .15, .006, 12, '#F6C445', (-.20, .64, -.05)), lathe([(.05, 0), (0, .06)], 12, '#6C4CF5', (-.20, .79, -.05))]
    wd = [tube([(x, .65, z), (x + .02, .72 + h * .4, z), (x - .015, .72 + h, z + .01)], [.012, .009, .003], 6, c, 5) for x, z, h, c in ((.02, -.08, .16, '#69B07A'), (.05, -.06, .10, '#8FCF9B'), (.29, -.07, .18, '#69B07A'), (-.30, -.06, .15, '#8FCF9B'), (-.27, -.08, .20, '#69B07A'))]
    def fish(nm, c, c2): return ('@' + nm, 'vinyl', [org(U(.012, ell((0, 0, 0), (.016, .030, .045))), paint(c, (lambda p: np.abs(p[:, 2] - .008) - .006, c2, .003)), 260, 30), org(U(.006, ell((0, .016, -.055), (.005, .022, .016), (30, 0, 0)), ell((0, -.016, -.055), (.005, .022, .016), (-30, 0, 0))), c2, 130, 22), *[ball(.005, '#2b2733', (s * .014, .006, .028), None, 7, 5) for s in (-1, 1)]])
    o.append(model('fishtank', ('wood', st), ('soft', ins + wd), fish('fish1', '#FF9A52', '#FFF6E6'), fish('fish2', '#F6D24A', '#6C4CF5'), fish('fish3', '#F28B9E', '#FFE3E3'), ('glass', [rbox((.74, .40, .34), .01, 1, '#DDF4FF', (0, .62, 0), base=True)]), ('vinyl', [rbox((.77, .035, .37), .012, 2, '#6B5A7A', (0, 1.02, 0), base=True), rbox((.77, .035, .37), .012, 2, '#6B5A7A', (0, .60, 0), base=True)]), ('@water', 'glass', [rbox((.72, .32, .32), .004, 1, '#9FDDF2', (0, .635, 0), base=True)])))
    return o
def build(): return _f([*room(), *furniture(), *decor()])
if __name__ == '__main__': pack(build(), sys.argv[1])
