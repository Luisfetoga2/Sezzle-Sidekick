"""Sidekick 3D toolkit: small modelling kernel used by every model script.

Coordinates everywhere: x right, y up, z towards the viewer, metres.
Organic shapes are signed-distance fields meshed with marching cubes, simplified and
given exact normals. Hard shapes are generated with rounded edges. Text and
extruded outlines go through Blender (bpy). Ambient occlusion is ray cast and
stored per vertex. pack() writes one compact binary the game loads.
"""
import numpy as np, json, zlib, math, struct, sys
from skimage import measure
import fast_simplification

# ------------------------------------------------------------------ colour
def hx(h):
    if not isinstance(h, str): return np.asarray(h, float)
    h = h.lstrip('#'); h = ''.join(q * 2 for q in h) if len(h) == 3 else h; return np.array([int(h[i:i+2], 16) / 255 for i in (0, 2, 4)])
def mixc(a, b, t): return hx(a) * (1 - t) + hx(b) * t
def lite(c, t): return mixc(c, '#ffffff', t) if t > 0 else mixc(c, '#2a1730', -t)
def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0 + 1e-12), 0, 1); return t * t * (3 - 2 * t)

def paint(base, *layers, top=0.0, bottom=0.0, y0=0, y1=1):
    """layers: (field, colour, softness[, opacity]); painted where field<0"""
    def f(P, N):
        C = np.tile(hx(base), (len(P), 1))
        t = np.clip((P[:, 1] - y0) / (y1 - y0), 0, 1)[:, None]
        if top: C = C + (1 - C) * top * t
        if bottom: C = C * (1 - bottom * (1 - t))
        for L in layers:
            a = 1 - smooth(-L[2], L[2], L[0](P))
            if len(L) > 3: a = a * L[3]
            C = C * (1 - a[:, None]) + hx(L[1]) * a[:, None]
        return C
    return f

# ------------------------------------------------------------------ fields
def rotm(rx=0, ry=0, rz=0):
    rx, ry, rz = map(math.radians, (rx, ry, rz))
    X = np.array([[1, 0, 0], [0, math.cos(rx), -math.sin(rx)], [0, math.sin(rx), math.cos(rx)]])
    Y = np.array([[math.cos(ry), 0, math.sin(ry)], [0, 1, 0], [-math.sin(ry), 0, math.cos(ry)]])
    Z = np.array([[math.cos(rz), -math.sin(rz), 0], [math.sin(rz), math.cos(rz), 0], [0, 0, 1]])
    return Y @ X @ Z
def V(*a): return np.array(a, float)
def _loc(p, c, rot):
    q = p - np.asarray(c, float)
    return q @ rotm(*rot) if rot is not None else q
def sph(c, r): return lambda p: np.linalg.norm(p - np.asarray(c, float), axis=1) - r
def ell(c, r, rot=None):
    r = np.asarray(r, float)
    def f(p):
        q = _loc(p, c, rot); k0 = np.linalg.norm(q / r, axis=1); k1 = np.linalg.norm(q / (r * r), axis=1)
        return np.where(k1 < 1e-9, -r.min(), k0 * (k0 - 1) / np.maximum(k1, 1e-9))
    return f
def cap(a, b, r1, r2=None):
    a = np.asarray(a, float); b = np.asarray(b, float); r2 = r1 if r2 is None else r2
    def f(p):
        ab = b - a; t = np.clip(((p - a) @ ab) / (ab @ ab + 1e-12), 0, 1)
        return np.linalg.norm(p - a - t[:, None] * ab, axis=1) - (r1 + (r2 - r1) * t)
    return f
def path(pts, rs):
    pts = [np.asarray(q, float) for q in pts]
    rs = [rs] * len(pts) if np.isscalar(rs) else rs
    return lambda p: np.min([cap(pts[i], pts[i + 1], rs[i], rs[i + 1])(p) for i in range(len(pts) - 1)], axis=0)
def box(c, h, r=0.0, rot=None):
    h = np.asarray(h, float)
    def f(p):
        q = np.abs(_loc(p, c, rot)) - (h - r)
        return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(axis=1), 0) - r
    return f
def tor(c, R, r, rot=None, sx=1, sz=1, ry=1):
    def f(p):
        q = _loc(p, c, rot); q = q / V(sx, 1, sz)
        return np.hypot(np.hypot(q[:, 0], q[:, 2]) - R, q[:, 1] / ry) - r
    return f
def cyl(c, R, h, r=0.0, rot=None):
    def f(p):
        q = _loc(p, c, rot); d = np.stack([np.hypot(q[:, 0], q[:, 2]) - R + r, np.abs(q[:, 1]) - h + r], 1)
        return np.linalg.norm(np.maximum(d, 0), axis=1) + np.minimum(d.max(axis=1), 0) - r
    return f
def half(n, d):
    n = np.asarray(n, float); n = n / np.linalg.norm(n); return lambda p: p @ n - d
def smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * h * k / 6
def U(k, *fs):
    def f(p):
        d = fs[0](p)
        for g in fs[1:]: d = smin(d, g(p), k)
        return d
    return f
def I(k, *fs):
    def f(p):
        d = -fs[0](p)
        for g in fs[1:]: d = smin(d, -g(p), k)
        return -d
    return f
def cut(k, a, *bs):
    def f(p):
        d = -a(p)
        for b in bs: d = smin(d, b(p), k)
        return -d
    return f
def off(f, t): return lambda p: f(p) - t
def mir(f): return lambda p: f(np.abs(p * V(1, 0, 0)) + p * V(0, 1, 1))
def bend(f, g): return lambda p: f(g(p))
def patch(surface, region, t=0.004, k=0.008, inner=0.02):
    """thin raised applique following `surface` inside `region`"""
    f = I(k, off(surface, t), region, lambda p: -surface(p) - inner); f.thin = True; return f
def thin(f): f.thin = True; return f
def surf(field, c, d, lift=0.0):
    """first exit point of the ray c + t d"""
    d = np.asarray(d, float); d = d / np.linalg.norm(d); p = np.asarray(c, float) + d * .6
    for _ in range(50): p = p - d * float(np.clip(field(p[None])[0] - lift, -.05, .05))
    return p
def lock(field, c, d0, d1, r0, r1, lift=.006, n=13, sag=0.0):
    """a lock of hair lying on the surface between two directions"""
    d0, d1 = (np.asarray(d, float) / np.linalg.norm(d) for d in (d0, d1)); P = []
    for t in np.linspace(0, 1, n): d = d0 * (1 - t) + d1 * t; P.append(surf(field, c, d, lift + sag * math.sin(t * math.pi)))
    t = np.linspace(0, 1, n); return path(P, list(r0 + (r1 - r0) * t ** 1.6))

# ------------------------------------------------------------------ mesh container
class Mesh:
    def __init__(s, v, n, f, c): s.v, s.n, s.f, s.c = v, n, f, c
    def xf(s, t=(0, 0, 0), rot=None, sc=1.0):
        sc = np.ones(3) * sc if np.isscalar(sc) else np.asarray(sc, float)
        R = rotm(*rot) if rot is not None else np.eye(3)
        v = (s.v * sc) @ R.T + np.asarray(t, float); n = (s.n / sc) @ R.T
        n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
        f = s.f[:, ::-1] if np.prod(sc) < 0 else s.f
        return Mesh(v, n, f, s.c.copy())
    def col(s, c): return Mesh(s.v, s.n, s.f, colorize(c, s.v, s.n))
def colorize(c, v, n):
    if callable(c): return np.clip(c(v, n), 0, 1)
    return np.tile(np.clip(hx(c), 0, 1), (len(v), 1))
def join(ms):
    ms = [m for m in ms if m is not None]; o = 0; fs = []
    for m in ms: fs.append(m.f + o); o += len(m.v)
    return Mesh(np.concatenate([m.v for m in ms]), np.concatenate([m.n for m in ms]), np.concatenate(fs), np.concatenate([m.c for m in ms]))

def org(field, color, tris=1500, res=64, box_=None):
    """mesh a field. res = cells along the longest side"""
    if box_ is None:
        s = 40; g = np.linspace(-1.6, 1.6, 65); G = np.stack(np.meshgrid(g, g + 1.2, g, indexing='ij'), -1).reshape(-1, 3)
        d = field(G); m = d < 0.062; ok = m.any() and (np.abs(G[m][:, [0, 2]]).max() < 1.55) and G[m][:, 1].max() < 2.75 and G[m][:, 1].min() > -.35; pad = .06
        if not ok:  # big or far away: look wider
            g = np.linspace(-9, 9, 91); G = np.stack(np.meshgrid(g, g + 4, g, indexing='ij'), -1).reshape(-1, 3); d = field(G); m = d < .2; pad = .2
        lo, hi = G[m].min(0) - pad, G[m].max(0) + pad
        # refine once
        gs = [np.linspace(lo[i], hi[i], 42) for i in range(3)]
        G = np.stack(np.meshgrid(*gs, indexing='ij'), -1).reshape(-1, 3); st = (hi - lo).max() / 41
        m = field(G) < st; lo, hi = G[m].min(0) - st, G[m].max(0) + st
    else: lo, hi = map(lambda a: np.asarray(a, float), box_)
    def mc(res):
        h = (hi - lo).max() / res; n = np.ceil((hi - lo) / h).astype(int) + 1
        gs = [lo[i] + h * np.arange(n[i]) for i in range(3)]
        G = np.stack(np.meshgrid(*gs, indexing='ij'), -1).reshape(-1, 3)
        d = np.concatenate([field(G[i:i + 400000]) for i in range(0, len(G), 400000)]).reshape(n)
        v, f, _, _ = measure.marching_cubes(d, 0.0, spacing=(h, h, h)); return v + lo, f, h
    v, f, h = mc(res)
    if not getattr(field, 'thin', False) and len(f) > tris * 2.2:  # even triangles keep painted detail crisp
        v, f, h = mc(max(12, res * math.sqrt(tris * 1.15 / len(f))))
    # drop specks
    if len(f) > tris * 1.4:
        v, f = fast_simplification.simplify(v.astype(np.float32), f.astype(np.int32), target_count=int(tris), agg=3)
        v = v.astype(float)
    e = h * 0.05
    def grad(p):
        g = np.stack([field(p + V(*(e if i == j else 0 for j in range(3)))) - field(p - V(*(e if i == j else 0 for j in range(3)))) for i in range(3)], 1)
        return g / (2 * e)
    for _ in range(2):
        g = grad(v); l2 = np.maximum((g * g).sum(1), .2); v = v - (np.clip(field(v), -h, h) / l2)[:, None] * g
    nrm = grad(v); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-12
    # orientation
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]; fn = np.cross(b - a, c - a)
    if (fn * nrm[f[:, 0]]).sum() < 0: f = f[:, ::-1]; fn = -fn
    # where the smooth normal disagrees with the face badly (sharp creases) blend geometric normal in
    gn = np.zeros_like(v)
    for i in range(3): np.add.at(gn, f[:, i], fn)
    gn /= np.linalg.norm(gn, axis=1)[:, None] + 1e-12
    bad = (gn * nrm).sum(1) < 0.55; nrm[bad] = gn[bad]
    return Mesh(v, nrm, f.astype(int), colorize(color, v, nrm))

# ------------------------------------------------------------------ hard shapes
def rbox(size, r=0.02, seg=2, color='#fff', at=(0, 0, 0), rot=None, base=False, div=(1, 1, 1)):
    """rounded box centred at `at` (or standing on it with base=True)"""
    s = np.asarray(size, float) / 2; r = min(r, s.min() * .999)
    ax = []
    for i in range(3):
        a = [(-1, -math.cos(t)) for t in np.linspace(0, math.pi / 2, seg + 1)]  # inner side marker, normal comp
        mids = [(m, 0.0) for m in np.linspace(-1, 1, div[i] + 1)[1:-1]]
        b = [(1, math.sin(t)) for t in np.linspace(0, math.pi / 2, seg + 1)]
        ax.append(a + mids + b)
    vs, ns, fs = [], [], []; o = 0
    for d in range(3):
        u, w = [i for i in range(3) if i != d]
        for sg in (-1, 1):
            U_, W_ = ax[u], ax[w]; nu, nw = len(U_), len(W_)
            for (mu, cu) in U_:
                for (mw, cw) in W_:
                    # map angles: face spans +-45deg of the corner sphere
                    tu, tw = cu, cw
                    n = np.zeros(3); n[u] = np.tan(np.arcsin(tu) / 2); n[w] = np.tan(np.arcsin(tw) / 2); n[d] = sg
                    n /= np.linalg.norm(n)
                    p = np.zeros(3); p[u] = mu * (s[u] - r); p[w] = mw * (s[w] - r); p[d] = sg * (s[d] - r)
                    vs.append(p + n * r); ns.append(n)
            flip = (sg > 0) != (d == 1)
            for i in range(nu - 1):
                for j in range(nw - 1):
                    a, b, c, e = o + i * nw + j, o + (i + 1) * nw + j, o + (i + 1) * nw + j + 1, o + i * nw + j + 1
                    fs += [(a, b, c), (a, c, e)] if flip else [(a, c, b), (a, e, c)]
            o += nu * nw
    v = np.array(vs); n = np.array(ns); f = np.array(fs)
    if base: v[:, 1] += s[1]
    m = Mesh(v, n, f, colorize('#fff', v, n)).xf(at, rot); return m.col(color)

def lathe(prof, seg=24, color='#fff', at=(0, 0, 0), rot=None, sc=1.0, smooth_=True, arc=360):
    """prof: list of (r,y) bottom->top, outer surface; 'c' third item = crease here"""
    if prof[0][0] < 1e-6 and prof[-1][0] > 1e-6 and prof[-1][1] <= prof[0][1]: prof = prof[::-1]  # disc drawn from its centre
    P = [(q[0], q[1]) for q in prof]; cre = [len(q) > 2 for q in prof]
    segs = []
    for i in range(len(P) - 1):
        dr, dy = P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]; L = math.hypot(dr, dy) + 1e-12
        segs.append((dy / L, -dr / L))
    rows = []
    for i, p in enumerate(P):
        ns = [segs[j] for j in (i - 1, i) if 0 <= j < len(segs)]
        if (cre[i] or not smooth_) and len(ns) == 2: rows += [(p, ns[0], False), (p, ns[1], True)]
        else:
            n = np.sum(ns, axis=0); n = n / (np.linalg.norm(n) + 1e-12); rows.append((p, n, i > 0))
    vs, ns_, fs = [], [], []; k = seg + 1
    for (p, n, _) in rows:
        for t in np.linspace(0, math.radians(arc), k):
            vs.append((p[0] * math.sin(t), p[1], p[0] * math.cos(t))); ns_.append((n[0] * math.sin(t), n[1], n[0] * math.cos(t)))
    for i in range(1, len(rows)):
        if rows[i][0] == rows[i - 1][0]: continue
        for j in range(seg):
            a, b, c, e = (i - 1) * k + j, (i - 1) * k + j + 1, i * k + j + 1, i * k + j
            if rows[i - 1][0][0] > 1e-7: fs.append((a, b, c))
            if rows[i][0][0] > 1e-7: fs.append((a, c, e))
    v = np.array(vs, float); n = np.array(ns_, float)
    return Mesh(v, n, np.array(fs), colorize('#fff', v, n)).xf(at, rot, sc).col(color)

def rcyl(R, h, r=0.01, seg=24, color='#fff', at=(0, 0, 0), rot=None, R2=None, rs=2, base=True, sc=1.0):
    """rounded cylinder/cone standing on `at`; R bottom radius, R2 top radius"""
    R2 = R if R2 is None else R2; r = min(r, h / 2.01, max(R, 1e-6), max(R2, 1e-6)); pr = [(0, 0)]
    for t in np.linspace(0, math.pi / 2, rs + 1): pr.append((R - r + r * math.sin(t), r - r * math.cos(t)))
    for t in np.linspace(0, math.pi / 2, rs + 1): pr.append((R2 - r + r * math.cos(t), h - r + r * math.sin(t)))
    pr.append((0, h))
    if not base: pr = [(a, b - h / 2) for a, b in pr]
    # keep caps flat: weighted normals through creases at the cap edge
    pr = [pr[0]] + [(pr[1][0], pr[1][1])] + pr[2:-2] + [pr[-2]] + [pr[-1]]
    return lathe(pr, seg, color, at, rot, sc)

def ring(R, r, ry=1.3, color='#fff', at=(0, 0, 0), rot=None, seg=48, k=12):
    """torus around y with an oval section"""
    t = np.linspace(0, 2 * math.pi, k + 1); return lathe([(R + r * math.cos(a), r * ry * math.sin(a)) for a in t], seg, color, at, rot)
def ball(r, color='#fff', at=(0, 0, 0), rot=None, seg=16, rings=10):
    r = np.ones(3) * r if np.isscalar(r) else np.asarray(r, float)
    pr = [(math.sin(t), -math.cos(t)) for t in np.linspace(0, math.pi, rings + 1)]; pr[0] = (0, -1); pr[-1] = (0, 1)
    m = lathe(pr, seg); m.n = m.v / (np.linalg.norm(m.v, axis=1)[:, None]); return m.xf(at, rot, r).col(color)

def catmull(pts, n=8, closed=False):
    P = [np.asarray(p, float) for p in pts]; m = len(P); out = []
    rng = range(m if closed else m - 1)
    for i in rng:
        p0, p1, p2, p3 = (P[(i + k) % m] if closed else P[min(max(i + k, 0), m - 1)] for k in (-1, 0, 1, 2))
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    if not closed: out.append(P[-1])
    return np.array(out)

def tube(pts, r, seg=8, color='#fff', n=6, caps=True, raw=False, flat=1.0, closed=False):
    """round tube through points; r scalar or list per control point"""
    C = np.asarray(pts, float) if raw else catmull(pts, n, closed); m = len(C)
    if np.isscalar(r): R = np.full(m, float(r))
    else: R = np.interp(np.linspace(0, 1, m), np.linspace(0, 1, len(r)), r)
    T = (np.roll(C, -1, 0) - np.roll(C, 1, 0)) if closed else np.gradient(C, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    up = V(0, 1, 0) if abs(T[0][1]) < .9 else V(1, 0, 0); N = np.cross(T[0], up); N /= np.linalg.norm(N)
    rings = []
    if caps and not closed:
        for t in (0.0, .5, .85): rings.append((C[0] - T[0] * R[0] * math.cos(t * math.pi / 2), R[0] * math.sin(t * math.pi / 2), T[0], -math.cos(t * math.pi / 2)))
    for i in range(m): rings.append((C[i], R[i], T[i], 0))
    if caps and not closed:
        for t in (.85, .5, 0.0): rings.append((C[-1] + T[-1] * R[-1] * math.cos(t * math.pi / 2), R[-1] * math.sin(t * math.pi / 2), T[-1], math.cos(t * math.pi / 2)))
    if closed: rings.append(rings[0])
    vs, ns, fs = [], [], []; k = seg + 1
    for (c, rr, t, a) in rings:
        N = N - t * (N @ t); N /= np.linalg.norm(N) + 1e-12; B = np.cross(t, N)
        for j in range(k):
            th = 2 * math.pi * j / seg; d = N * math.cos(th) + B * math.sin(th) * flat
            vs.append(c + d * rr); q = d * math.sqrt(max(0, 1 - a * a)) + t * a; ns.append(q / (np.linalg.norm(q) + 1e-12))
    for i in range(len(rings) - 1):
        for j in range(seg):
            a, b, c, e = i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j; fs += [(a, b, c), (a, c, e)]
    v = np.array(vs); nn = np.array(ns); f = np.array(fs)
    return Mesh(v, nn, f, colorize(color, v, nn))

def grid(w, d, nx, nz, color='#fff', at=(0, 0, 0), rot=None, hf=None):
    """horizontal plane facing up; optional height function"""
    x = np.linspace(-w / 2, w / 2, nx + 1); z = np.linspace(-d / 2, d / 2, nz + 1)
    X, Z = np.meshgrid(x, z, indexing='ij'); X = X.ravel(); Z = Z.ravel()
    Y = hf(X, Z) if hf else np.zeros_like(X); v = np.stack([X, Y, Z], 1)
    if hf:
        e = 1e-3; n = np.stack([-(hf(X + e, Z) - hf(X - e, Z)) / (2 * e), np.ones_like(X), -(hf(X, Z + e) - hf(X, Z - e)) / (2 * e)], 1)
        n /= np.linalg.norm(n, axis=1)[:, None]
    else: n = np.tile(V(0, 1, 0), (len(v), 1))
    k = nz + 1; f = []
    for i in range(nx):
        for j in range(nz):
            a, b, c, e = i * k + j, i * k + j + 1, (i + 1) * k + j + 1, (i + 1) * k + j; f += [(a, b, c), (a, c, e)]
    return Mesh(v, n, np.array(f), colorize('#fff', v, n)).xf(at, rot).col(color)

# ------------------------------------------------------------------ Blender backed shapes
_bpy = None
def bpy_():
    global _bpy
    if _bpy is None:
        import bpy; _bpy = bpy; bpy.ops.wm.read_factory_settings(use_empty=True)
    return _bpy
def _curve_mesh(cu, color, at, rot, sc, sharp=0.6):
    bpy = bpy_(); ob = bpy.data.objects.new('o', cu); bpy.context.scene.collection.objects.link(ob)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg)); me.calc_loop_triangles()
    v0 = np.array([q.co[:] for q in me.vertices]).reshape(-1, 3); f0 = np.array([t.vertices[:] for t in me.loop_triangles]).reshape(-1, 3)
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); bpy.data.meshes.remove(me)
    return facet(v0, f0, sharp).xf(at, rot, sc).col(color)
def facet(v, f, sharp=0.6):
    """weld + split normals by crease angle cosine"""
    key = np.round(v, 5); _, idx, inv = np.unique(key, axis=0, return_index=True, return_inverse=True); v = v[idx]; f = inv.reshape(-1)[f]
    f = f[(f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2])]
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-12; f, fn, ar = f[ok], fn[ok], ar[ok]; un = fn / ar[:, None]
    adj = {}
    for i, t in enumerate(f):
        for q in t: adj.setdefault(int(q), []).append(i)
    vs, ns, out, seen = [], [], np.zeros_like(f), {}
    for i, t in enumerate(f):
        for j, q in enumerate(t):
            A = adj[int(q)]; w = [k for k in A if un[k] @ un[i] > sharp]; n = fn[w].sum(0); n /= np.linalg.norm(n) + 1e-12
            kk = (int(q), *np.round(n, 2)); 
            if kk not in seen: seen[kk] = len(vs); vs.append(v[q]); ns.append(n)
            out[i, j] = seen[kk]
    return Mesh(np.array(vs), np.array(ns), out, np.ones((len(vs), 3)))
def text(s, size=.2, depth=.02, bevel=.004, color='#fff', at=(0, 0, 0), rot=None, font=None, align='CENTER'):
    bpy = bpy_(); cu = bpy.data.curves.new('t', 'FONT'); cu.body = s; cu.size = size; cu.extrude = depth / 2; cu.bevel_depth = bevel; cu.bevel_resolution = 1
    cu.align_x = align; cu.align_y = 'CENTER'; cu.resolution_u = 4
    if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
    return _curve_mesh(cu, color, at, rot, 1.0)
def extr(pts, depth=.02, bevel=.004, color='#fff', at=(0, 0, 0), rot=None, sc=1.0, holes=(), smooth_n=0, bres=2, sharp=0.6):
    """extrude a closed outline in the xy plane, facing z"""
    bpy = bpy_(); cu = bpy.data.curves.new('c', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = max(depth / 2 - bevel, 0); cu.bevel_depth = bevel; cu.bevel_resolution = bres
    for L in (pts, *holes):
        if smooth_n: L = catmull([(*p, 0) for p in L], smooth_n, True)[:, :2]
        sp = cu.splines.new('POLY'); sp.points.add(len(L) - 1); sp.use_cyclic_u = True
        for i, p in enumerate(L): sp.points[i].co = (p[0], p[1], 0, 1)
    cu.offset = -bevel
    return _curve_mesh(cu, color, at, rot, sc, sharp)
def star(n=5, r=1, r2=.5, rot=90): return [((r if i % 2 == 0 else r2) * math.cos(math.radians(rot + i * 180 / n)), (r if i % 2 == 0 else r2) * math.sin(math.radians(rot + i * 180 / n))) for i in range(2 * n)]
def heart(s=1, n=28):
    o = []
    for i in range(n):
        t = 2 * math.pi * i / n; o.append((s * 16 * math.sin(t) ** 3 / 17, s * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17))
    return o[::-1]
def rrect(w, h, r, n=4):
    o = []
    for (cx, cy, a) in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n + 1): t = math.radians(a + 90 * i / n); o.append((cx + r * math.cos(t), cy + r * math.sin(t)))
    return o

# ------------------------------------------------------------------ models
class Model:
    def __init__(s, name): s.name = name; s.nodes = []; s.ix = {}; s.node('root', None, (0, 0, 0))
    def node(s, name, parent='root', pivot=(0, 0, 0), **extra):
        s.ix[name] = len(s.nodes); s.nodes.append(dict(name=name, parent=parent, pivot=np.asarray(pivot, float), parts={}, extra=extra)); return name
    def add(s, node, mat, *ms):
        for m in ms:
            if isinstance(m, (list, tuple)): s.add(node, mat, *m)
            else: s.nodes[s.ix[node]]['parts'].setdefault(mat, []).append(m)
        return s
    def tris(s): return sum(len(m.f) for n in s.nodes for L in n['parts'].values() for m in L)

NOAO = ('glass', 'glow', 'water')
def bake_ao(model, rays=40, dist=.6, floor=None, strength=1.0, skip=(), limbs=(), lifted=()):
    from trimesh import Trimesh
    from trimesh.ray.ray_pyembree import RayMeshIntersector
    def caster(use, floor=floor):
        occ = [m for n in model.nodes if use(n['name']) for k, L in n['parts'].items() if k not in NOAO for m in L]
        if not occ: return None
        J = join(occ); v, f = J.v, J.f
        if floor is not None:
            q = 50; b = len(v); v = np.concatenate([v, [(-q, floor, -q), (-q, floor, q), (q, floor, q), (q, floor, -q)]]); f = np.concatenate([f, [(b, b + 1, b + 2), (b, b + 2, b + 3)]])
        return RayMeshIntersector(Trimesh(v, f, process=False), scale_to_box=False)
    R0 = caster(lambda n: n not in skip and n not in limbs and n[:3] not in ('eye', 'lid', 'joy'))  # blinking eyes leave no stain
    if R0 is None and not limbs: R0 = caster(lambda n: True)
    Rl = caster(lambda n: n not in skip and n[:3] not in ('eye', 'lid', 'joy'), None) if lifted else None  # feet that show their soles
    gi = (1 + 5 ** .5) / 2; i = np.arange(rays) + .5; ph = np.arccos(np.sqrt(1 - i / rays)); th = 2 * np.pi * i / gi
    H = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
    rng = np.random.default_rng(3)
    for nd in model.nodes:  # moving limbs only shade themselves, so bent joints stay clean
        nm = nd['name']; R = caster(lambda n: n == nm) if nm in limbs and nd['parts'] else Rl if nm in lifted else R0
        for k, L in nd['parts'].items():
            for m in L:
                if k in NOAO: m.ao = np.ones(len(m.v)); continue
                n = m.n; a = np.where(np.abs(n[:, :1]) > .9, [[0, 1, 0]], [[1, 0, 0]]); t = np.cross(n, a); t /= np.linalg.norm(t, axis=1)[:, None] + 1e-12; b = np.cross(n, t)
                D = (H[None, :, :1] * t[:, None] + H[None, :, 1:2] * b[:, None] + H[None, :, 2:] * n[:, None]).reshape(-1, 3)
                O = np.repeat(m.v + n * .0025, rays, 0); hit = np.zeros(len(O))
                for s0 in range(0, len(O), 600000):
                    sl = slice(s0, s0 + 600000)
                    loc, ir, _ = R.intersects_location(O[sl], D[sl], multiple_hits=False)
                    if len(ir): d = np.linalg.norm(loc - O[sl][ir], axis=1); hit[s0 + ir] = np.clip(1 - d / dist, 0, 1) ** .7
                ao = 1 - hit.reshape(-1, rays).mean(1); m.ao = np.clip(1 - (1 - ao) * strength, 0, 1)

def pack(models, out):
    """binary: [u32 json length][json][padded streams], deflated"""
    blobs = []; pos = 0; J = []
    def put(b):
        nonlocal pos
        o = pos; blobs.append(b); pos += len(b); return o
    def planes16(a):  # delta + split bytes
        d = np.diff(a.astype(np.int64), axis=0, prepend=np.zeros((1, a.shape[1]), np.int64)).astype(np.uint16)
        b = d.T.reshape(-1); return (b & 255).astype(np.uint8).tobytes() + (b >> 8).astype(np.uint8).tobytes()
    def planes8(a):
        d = np.diff(a.astype(np.int64), axis=0, prepend=np.zeros((1, a.shape[1]), np.int64)).astype(np.uint8); return d.T.tobytes()
    for M in models:
        nodes = []
        for nd in M.nodes:
            parts = []
            for mat, L in nd['parts'].items():
                m = join(L); ao = np.concatenate([getattr(q, 'ao', np.ones(len(q.v))) for q in L])
                v = m.v - nd['pivot']; lo = v.min(0); sz = np.maximum(v.max(0) - lo, 1e-6)
                # order vertices by first use for better deltas
                fl = m.f.reshape(-1); u, first = np.unique(fl, return_index=True); order = u[np.argsort(first)]; mp = np.full(len(v), -1); mp[order] = np.arange(len(order))
                f = mp[m.f]; v = v[order]; n = m.n[order]; c = m.c[order]; a = ao[order]
                q = np.round((v - lo) / sz * 65535).astype(np.uint16)
                n8 = np.round(np.clip(n, -1, 1) * 127).astype(np.int8).astype(np.uint8)
                c8 = np.round(np.concatenate([c, a[:, None]], 1) * 255).astype(np.uint8)
                idx = f.reshape(-1, 1).astype(np.int64); d = np.diff(idx, axis=0, prepend=0)[:, 0]; z = ((d << 1) ^ (d >> 63)).astype(np.uint32)
                ib = (z & 255).astype(np.uint8).tobytes() + ((z >> 8) & 255).astype(np.uint8).tobytes() + ((z >> 16) & 255).astype(np.uint8).tobytes()
                parts.append(dict(m=mat, v=len(v), i=len(z), lo=[round(float(x), 5) for x in lo], sz=[round(float(x), 5) for x in sz],
                                  o=[put(planes16(q)), put(planes8(n8)), put(planes8(c8)), put(ib)]))
            e = dict(n=nd['name'], g=parts)
            if nd['parent'] is not None:
                e['p'] = M.ix[nd['parent']]; e['t'] = [round(float(x), 5) for x in nd['pivot'] - M.nodes[M.ix[nd['parent']]]['pivot']]
            if nd['extra']: e['x'] = nd['extra']
            nodes.append(e)
        J.append(dict(n=M.name, nodes=nodes))
    js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    raw = struct.pack('<I', len(js)) + js + b''.join(blobs)
    co = zlib.compressobj(9, zlib.DEFLATED, -15); z = co.compress(raw) + co.flush()
    open(out, 'wb').write(z)
    for M in models: print(f'  {M.name:14s} {M.tris():7d} tris')
    print(f'{out}: raw {len(raw)//1024} KB, packed {len(z)//1024} KB')
