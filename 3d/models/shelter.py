"""Willow Lane Shelter & Supply."""
from tk import *
from props import wood, leaf, model, W1, W2, W3, paw, weave_wall, duck, finish as _f
from home import planks, wall, side, X, ZB, ZF, H, TRIM, CRM, legs
def stand(x, z, w, d, h, c='#8FB9B0', door=True):
    o = [rbox((w, h - .04, d), .02, 2, c, (x, 0, z), base=True, div=(6, 6, 4)), rbox((w + .06, .045, d + .05), .016, 2, wood(W1, .08), (x, h - .045, z), base=True, div=(5, 1, 5))]
    if door: o += [rbox((w / 2 - .06, h - .16, .02), .012, 2, lite(c, .18), (x + s * (w / 4 - .005), .05, z + d / 2 + .004), base=True) for s in (-1, 1)] + [ball(.018, '#F1C15A', (x + s * .045, h * .55, z + d / 2 + .022), None, 10, 7) for s in (-1, 1)]
    return o
def tank(x, y, z, w, d, h): return [rbox((w, h, .008), .002, 1, '#dff5ff', (x, y, z - d / 2), base=True), rbox((w, h * .34, .008), .002, 1, '#dff5ff', (x, y, z + d / 2), base=True), rbox((.008, h, d), .002, 1, '#dff5ff', (x - w / 2, y, z), base=True), rbox((.008, h, d), .002, 1, '#dff5ff', (x + w / 2, y, z), base=True)]
def rim(x, y, z, w, d, c='#6B5A7A', t=.03): return [rbox((w + t, t, t), .008, 1, c, (x, y, z + s * d / 2), base=True) for s in (-1, 1)] + [rbox((t, t, d), .008, 1, c, (x + s * w / 2, y, z), base=True) for s in (-1, 1)]
def shelf_stuff(y, z, x0):
    B = ['#F28B82', '#5FA9A5', '#F6C445', '#8C78E8', '#8FC7E8', '#72C69B']; o = []
    x = x0
    for i, k in enumerate('bctjbcbt'):
        c = B[i % 6]
        if k == 'b': o += [rbox((.15, .21, .10), .02, 2, paint(c, (lambda p, y=y: np.abs(p[:, 1] - y - .11) - .035, '#FFF6E6', .004)), (x, y, z), base=True, div=(1, 12, 1)), paw(.05, c, (x, y + .11, z + .053))]
        if k == 'c': o += [rcyl(.055, .12, .008, 18, paint(c, (lambda p, y=y: np.abs(p[:, 1] - y - .06) - .025, '#FFF6E6', .003)), (x + s * .06, y, z)) for s in (-1, 1)] + [rcyl(.055, .12, .008, 18, lite(c, .15), (x, y + .12, z))]
        if k == 't': o += [ball(.065, c, (x, y + .065, z), None, 16, 10), ring(.064, .006, 1, '#FFF6E6', (x, y + .065, z), (90, 20, 0), 24, 6)]
        if k == 'j': o += [lathe([(0, 0), (.06, 0), (.068, .02), (.068, .13), (.05, .16), (0, .16)], 20, '#F0D9A8', (x, y, z)), rcyl(.052, .035, .01, 18, c, (x, y + .155, z))]
        x += .262
    return o
def build():
    sd = [side(wall(-(ZF - ZB) / 2, (ZF - ZB) / 2, 0, H, 0, '#F8E7C6'), s) for s in (-1, 1)]; wl = [wall(-X, X, 0, H, ZB, '#F8E7C6')] + sd
    trim = [rbox((2 * X, .16, .035), .012, 2, '#A9CFC0', (0, 0, ZB + .015), base=True), rbox((2 * X, .05, .05), .014, 2, TRIM, (0, 1.02, ZB + .02), base=True)] + [rbox((.035, .16, ZF - ZB), .012, 2, '#A9CFC0', (s * (X - .015), 0, (ZF + ZB) / 2), base=True) for s in (-1, 1)] + [rbox((.05, .05, ZF - ZB), .014, 2, TRIM, (s * (X - .02), 1.02, (ZF + ZB) / 2), base=True) for s in (-1, 1)]
    low = [wall(-X, X, .16, 1.02, ZB + .006, '#BFDCCD')] + [side(wall(-(ZF - ZB) / 2, (ZF - ZB) / 2, .16, 1.02, .006, '#BFDCCD'), s) for s in (-1, 1)]
    fl = planks(-X, X, ZB, ZF, .36, '#DDB27C', seed=5)
    # shelves
    sh = [rbox((2.2, .045, .24), .014, 2, wood(W1, .08), (.55, y, ZB + .13), base=True, div=(12, 1, 3)) for y in (1.72, 2.22)] + [rbox((.04, .14, .18), .01, 2, W3, (x, y - .14, ZB + .10), base=True) for y in (1.72, 2.22) for x in (-.35, 1.45)]
    st = shelf_stuff(1.765, ZB + .13, -.38) + shelf_stuff(2.265, ZB + .13, -.36)[::-1]
    # sign
    sg = [rbox((2.7, .52, .07), .05, 4, '#6C4CF5', (.0, 3.12, ZB + .06)), rbox((2.58, .42, .075), .04, 4, '#FFF6E6', (.0, 3.12, ZB + .062)), text('Willow Lane', .235, .012, .003, '#5B3BE0', (.06, 3.185, ZB + .105)), text('SHELTER & SUPPLY', .098, .010, .002, '#E8705F', (.06, 3.0, ZB + .105)), paw(.17, '#F28B82', (-1.08, 3.11, ZB + .108)), paw(.17, '#F28B82', (1.12, 3.11, ZB + .108))] + [tube([(x, 3.36, ZB + .06), (x * .9, 3.8, ZB + .03)], .008, 6, '#8a6a4b', 3) for x in (-.95, .95)]
    # bunting
    bl = [(x, 3.92 - .16 * (1 - (((x + 2.1) % 1.4) / .7 - 1) ** 2), ZB + .10) for x in np.linspace(-2.1, 2.1, 49)]; BC = ['#F28B82', '#F6C445', '#72C69B', '#8C78E8', '#8FC7E8']
    bun = [tube(bl, .006, 5, '#FFF6E6', raw=True)] + [extr([(-.085, 0), (.085, 0), (0, -.17)], .008, .002, BC[(i // 3) % 5], (bl[i][0], bl[i][1] - .005, bl[i][2])) for i in range(1, 48, 3)]
    # counter with till (Sezzle plate added at run time)
    cx, cz = .34, -.98
    co = [rbox((1.34, .74, .50), .03, 3, '#8FB9B0', (cx, 0, cz), base=True, div=(8, 6, 4)), rbox((1.44, .06, .60), .02, 3, wood(W1, .08), (cx, .74, cz), base=True, div=(8, 1, 6)), rbox((1.34, .07, .52), .01, 1, '#6E9A90', (cx, 0, cz), base=True), *[rbox((.38, .46, .02), .014, 2, '#A9CFC6', (cx + s * .43, .16, cz + .25), base=True) for s in (-1, 0, 1)]]
    till = [rbox((.30, .10, .26), .02, 3, '#6B5A7A', (cx + .42, .80, cz), base=True), rbox((.27, .17, .04), .016, 3, '#4A3B5E', (cx + .42, .90, cz - .02), (-14, 0, 0), base=True), rbox((.10, .10, .008), .003, 1, '#CFE9D6', (cx + .42, .97, cz - .066), (-14, 0, 0))] + [lathe([(0, 0), (.05, 0), (.075, .05), (.07, .055), (.045, .02), (0, .015)], 20, '#F28B82', (cx - .48, .80, cz + .05)), *[ball((.018, .012, .014), '#C68F62', (cx - .48 + math.sin(i * 2.4) * .032, .84, cz + .05 + math.cos(i * 2.4) * .032), None, 7, 5) for i in range(7)]]
    # snake terrarium (upper left)
    a = stand(-1.52, -1.56, 1.02, .56, .98, '#B9A3DC'); y = .98
    sn = [rbox((.94, .05, .48), .01, 1, '#8FB878', (-1.52, y, -1.56), base=True), tube([(-1.92, y + .04, -1.66), (-1.72, y + .20, -1.72), (-1.42, y + .26, -1.70), (-1.12, y + .42, -1.72)], [.032, .03, .024, .014], 10, wood('#8C6442', .2, 1, 60), 8)] + [leaf(.13, .034, c, p, r) for c, p, r in (('#6FAE79', (-1.12, y + .41, -1.72), (-10, 10, -40)), ('#82BD84', (-1.13, y + .42, -1.72), (-20, 0, 20)), ('#6FAE79', (-1.42, y + .27, -1.70), (-30, 0, 10)), ('#82BD84', (-1.74, y + .19, -1.72), (-20, 0, 34)))]
    gl = tank(-1.52, y, -1.56, .96, .50, .62); rm = rim(-1.52, y, -1.56, .96, .50) + rim(-1.52, y + .61, -1.56, .96, .50)
    # turtle tank (left middle)
    b = stand(-1.62, -.12, .84, .66, .44, '#F0B9A2'); y2 = .44
    tt = [grid(.78, .60, 20, 14, lambda P, N: hx('#EBD3A0') * (1 + .06 * np.sin(P[:, 0] * 190) * np.sin(P[:, 2] * 170))[:, None], (-1.62, y2 + .06, -.12), hf=lambda x, z: .012 * np.sin(x * 15 + 1) * np.cos(z * 13)), org(U(.04, ell((-1.90, y2 + .08, -.30), (.09, .07, .08)), ell((-1.80, y2 + .07, -.33), (.06, .05, .05))), '#B3A8C6', 360, 36), *[leaf(.15, .034, c, (-1.93, y2 + .06, -.10), (-14, a_, r)) for c, a_, r in (('#6FAE79', 0, 14), ('#82BD84', 40, -20), ('#6FAE79', -40, 34))]]
    hl = [tube([(-1.24, y2, -.40), (-1.23, y2 + .50, -.40), (-1.33, y2 + .66, -.34), (-1.44, y2 + .60, -.28)], .012, 8, '#5C4A6B', 7), lathe([(.03, .09), (.045, .07), (.085, 0), (.078, 0), (.03, .06)], 20, '#6C4CF5', (-1.45, y2 + .50, -.27), (18, 0, -20))]
    gl += tank(-1.62, y2, -.12, .80, .62, .34); rm += rim(-1.62, y2, -.12, .80, .62) + rim(-1.62, y2 + .33, -.12, .80, .62)
    # cat tree (right)
    tx, tz = 1.52, -1.38; rope = lambda P, N: hx('#E3C493') * (1 + .10 * np.sin(P[:, 1] * 260))[:, None]
    post = lambda x, z, y0, h, r=.055: lathe([(r, y0 + h * i / 26) for i in range(27)], 16, rope, (x, 0, z))
    PL = '#8FC1B5'; plat = lambda x, y, z, r: org(I(.012, U(.02, cyl((x, y, z), r, .04, .03), tor((x, y + .045, z), r - .04, .035)), half((0, 9, 0), -99) if 0 else cyl((x, y, z), r + .1, .2, .02)), paint(PL, (lambda p: r - .085 - np.hypot(p[:, 0] - x, p[:, 2] - z) - 99 if 0 else np.hypot(p[:, 0] - x, p[:, 2] - z) - (r - .075), '#FFF1DE', .008)), 1200, 56)
    ct = [org(box((tx, .04, tz), (.48, .04, .36), .035), PL, 500, 48), plat(tx + .05, 1.02, tz + .02, .30), plat(tx - .30, .55, tz + .14, .21), org(cut(.02, box((tx + .20, .26, tz + .02), (.20, .19, .20), .05), sph((tx + .20, .28, tz + .24), .12)), PL, 1100, 56), *[ball(.035, c, (tx - .42, .38, tz + .24), None, 12, 8) for c in ('#F6C445',)], tube([(tx - .42, .54, tz + .24), (tx - .42, .40, tz + .24)], .004, 5, '#8a6a4b', 2)]
    pt = [post(tx + .05, tz + .02, .06, .94), post(tx - .30, tz + .14, .06, .46)]
    # dog pen (front left)
    px, pz = -1.22, 1.22; pick = lambda x, z, r=0: rbox((.055, .42, .022), .010, 2, '#FFF6E6', (x, .02, z), (0, r, 0), base=True)
    pen = [pick(px + x, pz - .50) for x in np.linspace(-.72, .72, 13)] + [pick(px + s * .76, pz + z, 90) for s in (-1,) for z in np.linspace(-.40, .28, 7)] + [rbox((1.52, .035, .018), .008, 1, '#F1DFC0', (px, y_, pz - .516)) for y_ in (.14, .34)] + [rbox((.018, .035, .76), .008, 1, '#F1DFC0', (px + s * .776, y_, pz - .06)) for s in (-1,) for y_ in (.14, .34)] + [ball(.036, '#F6C445', (px + sx * .76, .46, pz + z), None, 12, 8) for sx, z in ((-1, -.50), (1, -.50), (-1, .33))] + [rcyl(.022, .44, .006, 10, '#FFF6E6', (px + sx * .76, 0, pz + z)) for sx, z in ((-1, -.50), (1, -.50), (-1, .33))]
    bed = org(U(.02, tor((px, .09, pz - .06), .37, .08, sx=1.12, sz=.92, ry=1.05), cyl((px, .05, pz - .06), .37, .045, .03)), paint('#E27C72', (lambda p: np.abs(p[:, 1] - .105) - .004, '#FBE6D4', .003)), 3200, 76); cs = org(ell((px, .075, pz - .06), (.34, .055, .27)), '#FFF1DE', 900, 48)
    # pool (front right)
    qx, qz = 1.22, 1.12; pool = [org(tor((qx, y_, qz), .60, .085, sx=1, sz=.86, ry=.9), c, 1500, 68) for y_, c in ((.07, '#8FC7E8'), (.20, '#FFF6E6'))] + [lathe([(0, .02), (.56, .02)], 30, '#BFE6F5', (qx, 0, qz), sc=(1, 1, .86))]
    wt = [lathe([(0, .17), (.1, .17), (.2, .17), (.3, .17), (.4, .17), (.5, .17), (.565, .17)], 40, '#8FD0E8', (0, 0, 0), sc=(1, 1, .86))]
    rug = [lathe([(0, .016), *[(.74 * i / 30, .016) for i in range(1, 30)], (.735, .013), (.74, 0)], 60, paint('#F0A79C', (lambda p: np.abs(np.hypot(p[:, 0], p[:, 2]) - .64) - .03, '#FFF1DE', .01), (lambda p: np.hypot(p[:, 0], p[:, 2]) - .30, '#F6BDB2', .02)), (0, 0, .42), sc=(1, 1, .80))]
    fr = []
    for x, y_, r, c in ((-1.62, 2.05, 4, '#F28B82'), (-1.16, 2.22, -3, '#72C69B'), (-1.62, 2.50, -4, '#8C78E8')): fr += [rbox((.34, .34, .03), .014, 2, W2, (x, y_, ZB + .02), (0, 0, r)), rbox((.28, .28, .034), .006, 1, '#FFFDF6', (x, y_, ZB + .021), (0, 0, r)), paw(.16, c, (x, y_ - .005, ZB + .040), (0, 0, r))]
    m = model('shelter', ('matte', wl), ('vinyl', low + trim + co + till + a + b + st + sg + rm + fr + hl + pool + pen), ('soft', bun + sn[2:] + ct + [bed, cs] + rug + tt[1:]), ('wood', fl + sh + [sn[1]] + pt), ('grass', [sn[0], tt[0]]), ('glow', [ball(.032, '#FFE0A0', (-1.447, y2 + .505, -.268), None, 12, 8)]), dist=.6)
    g = model('shelter_glass', ('glass', gl), floor=None)
    w = Model('shelter_water'); w.add('root', 'water', *wt); w._bake = (None, .2)
    ap = model('shelter_apron', ('wood', planks(-X, X, ZF, ZF + 4.5, .36, '#DDB27C', seed=8)), floor=None)
    return _f([m, g, ap]) + [w]
if __name__ == '__main__': pack(build(), sys.argv[1])
