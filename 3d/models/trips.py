"""Plane, cabin and the three getaways."""
from tk import *
from props import wood, leaf, model, W1, W2, W3, paw, finish as _f
from town import box_, window, door, gable, gtri, _group
CR = '#FFF6E6'; V1 = '#7B5CFF'
def g(name, parts, **k): return model(name, *_group(name, parts), **k)
def build():
    o = []
    # plane, nose toward +x, about 2.6 long
    fus = U(.10, cap((-.62, 0, 0), (.62, 0, 0), .30, .33), ell((-1.05, .10, 0), (.42, .17, .17), (0, 0, -14)), ell((.86, -.02, 0), (.34, .28, .28)))
    wn = lambda p: np.maximum(np.minimum.reduce([np.hypot(p[:, 0] - x, (p[:, 1] - .07) * .85) - .062 for x in (-.55, -.32, -.09, .14, .37)]), .15 - np.abs(p[:, 2]))
    ck = lambda p: np.maximum(np.abs(p[:, 0] - .86) - .15, np.maximum(.09 - p[:, 1], p[:, 1] - .24)); st = lambda p: np.abs(p[:, 1] + .10 - .10 * np.clip(-p[:, 0] - .5, 0, 1)) - .035
    pl = [org(fus, paint('#FFFDF8', (lambda p: p[:, 1] + .135 - .16 * np.clip(-p[:, 0] - .5, 0, 1), V1, .003), (st, '#F6C445', .003), (ck, '#4E6E9A', .004), (lambda p: np.linalg.norm(np.stack([p[:, 0] - .98, p[:, 1] + .02, (np.abs(p[:, 2]) - .22)], 1), axis=1) - .05, '#F6A7A0', .02)), 6200, 104)]
    wing = lambda s: org(I(.02, ell((-.02, -.08, s * .78), (.27, .045, .66)), lambda p: -s * p[:, 2] + .1), paint('#FFFDF8', (lambda p: 1.14 - np.abs(p[:, 2]), V1, .004)), 900, 56)
    tl = [org(ell((-1.16, .15, 0), (.13, .030, .42)), paint('#FFFDF8', (lambda p: .28 - np.abs(p[:, 2]), V1, .004)), 500, 44), org(I(.02, ell((-1.16, .36, 0), (.20, .34, .035), (0, 0, 24)), lambda p: .08 - p[:, 1]), paint(V1, (lambda p: np.hypot(p[:, 0] + 1.22, p[:, 1] - .46) - .07, '#F6C445', .004)), 700, 50)]
    en = [q for s in (-1, 1) for q in (org(ell((.08, -.19, s * .56), (.20, .10, .10)), paint(V1, (lambda p: .20 - p[:, 0], '#FFFDF8', .004)), 500, 40), ball((.02, .07, .07), '#4A3B5E', (.265, -.19, s * .56), None, 14, 8))]
    o.append(model('plane', ('gloss', pl + [wing(-1), wing(1)] + tl + en + [org(ell((x, .075, s * z), (.055, .066, .012), (-12 * s, 0, 0)), '#4E6E9A', 90, 20) for x, z in ((-.58, .288), (-.34, .299), (-.10, .305), (.14, .311), (.38, .316)) for s in (-1, 1)]), ('vinyl', [tube([(1.13, -.10, -.05), (1.15, -.13, 0), (1.13, -.10, .05)], .010, 6, '#5a2733', 5), *[ball((.012, .022, .02), '#2b2733', (1.155 - .02, .015, s * .09), None, 9, 6) for s in (-1, 1)]]), floor=None))
    # plane interior: two seats by a window, we look from the aisle toward the window wall
    ZB = -1.0; wl = []
    def pan(x0, x1, y0, y1, c): return grid(x1 - x0, y1 - y0, max(2, int((x1 - x0) / .12)), max(2, int((y1 - y0) / .12)), c, ((x0 + x1) / 2, (y0 + y1) / 2, ZB), (90, 0, 0))
    wx = [-1.15, 0, 1.15]; hw, y0, y1 = .29, 1.02, 1.72; ed = [-2.6] + [e for x in wx for e in (x - hw, x + hw)] + [2.6]; C = '#F6F1FB'
    wl += [pan(-2.6, 2.6, 0, y0, C), pan(-2.6, 2.6, y1, 2.35, C)] + [pan(ed[i], ed[i + 1], y0, y1, C) for i in range(0, len(ed), 2)]
    fr = [org(thin(cut(.02, box((x, (y0 + y1) / 2, ZB + .01), (hw + .07, .42, .045), .05), box((x, (y0 + y1) / 2, ZB), (hw - .02, .33, .3), .16))), '#FFFFFF', 1500, 70) for x in wx]; shd = [rbox((hw * 2 - .02, .20, .02), .008, 1, '#DCD4EC', (x, y1 - .02, ZB + .0)) for x in wx]
    bins = [org(box((0, 2.42, ZB + .32), (2.6, .20, .34), .10), paint(C, (lambda p: np.abs(np.abs(p[:, 0]) % 1.15 - .575) - .006, '#CFC5E4', .004), (lambda p: np.abs(p[:, 1] - 2.36) - .004, '#CFC5E4', .004)), 1200, 80, ((-2.7, 2.1, ZB - .1), (2.7, 2.75, ZB + .8))), rbox((5.2, .05, .02), .008, 1, V1, (0, .92, ZB + .015))]
    st_ = []
    for x in (-.52, .52): st_ += [org(U(.05, box((x, .42, -.42), (.33, .10, .30), .08), box((x, .92, -.72), (.32, .46, .09), .08, (-6, 0, 0)), box((x, 1.40, -.76), (.21, .12, .08), .07, (-6, 0, 0))), paint('#8C78E8', (lambda p, x=x: np.maximum(np.abs(p[:, 0] - x) - .19, np.maximum(1.30 - p[:, 1], .0)), CR, .006), (lambda p, x=x: np.abs(np.abs(p[:, 0] - x) - .22) - .005, '#6F5AD0', .003)), 3400, 84), *[org(box((x + s * .36, .60, -.46), (.045, .035, .26), .03), '#5C4A6B', 240, 34) for s in (-1, 1)], *[rbox((.05, .32, .40), .015, 1, '#5C4A6B', (x + s * .30, .02, -.45), base=True) for s in (-1, 1)]]
    fl = [grid(5.2, 2.6, 24, 12, '#7C74A8', (0, 0, .3))]
    o.append(model('cabin_in', ('vinyl', wl + fr + shd + bins), ('soft', st_ + fl), dist=.5))
    # log cabin
    W, D, H = 2.5, 1.7, 1.35; F = D / 2; lg = []
    for j in range(7):
        y = .10 + j * .185
        for z in (-F, F): lg.append(rcyl(.10, W + .34, .02, 12, wood('#B57A48', .14, 0, 50, j), (-(W + .34) / 2, y, z), (0, 0, -90)))
        for x in (-W / 2, W / 2): lg.append(rcyl(.10, D + .30, .02, 12, wood('#A86E40', .14, 2, 50, j), (x, y + .09, -(D + .30) / 2), (90, 0, 0)))
    p = [('wood', q) for q in lg] + [('wood', gtri(W, .97, wood('#B57A48', .1, 0), (0, H, z))) for z in (F + .02,)] + [(a, b) for a, b in gable(W + .3, 1.02, D + .3, H - .02, 0, '#4E8F72')] + door(-.50, F + .09, '#7A4E2C', .60, 1.02, y=.06) + window(.55, .50, F + .09, .62, .52, '#FFF6E6', '#FFE2A0', '#7A4E2C')
    p += [('wood', box_(W + .5, .07, .95, 0, 0, F + .55, wood('#C08D5C', .1), .015)), *[('wood', rcyl(.045, 1.28, .01, 10, '#8F6038', (s * 1.30, 0, F + .92))) for s in (-1, 1)], ('wood', rbox((W + .7, .06, 1.0), .02, 1, '#4E8F72', (0, 1.36, F + .58), (14, 0, 0))), ('vinyl', box_(.32, .85, .32, .70, 1.75, -.25, '#B6A8B8', .03)), ('vinyl', box_(.40, .08, .40, .70, 2.58, -.25, '#8F8296', .02)), ('vinyl', paw(.26, CR, (0, H + .46, F + .05), None, .02))]
    o.append(g('logcabin', p))
    lf = [tube([(math.sin(a) * .26, .05, math.cos(a) * .26), (math.sin(a) * -.02, .20, math.cos(a) * -.02)], .045, 9, wood('#8C5E3A', .2, 1), 2) for a in np.linspace(0, 6.28, 6)[:-1]]
    st = [org(ell((math.sin(a) * .36, .05, math.cos(a) * .36), (.08, .065, .07), (0, a * 57, 0)), '#A8A0B4', 80, 16) for a in np.linspace(0, 6.28, 11)[:-1]]
    fm = lambda R, H_, c: org(lambda p: (np.hypot(p[:, 0], p[:, 2]) - R * np.sqrt(np.clip(p[:, 1] - .05, 0, 9) / .12 * np.clip(1 - (p[:, 1] - .05) / H_, 0, 1) ** 1.7 + 1e-9) * .8) * .5, c, 380, 40, ((-.4, 0, -.4), (.4, .9, .4)))
    o.append(model('campfire', ('wood', lf), ('vinyl', st), ('@flame', 'glow', [fm(.21, .60, '#FF9A3C')]), ('@flame2', 'glow', [fm(.13, .40, '#FFE07A').xf((0, .0, .10))])))
    o[-1].nodes[o[-1].ix['flame']]['pivot'] = V(0, .06, 0); o[-1].nodes[o[-1].ix['flame2']]['pivot'] = V(0, .06, .10)
    tn = [extr([(-.85, 0), (0, 1.15), (.85, 0)], 1.4, .02, '#F2A65E', (0, 0, -.1)), extr([(-.36, 0), (0, .85), (.36, 0)], .02, .004, '#7A4A2A', (0, 0, .61)), *[rbox((.06, 1.44, 1.46), .02, 1, '#E27C72', (s * .425, .585, -.1), (0, 0, s * 36.5)) for s in ()], tube([(0, 1.15, -.85), (0, 1.15, .65)], .022, 8, CR, 1), *[extr([(0, 0), (s * .36, 0), (s * .52, .30), (0, .85)], .02, .004, '#FFD9A0', (0, 0, .625), (0, s * 14, 0)) for s in (-1, 1)]]
    o.append(model('tent', ('soft', tn), ('wood', [q for s in (-1, 1) for q in (tube([(s * .84, .10, .6), (s * 1.15, 0, .85)], .008, 5, CR, 1), rcyl(.02, .10, .005, 7, W2, (s * 1.15, 0, .85)))])))
    # beach
    um = [lathe([(.90, 1.62), (.62, 1.86), (.30, 1.99), (0, 2.03)][::1], 48, lambda P, N: np.where((np.floor((np.arctan2(P[:, 0], P[:, 2]) + math.pi) / (math.pi / 4) + 1e-6) % 2 == 0)[:, None], hx('#F28B82'), hx(CR))), lathe([(0, 2.01), (.30, 1.97), (.62, 1.84), (.90, 1.61)], 48, '#F6CFC0'), rcyl(.022, 2.05, .005, 10, CR), ball(.05, '#F6C445', (0, 2.06, 0), None, 12, 8)]
    o.append(model('umbrella', ('vinyl', um)))
    p = [('wood', box_(2.3, .10, 1.7, 0, .52, 0, wood('#C79A66', .1), .02)), *[('wood', rcyl(.055, .56, .01, 10, '#9A6C42', (sx * .95, 0, sz * .65))) for sx in (-1, 1) for sz in (-1, 1)], ('wood', box_(1.7, .95, 1.1, 0, .62, -.15, wood('#D9B27C', .12, 1, 60), .02, 2, (10, 8, 2))), *[('wood', rcyl(.04, 1.0, .008, 10, '#9A6C42', (s * 1.02, .6, .72))) for s in (-1, 1)]]
    rows = 5
    for i in range(rows): r1 = 1.62 - i * .33; y = 1.50 + i * .20; p.append(('soft', lathe([(r1 - .42, y + .30), (r1, y), (r1 - .02, y - .045), (r1 - .42, y + .20)][::-1], 40, lambda P, N, i=i: np.tile(hx('#DDB56C' if i % 2 else '#CFA358'), (len(P), 1)) * (1 + .12 * np.sin(np.arctan2(P[:, 0], P[:, 2]) * 60 + i))[:, None], sc=(1, 1, .82))))
    p += [('soft', ball((.12, .10, .10), '#B98A45', (0, 2.58, 0), None, 12, 8))] + door(-.38, .41, '#5FB0BE', .48, .78, y=.62) + window(.42, .92, .41, .42, .38, CR, '#A7DCE8') + [('wood', box_(.70, .05, .24, -.0, y, .98 + k * .2, '#C79A66', .01)) for k, y in enumerate((.38, .20, .03))]
    o.append(g('hut', p))
    o.append(model('beachball', ('gloss', [ball(.20, lambda P, N: np.array([hx(['#F28B82', CR, '#F6C445', CR, '#5FB0BE', CR][int(((math.atan2(q[0], q[2]) + math.pi) / (math.pi / 3) + 1e-6)) % 6]) for q in P]), (0, .20, 0), None, 48, 20)])))
    o.append(model('shell', ('vinyl', [org(U(.01, *[ell((math.sin(a) * .05, .022, math.cos(a) * .05), (.018, .018, .05), (0, math.degrees(a), 0)) for a in (-1, -.5, 0, .5, 1)]), '#F6C1B4', 400, 40)])))
    sf = [(math.cos(math.radians(90 + i * 36)) * (.13 if i % 2 == 0 else .055), math.sin(math.radians(90 + i * 36)) * (.13 if i % 2 == 0 else .055)) for i in range(10)]
    o.append(model('starfish', ('vinyl', [extr(sf, .03, .014, '#F2A65E', (0, .02, 0), (-90, 0, 0))])))
    o.append(model('suitcase', ('vinyl', [org(box((0, .24, 0), (.24, .20, .10), .05), paint('#6C4CF5', (lambda p: np.abs(np.abs(p[:, 0]) - .13) - .018, '#F6C445', .003)), 900, 52), tube([(-.07, .44, 0), (-.06, .52, 0), (.06, .52, 0), (.07, .44, 0)], .013, 8, '#4A3B5E', 6), *[ball(.03, '#4A3B5E', (sx * .18, .03, sz * .06), None, 10, 7) for sx in (-1, 1) for sz in (-1, 1)], paw(.13, CR, (0, .24, .103))])))
    return _f(o)
if __name__ == '__main__': pack(build(), sys.argv[1])
