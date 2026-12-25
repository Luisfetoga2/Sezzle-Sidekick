"""Player, shelter owner and the café customers. All share one humanoid rig."""
from tk import *
from pets import on, eye, line, INK, PINK, CREAM

def person(name, **o):
    M = Model(name); g = lambda k, d=None: o.get(k, d); K = g('leg', .36)  # hip height
    skin, top, pants, shoe, hair = g('skin'), g('top'), g('pants'), g('shoe'), g('hair'); W = g('wide', 1.0); T = g('torso', .27); y0 = K
    M.node('hips', 'root', (0, K, 0)); M.add('hips', 'soft', org(U(.05, ell((0, K + .02, 0), (.118 * W, .075, .095)), mir(cap((.06 * W, K, 0), (.062 * W, K - .06, 0), .064))), pants, 700, 48))
    # legs
    for s, n in ((1, 'L'), (-1, 'R')):
        x = s * .063 * W; kn = K * .53
        M.node('leg' + n, 'hips', (x, K, 0)); M.add('leg' + n, 'soft', org(cap((x, K - .01, 0), (x, kn, 0), .064, .054), pants, 420, 40))
        M.node('shin' + n, 'leg' + n, (x, kn, 0)); sh = U(.012, cap((x, kn, 0), (x, .085, 0), .054, .051), tor((x, .085, 0), .046, .014))
        M.add('shin' + n, 'soft', org(sh, paint(pants, (lambda p: np.abs(p[:, 1] - .097) - .0025, lite(pants, -.3), .002)), 700, 48))
        f = I(.012, U(.03, ell((x, .045, .03), (.054, .05, .088)), ell((x, .06, -.015), (.05, .06, .052))), half((0, -1, 0), 0))
        M.add('shin' + n, 'vinyl', org(f, paint(shoe, (lambda p: p[:, 1] - .02, '#F6F0E4', .002), (lambda p, x=x: np.maximum(np.abs(p[:, 1] - .036) - .003, -p[:, 2] + .07), '#F6F0E4', .003, .7)), 1100, 56))
        lc = on(f, [(x - .02, .078), (x + .02, .083)], .002, .5, (0, -.35, -1)); 
        for k in range(2):
            a = on(lambda p, f=f: f(p), [(x - .022, .07 + k * .014), (x, .074 + k * .014), (x + .022, .07 + k * .014)], .001); M.add('shin' + n, 'vinyl', tube(a, .0035, 5, '#F6F0E4', 3))
    # torso
    ty = K + .03; ym = ty + T; body = U(.05, cap((0, ty + .02, 0), (0, ym - .055, 0), .125 * W, .098 * W), ell((0, ym - .05, 0), (.125 * W, .06, .088)))
    sq = lambda p: p * V(1, 1, 1.14); tf = lambda p: body(sq(p)) / 1.1
    M.node('torso', 'hips', (0, K + .03, 0)); trunk = I(.014, tf, half((0, -1, 0), -(ty - .035)))
    M.add('torso', 'soft', org(trunk, paint(top, (lambda p: np.abs(p[:, 1] - (ty - .012)) - .003, lite(top, -.18), .002), top=.05, y0=ty, y1=ym), 2600, 74)); M.torso = tf
    M.add('torso', 'soft', org(cap((0, ym - .05, 0), (0, ym + .05, 0), .052), skin, 240, 30))
    # head
    hy = ym + .185; hc = V(0, hy, .005); M.node('head', 'torso', (0, ym + .01, 0))
    base = U(.06, ell(hc, (.198, .186, .18)), mir(ell((.10, hy - .06, .06), (.085, .075, .09)))); hd = U(.012, base, ell((0, hy - .032, .186), (.019, .015, .016)))
    M.add('head', 'soft', org(hd, paint(skin, (mir(sph((.122, hy - .062, .152), .034)), PINK, .024, .6), (ell((0, hy - .032, .2), (.018, .012, .012)), mixc(skin, PINK, .45), .01, .5)), 3600, 84))
    M.add('head', 'soft', *[org(cut(.008, ell((s * .198, hy - .02, .0), (.026, .038, .026), (0, 0, s * -8)), ell((s * .215, hy - .02, .016), (.014, .022, .014))), paint(skin, (sph((s * .215, hy - .02, .016), .018), mixc(skin, PINK, .4), .01)), 260, 34) for s in (-1, 1)])
    for s, n in ((1, 'L'), (-1, 'R')):
        eye(M, 'head', hd, s * .075, hy + .004, .0225, .031, n)
        bx = s * .078; M.node('brow' + n, 'head', (bx, hy + .062, .17)); M.add('brow' + n, 'vinyl', line(hd, [(bx - s * .028, hy + .058), (bx, hy + .066), (bx + s * .028, hy + .056)], .0055, lite(hair, -.1) if g('browhair', 1) else INK))
    M.node('mouthHappy', 'head', (0, hy - .07, .17)); M.add('mouthHappy', 'vinyl', line(hd, [(-.036, hy - .07), (-.018, hy - .083), (0, hy - .087), (.018, hy - .083), (.036, hy - .07)], .006))
    M.node('mouthSad', 'head', (0, hy - .08, .17)); M.add('mouthSad', 'vinyl', line(hd, [(-.028, hy - .092), (-.014, hy - .080), (0, hy - .077), (.014, hy - .080), (.028, hy - .092)], .006))
    M.node('mouthOpen', 'head', (0, hy - .078, .17)); p = on(hd, [(0, hy - .08)])[0]
    mo = lambda t=0: I(.006, ell(p, (.036 - t, .032 - t, .013)), half((0, 1, 0), p[1] + .008 - t))
    M.add('mouthOpen', 'vinyl', org(mo(), '#5a2733', 400, 40)); M.add('mouthOpen', 'gloss', org(I(.004, ell(p + V(0, -.021, .003), (.022, .014, .0125)), ell(p, (.033, .029, .02))), '#F08A8A', 200, 28))
    M.add('mouthOpen', 'vinyl', rbox((.040, .008, .006), .0028, 1, '#ffffff', p + V(0, .002, .0105)))
    M.base, M.hy, M.ym, M.hd, M.K, M.ty = base, hy, ym, hd, K, ty
    # arms
    A = g('arm', .115); sl = g('sleeve', 1.0)
    for s, n in ((1, 'L'), (-1, 'R')):
        x, ya = s * .118 * W, ym - .045; e = V(x, ya - A, 0); w = V(x, ya - 2 * A, 0)
        M.node('arm' + n, 'torso', (x, ya, 0)); M.add('arm' + n, 'soft', org(cap((x, ya, 0), e, .048, .042), top, 420, 40))
        M.node('fore' + n, 'arm' + n, e); c = w * sl + e * (1 - sl) if sl < 1 else w
        if sl < 1: M.add('fore' + n, 'soft', org(cap(e, w, .036, .031), skin, 360, 36), org(U(.01, cap(e, e + (w - e) * sl, .042, .043), tor(e + (w - e) * sl, .038, .012)), top, 420, 40))
        else: M.add('fore' + n, 'soft', org(U(.01, cap(e, w + V(0, .02, 0), .042, .040), tor(w + V(0, .012, 0), .035, .0125)), paint(top, (lambda p, y=w[1]: np.abs(p[:, 1] - y - .03) - .0025, lite(top, -.2), .002)), 520, 44))
        h = w + V(0, -.034, .004); hand = U(.016, ell(h, (.036, .042, .034)), cap(h + V(-s * .016, .008, .02), h + V(-s * .024, -.012, .038), .013), *[cap(h + V(0, -.018, z), h + V(-s * .002, -.042, z * 1.05), .0125) for z in (-.018, 0, .018)])
        M.node('hand' + n, 'fore' + n, w); M.add('hand' + n, 'soft', org(hand, skin, 700, 48))
    return M

def kid():
    M = person('kid', skin='#F9D9BB', top='#F0BC45', pants='#6F87A3', shoe='#5B4E74', hair='#4A3B5E'); hy, ym, ty = M.hy, M.ym, M.ty; H, H2 = '#544470', '#6d5a8e'
    c = (0, hy, 0); face = U(.05, ell((0, hy - .055, .20), (.155, .12, .16)), mir(ell((.1, hy - .01, .19), (.07, .055, .1))))
    B = U(.05, M.base, ell((0, hy + .035, -.02), (.19, .172, .185)))
    sh = cut(.02, off(B, .012), face, half((0, 1, 0), hy - .10), box((0, hy - .12, .15), (.25, .10, .13))); crown = (.12, 1, -.12)
    dirs = [(-1, .02, .55), (-.86, .20, .8), (-.52, .30, 1), (-.16, .27, 1), (.2, .36, 1), (.52, .28, .95), (.86, .22, .8), (1, .04, .55), (1.05, -.36, .22), (-1.05, -.36, .22), (.95, -.5, -.45), (-.95, -.5, -.45), (.4, -.52, -1), (-.4, -.52, -1), (0, -.58, -1)]
    locks = [lock(B, c, crown, d, .052, .013, .004, sag=.012) for d in dirs]
    tuft = [path([(.02, hy + .18, -.02), (.045, hy + .235, -.005), (.085, hy + .262, .015)], [.03, .021, .006]), path([(.01, hy + .18, -.03), (-.01, hy + .235, -.03), (-.05, hy + .258, -.02)], [.028, .018, .006])]
    hair = U(.014, sh, *locks, *tuft)
    def hc(P, N):
        a = np.arctan2(P[:, 0], P[:, 2] + .02); s = .5 + .5 * np.sin(a * 26 + np.sin(P[:, 1] * 30) * 1.2); hl = np.exp(-((P[:, 1] - (hy + .125)) / .03) ** 2)[:, None]
        return hx(H) * (1 - .10 * s[:, None]) + (hx(H2) - hx(H)) * hl * .75
    M.add('head', 'soft', org(hair, hc, 5200, 100))
    M.node('tear', 'head', (-.095, hy - .05, .165)); q = on(M.hd, [(-.088, hy - .055)])[0]; M.add('tear', 'gloss', org(U(.01, ell(q, (.0125, .0135, .008)), cap(q, q + V(0, .026, .0), .007, .002)), '#8FCBF2', 200, 28))
    # shirt details: collar, placket, buttons, pocket
    Y = '#C98F22'; tf = M.torso
    for s in (-1, 1): M.add('torso', 'soft', org(patch(U(.02, tf, cap((0, ym - .05, 0), (0, ym + .02, 0), .062)), lambda p, s=s: np.maximum.reduce([ell((s * .045, ym - .012, .07), (.055, .03, .075), (0, 0, s * 26))(p), -s * p[:, 0] + .004]), .011, .008, .012), '#FFF3D6', 500, 56))
    M.add('torso', 'soft', org(patch(tf, lambda p: np.maximum.reduce([np.abs(p[:, 0]) - .017, -p[:, 2], p[:, 1] - ym + .04, ty - .02 - p[:, 1]]), .0045), lite('#F0BC45', .12), 900, 80))
    for y in (ym - .085, ym - .135, ym - .185): q = on(tf, [(0, y)], .004)[0]; M.add('torso', 'vinyl', rcyl(.0105, .006, .002, 12, Y, q, (90, 0, 0)))
    M.add('torso', 'soft', org(patch(tf, lambda p: np.maximum(box((.064, ym - .16, .11), (.028, .028, .08), .008)(p), -p[:, 2]), .007), '#E5AC31', 420, 60))
    M.nodes[0]['extra'] = dict(h=1.12); return M

def owner():
    M = person('owner', skin='#F0C49A', top='#86B79C', pants='#7F6248', shoe='#6a5444', hair='#8A6242', leg=.47, torso=.32, arm=.14, sleeve=.35, wide=1.04, browhair=1); hy, ym, ty, tf = M.hy, M.ym, M.ty, M.torso; H, H2 = '#96694A', '#b98a63'
    face = U(.05, ell((0, hy - .05, .20), (.162, .13, .16)), mir(ell((.09, hy + .01, .19), (.075, .06, .1))))
    sh = cut(.02, off(M.base, .021), face, half((0, 1, 0), hy - .10), box((0, hy - .12, .16), (.25, .11, .14)))
    c = (0, hy, 0); B = M.base; part = [lock(B, c, (.12, 1, .55), d, .046, .024, .006, sag=.010) for d in ((-.95, .28, .75), (-1.1, .02, .30), (-1, .2, -.4), (-.35, .75, .85), (.95, .28, .75), (1.1, .02, .30), (1, .2, -.4), (.55, .72, .85))] + [lock(B, c, (0, 1, -.1), d, .05, .04, .004) for d in ((.7, -.3, -1), (-.7, -.3, -1), (0, -.35, -1))] + [path([surf(B, c, (s * 1, .05, .36), .008), surf(B, c, (s * 1, -.26, .40), .012), surf(B, c, (s * .98, -.44, .36), .014)], [.02, .014, .005]) for s in (-1, 1)]
    bun = ell((0, hy + .225, -.03), (.078, .068, .076))
    hair = U(.014, sh, *part); 
    def hc(P, N):
        a = np.arctan2(P[:, 0], P[:, 1] - hy); s = .5 + .5 * np.sin(a * 24); hl = np.exp(-((P[:, 1] - (hy + .13)) / .028) ** 2)[:, None]; return hx(H) * (1 - .10 * s[:, None]) + (hx(H2) - hx(H)) * hl * .7
    M.add('head', 'soft', org(hair, hc, 5200, 96)); 
    M.add('head', 'soft', org(lambda p: bun(p) + .0025 * np.sin(np.arctan2(p[:, 0], p[:, 2] + .03) * 9 + p[:, 1] * 70), H, 1400, 56), org(tor((0, hy + .178, -.025), .05, .014), '#6C4CF5', 400, 40))
    # glasses
    for s in (-1, 1):
        c = V(s * .078, hy + .004, .196); ring = [c + V(.047 * math.cos(t), .044 * math.sin(t), -.018 * abs(math.cos(t) * .6 + s * .4) - (.02 if s * math.cos(t) > .5 else 0) * (s * math.cos(t) - .5)) for t in np.linspace(0, 2 * math.pi, 21)[:-1]]
        M.add('head', 'gloss', tube(ring, .0052, 7, '#5C4A7B', raw=True, closed=True), tube([c + V(s * .046, .006, -.018), V(s * .19, hy + .012, .10), V(s * .2, hy + .0, .02)], .0045, 6, '#5C4A7B', 5))
    M.add('head', 'gloss', tube([(-.031, hy + .008, .197), (0, hy + .014, .201), (.031, hy + .008, .197)], .0045, 6, '#5C4A7B', 4))
    # apron
    E = '#FBF3E2'; ap = lambda p: np.maximum.reduce([np.abs(p[:, 0]) - (.075 + .05 * smooth(ym - .10, ym - .15, p[:, 1])), -p[:, 2] + .012, p[:, 1] - (ym - .075), ty - .02 - p[:, 1]])
    M.add('torso', 'soft', org(patch(tf, ap, .012, .008), paint(E, (lambda p: np.abs(p[:, 1] - (ym - .085)) - .003, '#D9C6A4', .002)), 5200, 80))
    M.add('torso', 'soft', org(patch(off(tf, .01), lambda p: np.maximum(box((0, ym - .215, .13), (.052, .040, .09), .012)(p), -p[:, 2]), .009, .008), '#EFE2C8', 900, 70))
    c = on(tf, [(0, ym - .218)], .0205)[0]; M.add('torso', 'vinyl', org(ell(c, (.014, .0115, .004)), '#7E5BFF', 160, 24), *[org(ell(c + V(x, y, 0), (.0058, .007, .0035)), '#7E5BFF', 90, 18) for x, y in ((-.0155, .013), (-.0055, .0195), (.0055, .0195), (.0155, .013))])
    for s in (-1, 1): 
        st = [on(off(tf, .008), [(s * .062, ym - .078)])[0]]; M.add('torso', 'soft', tube([st[0], V(s * .066, ym - .015, .074), V(s * .052, ym + .018, .01), V(s * .03, ym + .01, -.06)], .0085, 7, '#E8D9BB', 6))
    p = on(tf, [(.048, ym - .118)], .013)[0]; M.add('torso', 'vinyl', rbox((.044, .024, .005), .002, 1, '#E8B054', p, (-8, 18, 0)), rbox((.03, .004, .002), .001, 1, '#8a6323', p + V(.001, .002, .0035), (-8, 18, 0)))
    # apron skirt over hips, swings with the hips
    sk = lambda p: np.hypot(p[:, 0] / 1.06, p[:, 2]) - (.128 + .10 * np.clip(M.K + .03 - p[:, 1], 0, .3))
    M.add('hips', 'soft', org(thin(I(.01, lambda p: np.abs(sk(p)) - .006, half((0, 0, -1), -.03), lambda p: np.abs(p[:, 1] - (M.K - .055)) - .085, lambda p: np.abs(p[:, 0]) - .112)), paint(E, (lambda p: np.abs(p[:, 1] - (M.K - .125)) - .003, '#D9C6A4', .002)), 3200, 70))
    M.nodes[0]['extra'] = dict(h=1.34); return M

def customer(v):
    M = Model('cust%d' % v); hy = .925; WH = '#ffffff'
    tops = ('#7E9CC8', '#D98A76', '#8DB48E'); T = tops[v]
    M.node('torso', 'root', (0, .4, 0)); b = U(.06, cap((0, .30, 0), (0, .62, 0), .16, .115), ell((0, .64, 0), (.15, .07, .1)))
    M.add('torso', 'soft', org(I(.01, b, half((0, -1, 0), -.1)), paint(T, *([(lambda p: np.abs(p[:, 1] / .07 - np.round(p[:, 1] / .07)) * .07 - .012, '#F7EFE2', .003)] if v == 0 else [])), 3200, 72), org(U(.01, tor((0, .705, 0), .068, .022)), lite(T, .25), 500, 44))
    if v == 1: M.add('torso', 'vinyl', *[rcyl(.012, .006, .002, 12, '#FFF3D6', on(b, [(0, y)], .001)[0], (90, 0, 0)) for y in (.62, .56, .5)])
    if v == 2: M.add('torso', 'soft', org(tor((0, .70, 0), .088, .03, ry=1.2), '#E7B84B', 700, 50), rbox((.05, .13, .022), .009, 2, '#E7B84B', (.05, .62, .125), (-8, 14, 6)))
    for s, n in ((1, 'L'), (-1, 'R')):
        M.node('arm' + n, 'torso', (s * .145, .63, 0)); M.add('arm' + n, 'soft', org(path([(s * .145, .63, 0), (s * .19, .50, .03), (s * .155, .44, .14)], [.05, .046, .042]), T, 600, 48))
        M.node('paw' + n, 'arm' + n, (s * .15, .43, .15)); M.add('paw' + n, 'soft', org(ell((s * .148, .432, .165), (.045, .042, .045)), WH, 300, 32))
    M.node('head', 'root', (0, .73, 0)); base = U(.07, ell((0, hy, 0), (.215, .19, .18)), mir(ell((.105, hy - .055, .07), (.09, .08, .09)))); mz = ell((0, hy - .055, .165), (.082, .058, .058)); hd = U(.03, base, mz)
    M.node('skin', 'head', (0, hy, 0))
    ears = []
    for s in (-1, 1):
        if v == 0: ears.append(U(.02, ell((s * .155, hy + .16, -.01), (.07, .07, .042))))
        if v == 1: ears.append(U(.02, cap((s * .085, hy + .15, -.01), (s * .125, hy + .37, -.03), .048, .036)))
        if v == 2: sq = lambda f: (lambda p: f(p * V(1, 1, 1.6)) / 1.4); ears.append(sq(cap((s * .125, hy + .12, 0), (s * .165, hy + .255, -.01), .075, .016)))
    M.add('skin', 'soft', org(U(.03, base, *ears, cap((0, .68, 0), (0, .80, 0), .052)), paint(WH, (mir(sph((.142, hy - .05, .135), .034)), '#FFAFA4', .022, .85), bottom=.06, y0=hy - .2, y1=hy), 4600, 84))
    M.add('head', 'soft', org(mz, '#FFF6E8', 900, 48))
    for s in (-1, 1):
        if v == 0: q = ell((s * .155, hy + .165, .035), (.042, .042, .016))
        if v == 1: q = cap((s * .09, hy + .19, .036), (s * .122, hy + .34, .008), .024, .017); q = (lambda f: lambda p: f(p * V(1, 1, 1)))(q)
        if v == 2: q = ell((s * .145, hy + .175, .030), (.033, .046, .014), (0, 0, s * -14))
        M.add('head', 'soft', org(q, '#F7B9B4', 260, 32))
    M.add('head', 'gloss', org(U(.008, ell((0, hy - .025, .222), (.022, .014, .013)), ell((0, hy - .034, .222), (.01, .012, .01))), '#7d4a48', 240, 28))
    for s, n in ((1, 'L'), (-1, 'R')):
        eye(M, 'head', base, s * .088, hy + .022, .025, .032, n)
        M.node('brow' + n, 'head', (s * .088, hy + .08, .16)); M.add('brow' + n, 'vinyl', line(base, [(s * .055, hy + .062), (s * .088, hy + .078), (s * .12, hy + .088)], .007))
    M.node('mouthHappy', 'head', (0, hy - .07, .2)); M.add('mouthHappy', 'vinyl', line(mz, [(-.034, hy - .062), (-.018, hy - .076), (0, hy - .066), (.018, hy - .076), (.034, hy - .062)], .0055))
    M.node('mouthSad', 'head', (0, hy - .08, .2)); M.add('mouthSad', 'vinyl', line(mz, [(-.028, hy - .086), (-.014, hy - .072), (0, hy - .068), (.014, hy - .072), (.028, hy - .086)], .006))
    M.node('mouthOpen', 'head', (0, hy - .08, .2)); p = on(mz, [(0, hy - .078)])[0]; M.add('mouthOpen', 'vinyl', org(ell(p, (.026, .022, .01)), '#5a2733', 300, 34)); M.add('mouthOpen', 'gloss', org(ell(p + V(0, -.01, .003), (.017, .01, .009)), '#F08A8A', 160, 24))
    M.nodes[0]['extra'] = dict(h=1.2); return M

def build():
    out = []
    for f in (kid, owner, lambda: customer(0), lambda: customer(1), lambda: customer(2)):
        m = f(); bake_ao(m, 40, .28, floor=0, strength=.85, limbs=[a + b for a in ('arm', 'fore', 'hand', 'leg', 'shin', 'paw') for b in 'LR'], skip=['mouthSad', 'mouthOpen', 'tear', 'browL', 'browR']); out.append(m)
    return out
if __name__ == '__main__': pack(build(), sys.argv[1])
