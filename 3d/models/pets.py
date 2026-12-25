"""The five sidekicks. Node layout is shared so one rig can animate all of them."""
from tk import *
INK = '#2b2733'; PINK = '#F28B82'; CREAM = '#F8E8D0'
NAVY, SCREAM, RED, GOLD = '#35507E', '#FBF6EA', '#C4524A', '#E0AC48'

def on(field, pts, lift=0.0, z0=.9, d=(0, 0, -1)):
    """drop (x,y) points onto the front of a surface"""
    P = np.array([(x, y, z0) for x, y in pts], float); D = np.asarray(d, float)
    for _ in range(60): P = P + D * np.clip(field(P) - lift, -.05, .05)[:, None]
    return P
def eye(M, head, field, x, y, rx=.034, ry=.043, side='', look=0.0, z0=.9):
    p = on(field, [(x, y)], 0, z0)[0]; n = p.copy(); e = 1e-3
    g = np.array([(field((p + V(*(e if i == j else 0 for j in range(3))))[None])[0] - field(p[None])[0]) / e for i in range(3)]); g /= np.linalg.norm(g)
    ry_ = math.degrees(math.atan2(g[0], g[2])); rx_ = -math.degrees(math.asin(np.clip(g[1], -1, 1)))
    M.__dict__.setdefault('eyes', {})[side] = (p, rx_, ry_); M.hdf = field
    c = p - g * .004; nm = 'eye' + side; M.node(nm, head, c); R = rotm(rx_, ry_)
    M.add(nm, 'gloss', ball((rx, ry, .017), INK, c, (rx_, ry_, 0), 20, 12))
    M.add(nm, 'glow', ball((rx * .34, ry * .32, .006), '#ffffff', c + R @ V(-rx * .32, ry * .36, .0145), (rx_, ry_, 0), 10, 6),
          ball((rx * .17, ry * .16, .004), '#ffffff', c + R @ V(rx * .34, -ry * .34, .0145), (rx_, ry_, 0), 8, 5))
    # closed eyes: a soft curve on the skin. 'lid' sleeps (smile shaped), 'joy' laughs (rainbow shaped)
    q = 1 if x > 0 else -1; w, h = rx * 1.02, ry * .34
    for k, d in (('lid', -1), ('joy', 1)):
        M.node(k + side, head, c); M.add(k + side, 'gloss', line(field, [(x - w, y - d * h * .55), (x - w * .5, y + d * h * .28), (x, y + d * h * .55), (x + w * .5, y + d * h * .28), (x + w, y - d * h * .55)], rx * .19, lift=.002, n=3))
def line(field, pts, r=.0065, color=INK, lift=.001, n=6):
    P = on(field, [tuple(p[:2]) for p in catmull([(*p, 0) for p in pts], n)], lift); return tube(P, [r * .7, r, r, r, r * .7], 7, color, raw=True)
def blush(x, y, z, r=.035): return (mir(sph((x, y, z), r)), PINK, r * .7, .55)
def foot_lines(c, r, col, dx=(-.018, .018)):
    return [tube([(c[0] + d, c[1] + r * .55, c[2] + r * .92), (c[0] + d, c[1] - r * .1, c[2] + r * 1.12)], .0045, 5, col, 3) for d in dx]

def bow_mesh(s=1.0, A='#E08F7A', B='#C96A61'):
    ms = []
    for sg in (-1, 1):
        f = cut(.02, U(.03, ell((sg * .062, 0, 0), (.058, .042, .026)), ell((sg * .092, 0, 0), (.03, .05, .028))), ell((sg * .1, 0, .05), (.03, .02, .03)))
        ms.append(org(f, paint(A, (ell((sg * .105, 0, .03), (.028, .02, .03)), B, .01), (sph((0, 0, 0), .035), B, .02, .6)), 700, 44))
        ms.append(org(cut(.006, box((sg * .04, -.055, -.004), (.018, .042, .008), .007, (0, 0, sg * 24)), box((sg * .062, -.105, 0), (.012, .012, .05), 0, (0, 0, 45))), B, 260, 40))
    ms.append(org(ell((0, 0, .008), (.026, .03, .028)), B, 300, 30)); return join(ms).xf(sc=s)
def cap_mesh(s=1.0):
    dome = org(I(.02, U(.03, ell((0, .035, 0), (.105, .055, .105)), ell((0, .02, 0), (.09, .03, .09))), half((0, -1, 0), .0)), SCREAM, 900, 50)
    pleats = [tube([(math.sin(a) * .03, .088, math.cos(a) * .03), (math.sin(a) * .088, .066, math.cos(a) * .088)], .0025, 4, '#D9D2C2', 4) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]
    brim = org(I(.008, tor((0, .0, 0), .1, .026, ry=1.3), lambda p: np.abs(p[:, 1] - .004) - .024), paint(SCREAM, (lambda p: np.abs(p[:, 1] - .012) - .0045, NAVY, .002)), 1500, 70)
    pom = org(sph((0, .098, 0), .02), RED, 200, 24); rib = [extr([(0, 0), (.02, -.055), (.008, -.05), (0, -.06)], .004, .001, NAVY, (.006, -.005, -.12), (0, 180, 14)), extr([(0, 0), (.016, -.06), (.004, -.054), (-.006, -.062)], .004, .001, NAVY, (-.004, -.005, -.12), (0, 180, -10))]
    return join([dome, brim, pom, *pleats, *rib]).xf(sc=s)
def anchor_pin(p, rot=None, s=1.0):
    return join([rcyl(.026, .008, .003, 20, GOLD, (0, 0, 0), (90, 0, 0)), rcyl(.021, .010, .002, 20, SCREAM, (0, 0, 0), (90, 0, 0)), tube([(0, .012, .011), (0, -.012, .011)], .0024, 5, GOLD, 2), tube([(-.011, -.004, .011), (0, -.013, .011), (.011, -.004, .011)], .0024, 5, GOLD, 5), tube([(-.006, .006, .011), (.006, .006, .011)], .002, 5, GOLD, 2)]).xf(p, rot, s)
def scarf(R, r, s=1.0, a='#D98A76', b='#C96A61', tri=.15, dots=True, col2=None, tilt=0):
    """ring + hanging kerchief around the origin, front = +z"""
    out = [ring(R, r, 1.25, paint(a, (lambda p: np.abs(p[:, 1] + r * .2) - .004, b, .003, .7)), k=16)]
    pts = [(-tri * .82, 0), (tri * .82, 0), (.012, -tri), (-.012, -tri)]
    k = extr(pts, .012, .004, a, (0, 0, 0), bres=2); 
    # drape: bend triangle around the ring front
    v = k.v.copy(); x = v[:, 0]; ang = x / (R + r); rad = R + r * .6 + (-v[:, 1]) * .16 + v[:, 2]; k = Mesh(np.stack([np.sin(ang) * rad, v[:, 1] - r * .2, np.cos(ang) * rad], 1), np.stack([np.sin(ang) * k.n[:, 2] + np.cos(ang) * k.n[:, 0], k.n[:, 1] + .16 * k.n[:, 2], np.cos(ang) * k.n[:, 2] - np.sin(ang) * k.n[:, 0]], 1), k.f, k.c)
    out.append(k)
    if dots:
        for (x, y) in ((0, -.045), (-.045, -.03), (.045, -.03), (-.024, -.075), (.024, -.075)):
            x *= tri / .15; y *= tri / .15; an = x / (R + r); rd = R + r * .6 - y * .16 + .0065; out.append(ball((.0085, .0085, .003), CREAM, (math.sin(an) * rd, y - r * .2, math.cos(an) * rd), (0, math.degrees(an), 0), 10, 5))
    return join(out).xf(sc=s, rot=(tilt, 0, 0))
def kerchief(body, neck, w, h, a='#D98A76', b='#C96A61'):
    """cloth triangle lying on the chest, cut from the body surface itself"""
    yt, yb, zc = neck[1] + .02, neck[1] - h, neck[2]
    reg = lambda p: np.maximum.reduce([(np.abs(p[:, 0]) - w * np.clip((p[:, 1] - yb) / (yt - yb), 0, 1)) * .8, p[:, 1] - yt, yb - p[:, 1], zc - .02 - p[:, 2]])
    dots = [(lambda p, x=x, y=y: np.hypot(p[:, 0] - x * w, p[:, 1] - (yb + y * h)) - .0085, CREAM, .003) for x, y in ((0, .25), (-.28, .55), (.28, .55), (0, .7), (-.6, .85), (.6, .85))]
    return org(patch(body, reg, .015, .01), paint(a, (lambda p: -(reg(p) + .011), b, .003), *dots), 2600, 92)
def necker(R, r, s=1.0, tilt=0):
    o = [ring(R, r, 1.3, paint(NAVY, (lambda p: np.abs(p[:, 1] - r * .5) - .0025, SCREAM, .002)), k=20)]
    z = R + r * .7
    o += [org(sph((0, -.006, z), .02), RED, 200, 24), extr([(-.004, 0), (.012, 0), (.03, -.075), (.012, -.082), (-.002, -.07)], .01, .003, RED, (.004, -.012, z), (-10, 0, 0)), extr([(.004, 0), (-.012, 0), (-.034, -.062), (-.016, -.074), (.002, -.06)], .01, .003, '#B34840', (-.004, -.012, z - .003), (-10, 0, 0))]
    return join(o).xf(sc=s, rot=(tilt, 0, 0))
def shirt(body, z0, z1, t=.013, cut_=None):
    """knit shirt cut from the body surface; stripes are separate raised bands so edges stay crisp"""
    inn = lambda p: -body(p) - .02; ex = [cut_] if cut_ else []
    out = [org(thin(I(.012, off(body, t), lambda p: np.maximum(z0 - p[:, 2], p[:, 2] - z1), inn, *ex)), SCREAM, 3000, 90)]
    n = max(2, int(round((z1 - z0 - .03) / .048)))
    for i in range(n):
        zc = z0 + .03 + (z1 - z0 - .06) * i / (n - 1); out.append(org(thin(I(.004, off(body, t + .0035), lambda p, zc=zc: np.abs(p[:, 2] - zc) - .0105, inn, *ex)), NAVY, 1300, 100))
    return out
def flower(c, s=1.0, mid='#F6C445', n=5):
    return [ball((.0125 * s, .0165 * s, .0055 * s), c, (math.cos(a) * .0165 * s, math.sin(a) * .0165 * s, 0), (0, 0, math.degrees(a) - 90), 8, 6) for a in np.linspace(0, 2 * math.pi, n + 1)[:-1]] + [ball((.0095 * s, .0095 * s, .0075 * s), mid, (0, 0, .003 * s), None, 8, 6)]
def crown_mesh(s=1.0):
    ms = [tube([(math.cos(a) * .1, .004 * math.sin(a * 5), math.sin(a) * .1) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .0075, 6, '#6FA368', raw=True, closed=True)]
    cs = ['#F28B82', '#FFF3E0', '#B79BF2', '#F6C445', '#F7B7C0', '#FFF3E0', '#8FC7E8', '#F28B82', '#B79BF2']
    for i, c in enumerate(cs):
        a = math.degrees(2 * math.pi * i / len(cs)); m = join(flower(c, 1.5 if i % 2 == 0 else 1.2, '#F6C445' if c != '#F6C445' else '#E08A3C')); ms.append(m.xf((0, 0, .012), (-28, 0, 0)).xf((0, .004, .1)).xf(rot=(0, a, 0)))
        l = ball((.008, .018, .003), '#7FB06A', (0, .012, .104), (-30, 0, 35), 7, 5); ms.append(l.xf(rot=(0, a + 20, 0)))
    return join(ms).xf(sc=s)
def party_mesh(s=1.0):
    def c(P, N): q = np.sin(np.arctan2(P[:, 0], P[:, 2]) * 1 + P[:, 1] * 62); return np.where(q[:, None] > .55, hx('#FFF3E0'), np.where(q[:, None] < -.55, hx('#F6C445'), hx('#7E5BFF')))
    cone = lathe([(0, 0), (.078, .0, 'c'), (.08, .006), *[(.078 * (1 - t) + .008 * t, .006 + .165 * t) for t in np.linspace(.03, 1, 26)], (0, .173)], 40, c)
    tuft = [ball(.0125, k, (math.sin(a) * .013, .176 + .008 * (i % 2), math.cos(a) * .013), None, 8, 6) for i, (a, k) in enumerate(zip(np.linspace(0, 2 * math.pi, 7)[:-1], ['#F28B82', '#FFF3E0', '#F6C445', '#8FC7E8', '#F28B82', '#72C69B']))] + [ball(.015, '#F28B82', (0, .19, 0), None, 10, 7)]
    trim = [ball(.0105, '#F28B82' if i % 2 else '#FFF3E0', (math.sin(a) * .079, .005, math.cos(a) * .079), None, 8, 6) for i, a in enumerate(np.linspace(0, 2 * math.pi, 17)[:-1])]
    return join([cone, *tuft, *trim]).xf(sc=s)
def shades(M, head, hd, temple):
    (pl, xl, yl), (pr, xr, yr) = M.eyes['L'], M.eyes['R']; r = min(.056, abs(pl[0]) * .72); ms, gl, ends = [], [], []
    for (p, x, y), s in ((M.eyes['L'], 1), (M.eyes['R'], -1)):
        rot = (x * .5, y * .62, 0); Rm = rotm(*rot); c = p + Rm @ V(s * .004, -.002, .026)
        ms.append(tube([c + Rm @ V(math.cos(a) * r, math.sin(a) * r, 0) for a in np.linspace(0, 2 * math.pi, 29)[:-1]], .0062, 8, '#F28B82', raw=True, closed=True))
        gl.append(lathe([(0, -.002), (r, -.002, 'c'), (r, .001), (r * .6, .005), (0, .0065)], 28, lambda P, N: hx('#3b2a66') * (1 - smooth(-.03, .05, P[:, 1])[:, None]) + hx('#8f6bff') * smooth(-.03, .05, P[:, 1])[:, None], (0, 0, 0), (90, 0, 0)).xf(c, rot))
        gl.append(ball((r * .12, r * .34, .0015), '#ffffff', c + Rm @ V(-r * .42, r * .32, .0065), (x * .5, y * .62, -38), 8, 5))
        ends.append(c + Rm @ V(-s * r, .008, 0)); o = c + Rm @ V(s * r, .01, 0); t = V(*temple) * V(s, 1, 1)
        ms.append(tube([o, on(hd, [(o[0] + s * .004, o[1])], .008, .9)[0] if abs(o[0]) + .004 < temple[0] * .97 else (o + t) / 2 + V(s * .012, 0, .02), t], .0055, 6, '#F28B82', 6))
    m = (ends[0] + ends[1]) / 2 + V(0, .006, .008); ms.append(tube([ends[0], m, ends[1]], .0058, 6, '#F28B82', 6))
    M.node('cos_shades', head, (0, pl[1], pl[2])); M.add('cos_shades', 'vinyl', *ms); M.add('cos_shades', 'gloss', *gl)
def cape(M, bodyf, neck, nR, nr, ntilt, ylow, zback, wing=.0):
    A, B = '#7E5BFF', '#5B3BD8'; f = off(bodyf, .012); inn = lambda p: -bodyf(p) - .004
    hem = lambda p: ylow + .5 * np.maximum(p[:, 2] - (neck[2] - .10), 0) + .010 * np.cos(np.arctan2(p[:, 0], .2) * 14)
    reg = lambda p: np.maximum.reduce([hem(p) - p[:, 1], p[:, 2] - neck[2] + .035, zback - p[:, 2]])
    M.node('cos_cape', 'body', neck)
    M.add('cos_cape', 'soft', org(thin(I(.012, off(f, .010), reg, inn)), paint(A, (lambda p: p[:, 1] - hem(p) - .024, '#F6C445', .003), (lambda p: np.abs(p[:, 1] - hem(p) - .032) - .003, B, .002)), 5200, 100))
    M.add('cos_cape', 'soft', ring(nR + .002, nr * .95, 1.3, A, neck, (ntilt, 0, 0)))
    p = np.asarray(neck) + rotm(ntilt) @ V(0, -.004, nR + nr * .9 + .002); M.add('cos_cape', 'metal', extr([(x * .024, y * .024) for x, y in star(5, 1, .52)], .012, .003, '#F6C445', p, (ntilt * .3, 0, 0), smooth_n=0))
    top = on(f, [(0, neck[2] - .20)], .010, .9) if 0 else None
    q = V(0, 1.2, neck[2] - .17)
    for _ in range(50): q = q - V(0, 1, 0) * float(np.clip(f(q[None])[0] - .0075, -.05, .05))
    M.add('cos_cape', 'vinyl', extr([(x * .052, y * .052) for x, y in star(5, 1, .52)], .008, .003, '#F6C445', q, (-90, 180, 0)))
def pack_mesh(s=1.0):
    ms = [rbox((.15, .115, .13), .035, 3, '#F2A04A', base=True), rbox((.152, .05, .132), .024, 3, '#D97F35', (0, .088, 0)), rbox((.10, .058, .035), .015, 3, '#E08B3C', (0, .044, -.07)), rbox((.018, .03, .012), .004, 2, '#FFF3E0', (0, .072, -.092)),
          tube([(-.025, .112, 0), (-.02, .135, 0), (.02, .135, 0), (.025, .112, 0)], .006, 6, '#8a4f24', 5)]
    ms += [tube([(-.05 + x, .152, z), (.05 + x, .152, z)], .0, 3) for x, z in ()]
    roll = lathe([(0, -.085), (.026, -.085, 'c'), (.03, -.08), (.03, .08), (.026, .085, 'c'), (0, .085)], 18, paint('#72C69B', (lambda p: np.abs(np.abs(p[:, 1]) - .05) - .008, '#FFF3E0', .002)), (0, .143, 0), (0, 0, 90)); return join([*ms, roll]).xf(sc=s)
def backpack(M, bodyf, z, s, strapz):
    q = V(0, 1.2, z)
    for _ in range(50): q = q - V(0, 1, 0) * float(np.clip(bodyf(q[None])[0], -.05, .05))
    M.node('cos_pack', 'body', q); M.add('cos_pack', 'soft', pack_mesh(s).xf(q - V(0, .012, 0)))
    inn = lambda p: -bodyf(p) - .01
    for zz in strapz: M.add('cos_pack', 'soft', org(thin(I(.004, off(bodyf, .008), lambda p, zz=zz: np.abs(p[:, 2] - zz) - .013, inn)), '#8a4f24', 1300, 90))

# ---- outfits earned by playing: medal, chef hat, courier cap, royal crown, little wings
def medal_disc(p, rot=(0, 0, 0), s=1.0):
    disc = [rcyl(.043, .013, .005, 30, '#F6C445', (0, 0, 0), (90, 0, 0)), rcyl(.034, .016, .002, 28, '#FFE08A', (0, 0, 0), (90, 0, 0)), extr([(x * .026, y * .026) for x, y in star(5, 1, .5)], .006, .002, '#E39B22', (0, 0, .010), smooth_n=0)]
    return join(disc).xf(p, rot, s)
def medal_ribbon(R, r): return ring(R, r, 1.5, paint('#6C4CF5', (lambda p: np.abs(p[:, 1]) - r * .42, '#FFF3E0', .002)), k=16)
def strap(a, b): return tube([a, (np.asarray(a) + b) / 2 + V(0, 0, .006), b], .0085, 6, '#6C4CF5', 5)
def medal(M, bodyf, neck, nR, nr, ntilt):
    nk = np.asarray(neck, float); f = nk + rotm(ntilt) @ V(0, -.004, nR + nr * .8); y = f[1] - .085; q = on(bodyf, [(0, y)], .016)[0]; q[2] = max(q[2], f[2] - .012)
    M.node('cos_medal', 'body', neck); M.add('cos_medal', 'soft', medal_ribbon(nR + .002, nr * .95).xf(neck, (ntilt, 0, 0)), *[strap(f + V(sg * .034, -.004, -.004), q + V(sg * .012, .036, .0)) for sg in (-1, 1)]); M.add('cos_medal', 'metal', medal_disc(q))
def chef_mesh(s=1.0):
    band = lathe([(0, 0), (.090, 0, 'c'), (.094, .006), (.094, .060), (.090, .066, 'c'), (0, .066)], 36, paint('#FFFDF6', (lambda p: np.abs(p[:, 1] - .016) - .005, '#F28B82', .002)))
    puffs = [sph((math.cos(a) * .070, .115 + .008 * (i % 2), math.sin(a) * .070), .056) for i, a in enumerate(np.linspace(0, 2 * math.pi, 8)[:-1])]
    return join([band, org(U(.018, sph((0, .13, 0), .082), *puffs), paint('#FFFDF6', bottom=.10, y0=.06, y1=.12), 1900, 60)]).xf(sc=s)
def courier_mesh(s=1.0):
    dome = org(I(.012, ell((0, .012, 0), (.112, .092, .114)), half((0, -1, 0), .0)), paint('#6C4CF5', (lambda p: np.abs(p[:, 1] - .010) - .010, '#4B31C4', .003)), 1300, 60)
    visor = org(cut(.004, I(.006, ell((0, .000, .098), (.098, .030, .092)), lambda p: np.abs(p[:, 1] - .010 + .55 * np.maximum(p[:, 2] - .08, 0) * .6) - .0065), ell((0, 0, 0), (.098, .2, .100))), '#4B31C4', 900, 70)
    wing = [org(U(.004, *[ell((sg * (.022 + i * .007), .052 - i * .010, .098 - i * .001), (.020 - i * .003, .006, .006), (0, 0, sg * 16)) for i in range(3)]), '#FFF3E0', 260, 44) for sg in (-1, 1)]
    return join([dome, visor, *wing, ball(.013, '#FFF3E0', (0, .104, 0), None, 12, 8), ball((.012, .012, .008), '#F6C445', (0, .046, .104), None, 12, 8)]).xf(sc=s)
def royal_mesh(s=1.0):
    n = 40; band = lathe([(.074, 0, 'c'), (.080, 0, 'c'), (.083, .006), (.083, .030), (.079, .036, 'c'), (.073, .036, 'c'), (.073, 0)], n, '#F6C445'); g = [band]; j = []
    for i in range(6):
        a = 2 * math.pi * i / 6; c, d = math.sin(a), math.cos(a); base = extr([(-.040, 0), (.040, 0), (.026, .018), (0, .062), (-.026, .018)], .008, .003, '#F6C445', (0, .030, .078)).xf(rot=(0, math.degrees(a), 0)); g.append(base); g.append(ball(.0105, '#FFE08A', (c * .078, .096, d * .078), None, 12, 8)); j.append(ball((.011, .011, .007), ['#F2685C', '#6C4CF5', '#4FA5A2'][i % 3], (c * .083, .019, d * .083), (0, math.degrees(a), 0), 12, 8))
    return join(g).xf(sc=s), join(j).xf(sc=s)
def wings_mesh(s=1.0):
    out = []; F = (((.085, .125), (.200, .200), .034), ((.070, .100), (.215, .138), .034), ((.050, .070), (.198, .078), .032), ((.030, .040), (.155, .028), .029))
    for sg in (-1, 1):
        two = lambda p, fs=[cap((0, .004, 0), (.09, .13, 0), .030), *[cap((*a, 0), (*b, 0), r) for a, b, r in F]], sg=sg: U(.006, *fs)(np.stack([p[:, 0] * sg, p[:, 1], p[:, 2] * 0], 1))
        lay = [(lambda p, a=a, b=b, r=r, sg=sg: cap((*(np.asarray(a) * .7), 0), (*(np.asarray(b) * .62), 0), r * .62)(np.stack([p[:, 0] * sg, p[:, 1], p[:, 2] * 0], 1))) for a, b, r in F]
        w = join([org(I(.010, two, lambda p: np.abs(p[:, 2]) - .012), paint('#FFFDF6', (lambda p, sg=sg: .150 - np.hypot(p[:, 0], p[:, 1] - .03) + .012 * np.cos(np.arctan2(p[:, 1], p[:, 0] * sg) * 9), '#D5C6FF', .02)), 1500, 90),
                  org(I(.006, U(.004, *lay), lambda p: np.abs(p[:, 2]) - .0185), '#EFE8FF', 900, 80)])
        out.append(w.xf((sg * .012, 0, 0), (-16, sg * 24, 0)))
    return join([*out, rbox((.060, .022, .045), .010, 2, '#FFE08A', (0, .006, 0))]).xf(sc=s)
def earned(M, head, bodyf, neck, nR, nr, ntilt, cap_, caps, caprot, packz, packs):
    medal(M, bodyf, neck, nR, nr, ntilt); c = np.asarray(cap_, float)
    M.node('cos_chef', head, cap_); M.add('cos_chef', 'soft', chef_mesh(caps * .96).xf(c - V(0, .014, 0), caprot))
    M.node('cos_courier', head, cap_); M.add('cos_courier', 'soft', courier_mesh(caps).xf(c - V(0, .014, 0), (caprot[0] + 3, 0, caprot[2] * .5)))
    a, b = royal_mesh(caps); M.node('cos_royal', head, cap_); M.add('cos_royal', 'metal', a.xf(c - V(0, .010, 0), caprot)); M.add('cos_royal', 'gloss', b.xf(c - V(0, .010, 0), caprot))
    q = V(0, 1.2, packz)
    for _ in range(50): q = q - V(0, 1, 0) * float(np.clip(bodyf(q[None])[0], -.05, .05))
    M.node('cos_wings', 'body', q); M.add('cos_wings', 'soft', wings_mesh(packs * (1.35 if M.name != 'turtle' else 1.0)).xf(q - V(0, .008, 0)))
def cosmetics(M, head, bodyf, neck, nR, nr, ntilt, bow, bows, bowrot, cap_, caps, caprot, sh0, sh1, pin, pinrot, tri=.15, temple=(.165, .66, .1), capey=.3, packz=-.06, packs=1.0, crown=None):
    M.node('cos_bow', head, bow); M.add('cos_bow', 'soft', bow_mesh(bows).xf(bow, bowrot))
    M.node('cos_cap', head, cap_); M.add('cos_cap', 'soft', cap_mesh(caps).xf(cap_, caprot))
    M.node('cos_bandana', 'body', neck); M.add('cos_bandana', 'soft', ring(nR, nr, 1.25, '#D98A76', neck, (ntilt, 0, 0)), kerchief(bodyf, neck, tri * 1.0, tri * 1.12))
    M.node('cos_necker', 'body', neck); M.add('cos_necker', 'soft', necker(nR, nr).xf(neck, (ntilt, 0, 0)))
    M.node('cos_shirt', 'body', neck); M.add('cos_shirt', 'soft', shirt(bodyf, sh0, sh1)); M.add('cos_shirt', 'metal', anchor_pin(pin, pinrot))
    M.node('cos_flowers', head, cap_); M.add('cos_flowers', 'soft', crown_mesh(crown or caps * 1.12).xf(np.asarray(cap_) + V(0, .004, 0), caprot))
    M.node('cos_party', head, cap_); M.add('cos_party', 'soft', party_mesh(caps * .95).xf(np.asarray(cap_) - V(0, .012, 0), (caprot[0], 0, caprot[2] * .6)))
    shades(M, head, M.hdf, temple); cape(M, bodyf, neck, nR, nr, ntilt, capey, -.40); backpack(M, bodyf, packz, packs, (packz + .05, packz - .05)); earned(M, head, bodyf, neck, nR, nr, ntilt, cap_, caps, caprot, packz, packs)
def collar(M, neck, R, r, tilt, color, tag='bone'):
    M.node('collar', 'body', neck); M.add('collar', 'vinyl', ring(R + .003, r, 1.6, color, neck, (tilt, 0, 0)))
    Rm = rotm(tilt); p = np.asarray(neck) + Rm @ V(0, -.022, R + r + .004)
    if tag == 'bell': M.add('collar', 'metal', org(cut(.004, sph((0, 0, 0), .022), box((0, -.012, 0), (.03, .0025, .03)), sph((0, -.014, .018), .005)), GOLD, 700, 40).xf(p))
    else: M.add('collar', 'metal', rcyl(.021, .007, .003, 20, GOLD, p, (90 + tilt * .4, 0, 0)), extr([(x * .011, y * .011) for x, y in heart()], .003, .0008, '#B8862F', p + V(0, 0, .0075), (tilt * .4, 0, 0)))

def legs(M, xs, zf, zb, top, r, color, sock, foot, line_c, fz=.03, fr=(.066, .05, .082), y=.045, hip=.075, xb=None, pad='#F2A79B'):
    xb = xb or xs
    for nm, sx, z, X in (('legFL', 1, zf, xs), ('legFR', -1, zf, xs), ('legBL', 1, zb, xb), ('legBR', -1, zb, xb)):
        x = sx * X; f = U(.045, cap((x, top, z), (x, .06, z), r * 1.02, r * .9), ell((x, y, z + fz), fr), *([ell((x * .92, top + .01, z), (r * 1.25, hip, r * 1.6))] if nm[3] == 'B' else []))
        f = I(.02, f, half((0, -1, 0), 0)); M.node(nm, 'root', (x, top, z))
        ft = on(f, [(x - .02, y + .012), (x - .02, y - .022), (x + .02, y + .012), (x + .02, y - .022)], .001)
        M.add(nm, 'soft', org(f, paint(color, (lambda p, s=sock: p[:, 1] - s, foot, .012)), 1100, 56), tube(ft[:2], .0045, 5, line_c, raw=True), tube(ft[2:], .0045, 5, line_c, raw=True))
        k = fr[0] / .066; cz = z + fz  # toe beans
        M.add(nm, 'vinyl', ball((.026 * k, .005, .021 * k), pad, (x, .002, cz - .012 * k), None, 14, 8), *[ball((.0115 * k, .0045, .013 * k), pad, (x + d * k, .002, cz + q * k), None, 10, 6) for d, q in ((-.030, .022), (0, .034), (.030, .022))])

def rival(): return dog('rival', '#8E97B4', '#4A4F6B', '#F3F0F2', '#5B3a4a', '#E4574F')
def dog(name='dog', C='#E3A355', D='#A9693C', W='#FBEBD2', brow='#7A4A28', band='#6C4CF5'):
    M = Model(name)
    body = U(.09, ell((0, .30, -.05), (.158, .15, .2)), ell((0, .345, .1), (.15, .165, .14)), ell((0, .43, .12), (.1, .1, .1)))
    M.node('body', 'root', (0, .29, -.1))
    M.add('body', 'soft', org(body, paint(C, (ell((0, .30, .26), (.1, .16, .12)), W, .02), (ell((0, .5, -.12), (.12, .1, .17)), D, .05, .55), bottom=.12, y0=.12, y1=.35), 3200, 76))
    legs(M, .098, .125, -.15, .24, .057, C, .075, W, '#CDA67A')
    M.node('tail', 'root', (0, .37, -.225)); t = path(catmull([(0, .36, -.2), (0, .42, -.29), (0, .52, -.315), (0, .585, -.27)], 6), list(np.interp(np.linspace(0, 1, 19), [0, .5, 1], [.04, .042, .026])))
    M.add('tail', 'soft', org(t, paint(C, (sph((0, .6, -.26), .062), W, .014)), 900, 56))
    hp = (0, .46, .12); M.node('head', 'root', hp); hc = V(0, .635, .17)
    skull = U(.07, ell(hc, (.222, .192, .19)), mir(ell((.12, .575, .24), (.09, .08, .08))))
    muz = U(.03, mir(ell((.043, .572, .36), (.064, .05, .058))), ell((0, .592, .35), (.055, .045, .062)), ell((0, .54, .34), (.05, .035, .05)))
    head = U(.035, skull, muz)
    M.add('head', 'soft', org(head, paint(C, (mir(ell((.105, .70, .3), (.082, .1, .13), (0, 0, -14))), D, .014, .0), (ell((.1, .70, .3), (.078, .095, .14), (0, 0, -14)), D, .008), (ell((0, .75, .3), (.03, .14, .14)), W, .012), (ell((0, .57, .36), (.118, .074, .1)), W, .012), blush(.165, .585, .30, .03), top=.06, y0=.6, y1=.84), 5200, 92))
    M.add('head', 'gloss', org(U(.02, ell((0, .625, .412), (.036, .024, .024)), ell((0, .608, .412), (.018, .018, .018))), INK, 420, 36))
    M.add('head', 'vinyl', line(muz, [(0, .598), (0, .572)], .0055), line(muz, [(-.052, .575), (-.03, .556), (0, .570), (.03, .556), (.052, .575)], .0058))
    M.node('tongue', 'head', (0, .556, .39)); M.add('tongue', 'gloss', org(U(.01, ell((0, .538, .398), (.021, .03, .011), (-14, 0, 0))), paint('#F08A8A', (lambda p: np.abs(p[:, 0]) - .002, '#D96C70', .002)), 260, 30))
    for s, n in ((1, 'L'), (-1, 'R')):
        eye(M, 'head', head, s * .088, .672, .031, .039, n)
        M.add('head', 'soft', org(ell(on(head, [(s * .085, .742)], .002)[0], (.024, .009, .008), (-20, s * 20, s * -14)), W if s < 0 else brow, 120, 20))
        e = U(.03, ell((s * .212, .665, .135), (.034, .105, .07), (0, 0, s * 13)), ell((s * .175, .76, .13), (.05, .035, .055)))
        M.node('ear' + n, 'head', (s * .165, .775, .13)); M.add('ear' + n, 'soft', org(e, paint(D, (ell((s * .19, .64, .17), (.02, .06, .04)), lite(D, .14), .02), bottom=.12, y0=.55, y1=.7), 900, 50))
    nk = (0, .447, .115); collar(M, nk, .128, .013, 18, band)
    if name == 'dog': cosmetics(M, 'head', body, nk, .13, .02, 18, (.155, .81, .20), .95, (-18, 25, -28), (0, .822, .15), 1.12, (-8, 0, -9), -.155, .085, (.162, .345, -.01), (0, 84, 0), temple=(.222, .69, .10), capey=.285, packz=-.075)
    M.nodes[0]['extra'] = dict(h=.84, seat=.24); return M

def cat():
    M = Model('cat'); C, D, W = '#A39BC2', '#756C9B', '#F1ECF6'
    body = U(.08, ell((0, .275, -.05), (.132, .128, .19)), ell((0, .325, .09), (.122, .14, .115)), ell((0, .41, .1), (.08, .09, .08)))
    M.node('body', 'root', (0, .27, -.1)); st = [(lambda p, z=z: np.maximum(np.abs(p[:, 2] - z - .25 * np.abs(p[:, 0])) - .015, .33 - p[:, 1]), D, .008, .9) for z in (-.17, -.105, -.04)]
    M.add('body', 'soft', org(body, paint(C, (ell((0, .29, .23), (.085, .15, .11)), W, .018), *st, bottom=.1, y0=.12, y1=.32), 3600, 84))
    legs(M, .078, .11, -.145, .22, .046, C, .062, W, '#C5BCD6', .024, (.054, .042, .066), .038, .066)
    M.node('tail', 'root', (0, .32, -.215)); cp = catmull([(0, .32, -.19), (.0, .335, -.29), (.02, .42, -.35), (.045, .54, -.335), (.045, .62, -.27), (.02, .655, -.21)], 6)
    M.add('tail', 'soft', org(path(cp, list(np.interp(np.linspace(0, 1, len(cp)), [0, .8, 1], [.031, .035, .028]))), paint(C, *[(sph(cp[i], .03), D, .006, .9) for i in (12, 18)], (sph(cp[-1], .066), D, .01)), 1300, 80))
    M.node('head', 'root', (0, .43, .1)); head = U(.06, ell((0, .59, .15), (.205, .168, .165)), mir(ell((.095, .545, .22), (.085, .07, .07))))
    muz = U(.02, mir(ell((.028, .543, .30), (.042, .033, .033))), ell((0, .522, .285), (.03, .024, .028))); hd = U(.018, head, muz)
    M.add('head', 'soft', org(hd, paint(C, *[(ell((x, .725, .26), (.013, .055, .16), (0, 0, -x * 260)), D, .006) for x in (-.05, 0, .05)], *[(mir(ell((.195, y, .17), (.05, .011, .05), (0, 0, a))), D, .005, .9) for y, a in ((.59, 12), (.555, -6))], (ell((0, .54, .32), (.082, .05, .07)), W, .01), blush(.135, .545, .27, .028), top=.05, y0=.6, y1=.78), 5000, 96))
    M.add('head', 'gloss', org(U(.008, ell((0, .567, .331), (.018, .010, .011)), ell((0, .559, .331), (.008, .009, .009))), '#E07C82', 260, 30))
    M.add('head', 'vinyl', line(hd, [(0, .556), (0, .545)], .0045), line(hd, [(-.036, .546), (-.02, .532), (0, .543), (.02, .532), (.036, .546)], .0048))
    for s, n in ((1, 'L'), (-1, 'R')):
        eye(M, 'head', hd, s * .085, .612, .030, .039, n)
        for y, dy in ((.553, .012), (.535, -.004), (.518, -.02)): 
            a = on(hd, [(s * .062, y)])[0]; M.add('head', 'vinyl', tube([a, a + V(s * .07, dy * .6, .012), a + V(s * .135, dy * 1.4, -.012)], [.0026, .0022, .001], 5, '#5c5474', 5))
        tip, b = V(s * .15, .845, .115), V(s * .125, .70, .13); sq = lambda f: (lambda p: f((p - V(0, 0, .125)) * V(1, 1, 1.75) + V(0, 0, .125)) / 1.5)
        e = sq(U(.02, cap(b, tip, .074, .014), cap(b + V(-s * .035, 0, 0), tip, .045, .014))); inner = sq(cap(b + V(0, .01, 0), tip - V(0, .028, 0), .046, .006))
        M.node('ear' + n, 'head', (s * .125, .715, .125)); M.add('ear' + n, 'soft', org(e, C, 800, 50), org(I(.006, off(e, .0025), lambda p, f=inner: f(p * V(1, 1, 0) + V(0, 0, .125)), half((0, 0, -1), -.14)), '#F4C4C4', 420, 50))
    M.node('tongue', 'head', (0, .53, .31))
    nk = (0, .415, .10); collar(M, nk, .106, .011, 16, '#E8606A', 'bell')
    cosmetics(M, 'head', body, nk, .108, .017, 16, (.0, .762, .2), .8, (-28, 0, 0), (0, .752, .13), .82, (-6, 0, -8), -.15, .075, (.134, .32, -.01), (0, 84, 0), .13, temple=(.168, .62, .11), capey=.265, packz=-.075, packs=.88)
    M.nodes[0]['extra'] = dict(h=.84, seat=.22); return M

def turtle():
    M = Model('turtle'); C, D, L = '#8DBE9F', '#4E7F68', '#B4D9C6'
    M.node('body', 'root', (0, .2, -.03)); c0, r0 = V(0, .20, -.04), V(.235, .235, .27)
    pts = [(0, 1, 0)] + [(math.sin(a) * .62, .74, math.cos(a) * .62) for a in np.radians([0, 60, 120, 180, 240, 300])] + [(math.sin(a) * .97, .24, math.cos(a) * .97) for a in np.radians(np.arange(15, 375, 30))]
    PT = np.array(pts); PT /= np.linalg.norm(PT, axis=1)[:, None]
    def cells(p):
        q = (p - c0) / r0; q = q / (np.linalg.norm(q, axis=1)[:, None] + 1e-9); a = np.arccos(np.clip(q @ PT.T, -1, 1)); s = np.sort(a, axis=1); return (s[:, 1] - s[:, 0]) / 2, s[:, 0]
    e0 = ell(c0, r0); shell = I(.02, lambda p: e0(p) - .008 * smooth(0, .07, cells(p)[0]), half((0, -1, 0), -.185))
    def shc(P, N):
        g, d = cells(P); a = smooth(.02, .055, g)[:, None]; ring = (smooth(.10, .13, d) * (1 - smooth(.2, .23, d)))[:, None]; inner = (1 - smooth(.06, .1, d))[:, None]
        base = hx('#5F9A7E') * (1 - ring * .5) + hx('#7DB595') * ring * .5; base = base * (1 - inner) + hx('#A5D0B0') * inner; return hx('#3F6B57') * (1 - a) + base * a
    M.add('body', 'vinyl', org(shell, shc, 9000, 110))
    M.add('body', 'vinyl', org(tor((0, .195, -.04), 1, .032 / .25, sx=.232, sz=.268, ry=.25) if 0 else (lambda p: np.hypot(np.hypot(p[:, 0] / .232, (p[:, 2] + .04) / .268) * .25 - .25, (p[:, 1] - .195) * .95) - .026), paint('#C9DDB4', (lambda p: np.abs(np.sin(np.arctan2(p[:, 0], p[:, 2] + .04) * 12)) * .05 - .008, '#94B48A', .006, .8)), 2600, 100))
    belly = U(.05, ell((0, .165, -.03), (.2, .065, .235)), ell((0, .2, .12), (.12, .08, .12)))
    M.add('body', 'soft', org(belly, '#F1E6C6', 1200, 60))
    for nm, sx, z in (('legFL', 1, .13), ('legFR', -1, .13), ('legBL', 1, -.19), ('legBR', -1, -.19)):
        x = sx * .16; f = I(.015, U(.03, cap((x * .9, .16, z), (x, .06, z + .01), .062, .062), ell((x * 1.02, .04, z + .025), (.066, .042, .072))), half((0, -1, 0), 0)); M.node(nm, 'root', (x * .9, .16, z))
        M.add(nm, 'soft', org(f, paint(L, *[(sph((x + a, b, z + .062), .012), C, .005, .8) for a, b in ((-.02, .1), (.022, .115), (0, .145))], bottom=.1, y0=0, y1=.1), 800, 50))
        tp = on(f, [(x * 1.02 + d, .022) for d in (-.032, 0, .032)]); M.add(nm, 'vinyl', *[ball((.0115, .011, .014), '#F7EFD8', q, None, 8, 6) for q in tp])
    M.node('tail', 'root', (0, .16, -.28)); M.add('tail', 'soft', org(cap((0, .165, -.26), (0, .13, -.36), .036, .010), L, 260, 36))
    M.node('neck', 'root', (0, .22, .18)); M.node('head', 'neck', (0, .29, .25))
    M.add('neck', 'soft', org(path([(0, .2, .14), (0, .26, .23), (0, .33, .27)], [.075, .068, .066]), L, 700, 44))
    hd = U(.05, ell((0, .415, .295), (.152, .135, .14)), mir(ell((.075, .375, .34), (.07, .058, .062))), ell((0, .375, .37), (.075, .05, .07)))
    M.add('head', 'soft', org(hd, paint(L, *[(sph(on(hd, [(x, y)])[0], r), C, .006, .85) for x, y, r in ((0, .515, .024), (.052, .5, .016), (-.052, .5, .016), (.022, .475, .011), (-.026, .478, .010))], (ell((0, .34, .40), (.09, .04, .08)), '#D9EEDD', .02), blush(.108, .378, .38, .025), top=.08, y0=.4, y1=.55), 3600, 84))
    M.add('head', 'vinyl', line(hd, [(-.055, .372), (-.03, .355), (0, .35), (.03, .355), (.055, .372)], .0055), *[ball((.0045, .004, .003), '#4d7c67', q) for q in on(hd, [(-.013, .398), (.013, .398)], .001)])
    for s, n in ((1, 'L'), (-1, 'R')): eye(M, 'head', hd, s * .068, .43, .027, .034, n)
    M.node('tongue', 'head', (0, .36, .42))
    nk = (0, .283, .235)
    M.node('cos_bow', 'head', (.0, .55, .3)); M.add('cos_bow', 'soft', bow_mesh(.72).xf((.03, .553, .30), (-12, 0, -8)))
    M.node('cos_cap', 'head', (0, .54, .28)); M.add('cos_cap', 'soft', cap_mesh(.78).xf((0, .528, .275), (-8, 0, -8)))
    M.node('cos_bandana', 'neck', nk); M.add('cos_bandana', 'soft', scarf(.082, .018, tri=.1).xf(nk, (38, 0, 0)))
    M.node('cos_necker', 'neck', nk); M.add('cos_necker', 'soft', necker(.082, .018, 1).xf(nk, (30, 0, 0)))
    M.node('cos_shirt', 'body', nk); sb = lambda p: e0(p) - .010; fl = half((0, -1, 0), -.215); M.add('cos_shirt', 'soft', shirt(sb, -.155, .06, .012, fl))
    M.add('cos_shirt', 'metal', anchor_pin((.207, .37, -.05), (-38, 86, 0)))
    ca, cr = V(0, .528, .275), (-8, 0, -8)
    M.node('cos_flowers', 'head', ca); M.add('cos_flowers', 'soft', crown_mesh(.92).xf(ca, cr)); M.node('cos_party', 'head', ca); M.add('cos_party', 'soft', party_mesh(.8).xf(ca - V(0, .012, 0), (-8, 0, -5)))
    shades(M, 'head', hd, (.152, .44, .27)); cape(M, lambda p: np.maximum(sb(p), .2 - p[:, 1]), nk, .080, .016, 34, .30, -.40); backpack(M, lambda p: np.maximum(sb(p), .185 - p[:, 1]), -.05, 1.0, (-.0, -.1)); earned(M, 'head', lambda p: np.maximum(sb(p), .2 - p[:, 1]), nk, .080, .016, 34, tuple(ca), .82, cr, -.05, 1.0)
    M.nodes[M.ix['cos_medal']]['parent'] = 'neck'
    M.nodes[0]['extra'] = dict(h=.55, seat=.16); return M

def snake():
    M = Model('snake'); C, D, W = '#4FA5A2', '#2F7476', '#D6F0E6'
    M.node('body', 'root', (0, 0, 0)); M.node('head', 'root', (0, 0, 0))   # head modelled around the origin, looking +z, neck joins at (0,-.02,-.08)
    hd = U(.06, ell((0, .02, .02), (.142, .108, .14)), ell((0, -.005, .10), (.112, .072, .085)), mir(ell((.075, .075, .05), (.052, .046, .05))), cap((0, -.02, -.02), (0, -.04, -.11), .082, .076))
    M.add('head', 'vinyl', org(hd, paint(C, (ell((0, -.075, .1), (.15, .06, .17)), W, .012), (ell((0, .14, -.03), (.05, .07, .07)), D, .012, .85), *[(mir(ell((.055, .10, -.06), (.017, .05, .045))), D, .008, .8)], blush(.105, .0, .115, .028), top=.08, y0=0, y1=.13), 4200, 88))
    M.add('head', 'gloss', line(hd, [(-.103, .0), (-.085, -.022), (-.045, -.036), (0, -.04), (.045, -.036), (.085, -.022), (.103, .0)], .0055))
    M.add('head', 'vinyl', *[ball((.006, .005, .003), '#2a5b5e', q) for q in on(hd, [(-.02, .022), (.02, .022)], .0005)])
    for s, n in ((1, 'L'), (-1, 'R')): eye(M, 'head', hd, s * .072, .066, .030, .038, n)
    M.node('tongue', 'head', (0, -.038, .16)); M.add('tongue', 'gloss', tube([(0, -.038, .15), (0, -.044, .21)], .0065, 6, '#E9707A', 3), tube([(0, -.044, .205), (.014, -.05, .238)], [.006, .003], 5, '#E9707A', 3), tube([(0, -.044, .205), (-.014, -.05, .238)], [.006, .003], 5, '#E9707A', 3))
    M.node('cos_bow', 'head', (0, .12, .02)); M.add('cos_bow', 'soft', bow_mesh(.8).xf((0, .135, .02), (-10, 0, 0)))
    M.node('cos_cap', 'head', (0, .11, 0)); M.add('cos_cap', 'soft', cap_mesh(.82).xf((0, .112, -.01), (-6, 0, -8)))
    # ring cosmetics are modelled around the y axis; the rig threads them on the neck
    M.node('cos_bandana', 'body', (0, 0, 0)); M.add('cos_bandana', 'soft', scarf(.086, .017, tri=.12))
    M.node('cos_necker', 'body', (0, 0, 0)); M.add('cos_necker', 'soft', necker(.086, .017))
    ca, cr = V(0, .112, -.01), (-6, 0, -8); M.node('cos_flowers', 'head', ca); M.add('cos_flowers', 'soft', crown_mesh(.98).xf(ca, cr)); M.node('cos_party', 'head', ca); M.add('cos_party', 'soft', party_mesh(.85).xf(ca - V(0, .01, 0), (-6, 0, -5)))
    shades(M, 'head', hd, (.140, .062, -.0))
    M.node('cos_cape', 'body', (0, 0, 0)); M.add('cos_cape', 'soft', ring(.086, .015, 1.3, '#7E5BFF')); M.add('cos_cape', 'metal', extr([(x * .024, y * .024) for x, y in star(5, 1, .52)], .012, .003, '#F6C445', (0, -.002, .104)))
    def cl(p):
        a = np.arctan2(p[:, 0], -p[:, 2]); t = np.clip(-p[:, 1] / .34, 0, 1); R = .094 + .07 * t + .008 * np.cos(a * 9) * t; return np.maximum.reduce([np.abs(np.hypot(p[:, 0], p[:, 2]) - R) - .006, np.abs(a) * R - (.095 + .07 * t), p[:, 1], -p[:, 1] - .235 + .02 * np.cos(a * 9)])
    M.add('cos_cape', 'soft', org(thin(lambda p: cl(p) - .003), paint('#7E5BFF', (lambda p: p[:, 1] + .205, '#F6C445', .003)), 3000, 90, ((-.24, -.34, -.24), (.24, .03, .24))), extr([(x * .05, y * .05) for x, y in star(5, 1, .52)], .008, .003, '#F6C445', (0, -.115, -.132), (12, 180, 0)))
    M.node('cos_pack', 'body', (0, 0, 0)); M.add('cos_pack', 'soft', pack_mesh(.8).xf((0, -.06, -.078), (-90, 0, 0)).xf(rot=(0, 0, 0)), *[lathe([(.086, -.012, 'c'), (.0895, -.012), (.0895, .012, 'c'), (.086, .012)], 24, '#8a4f24', (0, y, 0)) for y in (.0, -.10)])
    M.node('cos_medal', 'body', (0, 0, 0)); M.add('cos_medal', 'soft', medal_ribbon(.087, .015), *[strap((sg * .034, -.004, .100), (sg * .012, -.052, .112)) for sg in (-1, 1)]); M.add('cos_medal', 'metal', medal_disc((0, -.086, .120), (-34, 0, 0), .95))
    M.node('cos_chef', 'head', ca); M.add('cos_chef', 'soft', chef_mesh(.80).xf(ca - V(0, .014, 0), (-6, 0, -8))); M.node('cos_courier', 'head', ca); M.add('cos_courier', 'soft', courier_mesh(.86).xf(ca - V(0, .016, 0), (-3, 0, -4)))
    ra, rb_ = royal_mesh(.86); M.node('cos_royal', 'head', ca); M.add('cos_royal', 'metal', ra.xf(ca - V(0, .010, 0), (-6, 0, -8))); M.add('cos_royal', 'gloss', rb_.xf(ca - V(0, .010, 0), (-6, 0, -8)))
    M.node('cos_wings', 'body', (0, 0, 0)); M.add('cos_wings', 'soft', wings_mesh(1.05).xf((0, -.035, -.086), (-12, 0, 0)))
    M.node('cos_shirt', 'body', (0, 0, 0)); tb = lambda p: np.hypot(p[:, 0], p[:, 2]) - .093
    M.add('cos_shirt', 'soft', lathe([(.076, -.074), (.088, -.074, 'c'), (.0915, -.068), (.0925, 0), (.0915, .068), (.088, .074, 'c'), (.076, .074)], 28, SCREAM), *[lathe([(.09, y - .010, 'c'), (.0948, y - .008), (.0948, y + .008, 'c'), (.09, y + .010)], 28, NAVY) for y in (-.045, 0, .045)]); M.add('cos_shirt', 'metal', anchor_pin((.0, 0, .096), None, .9))
    M.nodes[0]['extra'] = dict(h=.75, seat=0); return M

def capybara():
    M = Model('capybara'); C, D, W = '#C08E5C', '#7E5434', '#D9B180'
    body = U(.1, ell((0, .34, -.10), (.205, .19, .27)), ell((0, .37, .08), (.18, .175, .19)), ell((0, .47, .16), (.12, .12, .12)))
    M.node('body', 'root', (0, .33, -.12))
    M.add('body', 'soft', org(body, paint(C, (ell((0, .2, 0), (.17, .09, .33)), W, .05, .8), (ell((0, .56, -.12), (.13, .09, .27)), D, .07, .4), bottom=.08, y0=.15, y1=.35), 3400, 76))
    legs(M, .125, .13, -.225, .24, .06, C, .07, D, '#5b3b22', .026, (.066, .046, .076), .042, .1, pad='#A9745A')
    M.node('tail', 'root', (0, .36, -.36)); M.add('tail', 'soft', org(ell((0, .36, -.37), (.03, .028, .026)), D, 200, 26))
    M.node('head', 'root', (0, .47, .16))
    sn = box((0, .575, .40), (.108, .088, .10), .078); hd = U(.07, ell((0, .625, .235), (.158, .145, .165)), sn, mir(ell((.085, .56, .28), (.075, .075, .1))))
    M.add('head', 'soft', org(hd, paint(C, (ell((0, .60, .51), (.105, .065, .065)), D, .03, .85), (ell((0, .50, .42), (.09, .04, .11)), W, .025), blush(.135, .565, .33, .032), top=.05, y0=.6, y1=.78), 4800, 90))
    M.add('head', 'gloss', *[ball((.0125, .017, .007), INK, q, (0, s * 14, s * 18), 12, 7) for s, q in zip((-1, 1), on(hd, [(-.036, .625), (.036, .625)], -.001))])
    M.add('head', 'vinyl', line(hd, [(0, .6), (0, .556)], .0048), line(hd, [(-.05, .55), (-.026, .538), (0, .552), (.026, .538), (.05, .55)], .0055))
    for s, n in ((1, 'L'), (-1, 'R')):
        eye(M, 'head', hd, s * .107, .672, .024, .029, n)
        p = on(hd, [(s * .107, .672)])[0]; M.add('head', 'soft', org(cut(.004, ell(p + V(s * .001, .014, -.004), (.031, .022, .018), (0, s * 35, 0)), box(p + V(0, -.02, 0), (.05, .024, .06))), '#A87849', 260, 34))
        e = cut(.01, ell((s * .118, .772, .17), (.036, .042, .024), (0, s * 28, -s * 16)), ell((s * .122, .775, .2), (.02, .025, .018), (0, s * 28, -s * 16)))
        M.node('ear' + n, 'head', (s * .11, .745, .17)); M.add('ear' + n, 'soft', org(e, paint(D, (sph((s * .122, .775, .19), .02), '#D79C86', .008)), 420, 40))
    M.node('tongue', 'head', (0, .54, .49))
    M.node('orange', 'head', (0, .765, .235)); O = (0, .825, .235)
    def pith(P, N): 
        n = np.sin(P[:, 0] * 400) * np.sin(P[:, 1] * 400 + 1) * np.sin(P[:, 2] * 400 + 2); return np.tile(hx('#F39A34'), (len(P), 1)) * (1 + .05 * n[:, None]) + smooth(.05, .07, P[:, 1] - .825)[:, None] * .04
    M.add('orange', 'vinyl', org(lambda p: ell(O, (.068, .063, .068))(p) + .006 * np.exp(-((p[:, 0] ** 2 + (p[:, 2] - .235) ** 2) / .0004)), pith, 1500, 60), rcyl(.007, .018, .002, 8, '#6B8B4E', (0, .876, .235)))
    lf = lambda p: np.maximum(ell((.036, .894, .235), (.036, .004, .018), (0, 20, 16))(p), -1); M.add('orange', 'soft', org(ell((.036, .894, .240), (.038, .0055, .019), (0, 15, 14)), paint('#7FB06A', (lambda p: np.abs(p[:, 2] - .240 + .25 * (p[:, 0] - .036)) - .0015, '#5E8E4E', .002)), 300, 50))
    nk = (0, .47, .165); 
    cosmetics(M, 'head', body, nk, .142, .02, 28, (.095, .785, .24), .8, (-14, 20, -24), (0, .765, .215), .98, (-5, 0, -7), -.24, .06, (.208, .40, -.08), (-12, 86, 0), temple=(.155, .70, .16), capey=.32, packz=-.13, packs=1.15)
    M.nodes[0]['extra'] = dict(h=.9, seat=.24); return M

def chibi(M, drop, hs, keep=('legFL','legFR','legBL','legBR')):
    """shorter legs, bigger head"""
    if not drop and hs == 1: return M
    sub = {'head'}
    for n in M.nodes:
        if n['parent'] in sub: sub.add(n['name'])
    H = M.nodes[M.ix['head']]['pivot'].copy()
    for n in M.nodes:
        if n['name'] == 'root': continue
        leg = n['name'] in keep; top = n['pivot'][1]
        def tf(v, sc=None):
            v = np.array(v, float)
            if leg: k = (top - drop) / top; v[..., 1] = np.where(v[..., 1] < .05, v[..., 1] * .92, .046 + (v[..., 1] - .05) * (top - drop - .046) / (top - .05)); return v
            if n['name'] in sub: v = H + (v - H) * hs
            v[..., 1] -= drop; return v
        for L in n['parts'].values():
            for m in L: m.v = tf(m.v)
        n['pivot'] = tf(n['pivot'])
    return M
CH = dict(dog=(.05, 1.12), rival=(.05, 1.12), cat=(.045, 1.14), turtle=(.03, 1.06), snake=(0, 1), capybara=(.045, 1.04))
def build():
    out = []
    for f in (dog, rival, cat, turtle, snake, capybara):
        m = f(); chibi(m, *CH[m.name]); bake_ao(m, 40, .28, floor=0 if m.name != 'snake' else None, strength=.9, lifted=['legFL', 'legFR', 'legBL', 'legBR'], skip=[n['name'] for n in m.nodes if n['name'].startswith('cos_') or n['name'] in ('collar', 'orange', 'tongue')]); out.append(m)
    return out
if __name__ == '__main__': pack(build(), sys.argv[1])
