"""A small modelling kit: builds geometry as plain arrays, one part per material. Units are metres, z is up, fronts face -y.
UVs are in metres too (box projection), so every texture keeps its real size on every object."""
import math
import numpy as np
class Kit:
    def __init__(s, seed=0): s.p = {}; s.rng = np.random.default_rng(seed); s.smooth = set()
    def _add(s, mat, v, f, uv=None):
        """v: points, f: faces (lists of indexes), uv: one (u, v) per corner of each face or None."""
        P = s.p.setdefault(mat, dict(v=[], f=[], uv=[], n=0)); P["v"].append(np.asarray(v, float)); o = P["n"]; P["n"] += len(v)
        P["f"] += [[i + o for i in q] for q in f]; v = np.asarray(v, float)
        for k, q in enumerate(f):
            if uv is not None: P["uv"] += list(uv[k]); continue
            a = v[q]; n = np.cross(a[1] - a[0], a[2] - a[0]) if len(q) == 3 else np.cross(a[2] - a[0], a[3] - a[1]); i = int(np.argmax(np.abs(n)))
            P["uv"] += [(c[0], c[1]) if i == 2 else ((c[0], c[2]) if i == 1 else (c[1], c[2])) for c in a]
    def quad(s, mat, a, b, c, d, uv=None): s._add(mat, [a, b, c, d], [[0, 1, 2, 3]], None if uv is None else [uv])
    def box(s, mat, x0, y0, z0, x1, y1, z1, skip=""):
        """skip: letters of sides to leave out: l r (x), f b (y), d u (z)."""
        v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        F = dict(d=[0, 2, 3, 1], u=[4, 5, 7, 6], f=[0, 1, 5, 4], b=[2, 6, 7, 3], l=[0, 4, 6, 2], r=[1, 3, 7, 5]); s._add(mat, v, [q for k, q in F.items() if k not in skip])
    def obox(s, mat, c, size, rot=0., tilt=0., roll=0.):
        """A box around its centre, turned."""
        x, y, z = (np.array(size) / 2); v = np.array([(a, b, d) for d in (-z, z) for b in (-y, y) for a in (-x, x)], float)
        for ang, (i, j) in ((roll, (1, 2)), (tilt, (0, 2)), (rot, (0, 1))):
            q, w = v[:, i].copy(), v[:, j].copy(); v[:, i] = q * math.cos(ang) - w * math.sin(ang); v[:, j] = q * math.sin(ang) + w * math.cos(ang)
        s._add(mat, v + np.array(c), [[0, 2, 3, 1], [4, 5, 7, 6], [0, 1, 5, 4], [2, 6, 7, 3], [0, 4, 6, 2], [1, 3, 7, 5]])
    def lathe(s, mat, x, y, prof, n=16, axis="z", caps=True, arc=1.0):
        """Spins (radius, height) pairs. axis z: x, y is the centre. axis y: x, z. axis x: y, z."""
        v, f = [], []; m = n if arc >= 1 else n + 1
        for r, h in prof:
            for i in range(m):
                a = 2 * math.pi * arc * i / n; c, d = r * math.cos(a), r * math.sin(a); v.append((x + c, y + d, h) if axis == "z" else (x + c, h, y + d) if axis == "y" else (h, x + c, y + d))
        for k in range(len(prof) - 1):
            for i in range(n): j = (i + 1) % m; f.append([k * m + i, k * m + j, (k + 1) * m + j, (k + 1) * m + i] if axis != "y" else [k * m + j, k * m + i, (k + 1) * m + i, (k + 1) * m + j])
        if caps and arc >= 1:
            if prof[0][0] > .001: f.append(list(range(m))[::-1] if axis != "y" else list(range(m)))
            if prof[-1][0] > .001: q = [(len(prof) - 1) * m + i for i in range(m)]; f.append(q if axis != "y" else q[::-1])
        s._add(mat, v, f)
    def cyl(s, mat, x, y, z0, z1, r, n=10, r2=None): s.lathe(mat, x, y, [(r, z0), (r if r2 is None else r2, z1)], n)
    def tube(s, mat, pts, r, n=6, r2=None, caps=True):
        """A pipe along points; thins out toward r2."""
        p = np.array(pts, float); v, f = [], []; k = len(p); up = np.array([0, 0, 1.])
        for i in range(k):
            t = p[min(i + 1, k - 1)] - p[max(i - 1, 0)]; t /= np.linalg.norm(t) + 1e-9; a = np.cross(t, up if abs(t[2]) < .95 else np.array([1., 0, 0])); a /= np.linalg.norm(a) + 1e-9; b = np.cross(t, a); q = r if r2 is None else r + (r2 - r) * i / (k - 1)
            for j in range(n): w = 2 * math.pi * j / n; v.append(p[i] + q * (math.cos(w) * a + math.sin(w) * b))
        for i in range(k - 1):
            for j in range(n): m = (j + 1) % n; f.append([i * n + j, (i + 1) * n + j, (i + 1) * n + m, i * n + m])
        if caps: f += [list(range(n)), [(k - 1) * n + j for j in range(n)][::-1]]
        s._add(mat, v, f)
    def prism(s, mat, pts, z0, z1, top=None):
        """Raises a flat outline (counter-clockwise)."""
        n = len(pts); v = [(x, y, z0) for x, y in pts] + [(x, y, z1) for x, y in pts]; s._add(mat, v, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]); s._add(top or mat, v, [list(range(n, 2 * n))])
    def gable(s, mat, wall, x0, y0, x1, y1, z, h, over=.4, t=.14):
        """A pitched roof with the ridge along x."""
        ym = (y0 + y1) / 2; k = h / (ym - y0); a, b = x0 - over, x1 + over; lo, zl = y0 - over, z - over * k; hi = y1 + over
        for yy, sgn in ((lo, 1), (hi, -1)):
            q = [(a, yy, zl), (b, yy, zl), (b, ym, z + h), (a, ym, z + h)]; q = q if sgn > 0 else q[::-1]; L = math.hypot(ym - yy, z + h - zl); u = [(a, 0), (b, 0), (b, L), (a, L)]; s.quad(mat, *q, uv=u if sgn > 0 else u[::-1])
            d = [(x, y, w - t) for x, y, w in q[::-1]]; s.quad("wood", *d); s.quad("wood", *([(a, yy, zl - t), (b, yy, zl - t), (b, yy, zl), (a, yy, zl)][::sgn]))
        for x, sgn in ((x0, -1), (x1, 1)): s._add(wall, [(x, y0, z), (x, y1, z), (x, ym, z + h)], [[0, 1, 2][::sgn]])
        for x, sgn in ((a, -1), (b, 1)):
            for yy in (lo, hi): q = [(x, yy, zl - t), (x, ym, z + h - t), (x, ym, z + h), (x, yy, zl)]; s.quad("wood", *(q if (yy == hi) == (sgn < 0) else q[::-1]))
    def face(s, side, w, d):
        """Makes a function that turns (along the wall, out of the wall, up) into world points for one side of a w x d house."""
        return dict(f=lambda u, o, z: (u - w / 2, -d / 2 - o, z), b=lambda u, o, z: (w / 2 - u, d / 2 + o, z), l=lambda u, o, z: (-w / 2 - o, d / 2 - u, z), r=lambda u, o, z: (w / 2 + o, u - d / 2, z))[side]
    def slab(s, mat, P, u0, u1, z0, z1, o0, o1, ends=True):
        """A box standing out from a wall."""
        s.quad(mat, P(u0, o1, z0), P(u1, o1, z0), P(u1, o1, z1), P(u0, o1, z1)); s.quad(mat, P(u0, o1, z1), P(u1, o1, z1), P(u1, o0, z1), P(u0, o0, z1)); s.quad(mat, P(u0, o0, z0), P(u1, o0, z0), P(u1, o1, z0), P(u0, o1, z0))
        if ends: s.quad(mat, P(u0, o0, z0), P(u0, o1, z0), P(u0, o1, z1), P(u0, o0, z1)); s.quad(mat, P(u1, o1, z0), P(u1, o0, z0), P(u1, o0, z1), P(u1, o1, z1))
    def light(s, p_warm=.22, p_cool=.05): r = s.rng.random(); return "win_warm" if r < p_warm else "win_cool" if r < p_warm + p_cool else "win_dark"
    def windows(s, wall, P, width, z0, floors, fh, cols, ww, wh, sill=.9, deep=.22, frame="metal_dark", trim=None, lit=(.22, .05), margin=0., cross=True, lod=0, ac=0., arch=False):
        """A wall full of real windows: opening, reveal, frame, glass, sill."""
        cw = (width - 2 * margin) / cols
        if margin: s.quad(wall, P(0, 0, z0), P(margin, 0, z0), P(margin, 0, z0 + floors * fh), P(0, 0, z0 + floors * fh)); s.quad(wall, P(width - margin, 0, z0), P(width, 0, z0), P(width, 0, z0 + floors * fh), P(width - margin, 0, z0 + floors * fh))
        for f in range(floors):
            z = z0 + f * fh; a, b = z + sill, z + sill + wh; s.quad(wall, P(margin, 0, z), P(width - margin, 0, z), P(width - margin, 0, a), P(margin, 0, a)); s.quad(wall, P(margin, 0, b), P(width - margin, 0, b), P(width - margin, 0, z + fh), P(margin, 0, z + fh))
            for c in range(cols + 1):
                l = margin if c == 0 else margin + (c - .5) * cw + ww / 2; r = width - margin if c == cols else margin + (c + .5) * cw - ww / 2; s.quad(wall, P(l, 0, a), P(r, 0, a), P(r, 0, b), P(l, 0, b))
            for c in range(cols):
                l = margin + (c + .5) * cw - ww / 2; r = l + ww; i = -deep; s.quad(s.light(*lit), P(l, i, a), P(r, i, a), P(r, i, b), P(l, i, b), uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
                if lod: continue
                s.quad(wall, P(l, 0, a), P(l, i, a), P(l, i, b), P(l, 0, b)); s.quad(wall, P(r, i, a), P(r, 0, a), P(r, 0, b), P(r, i, b)); s.quad(wall, P(l, i, b), P(r, i, b), P(r, 0, b), P(l, 0, b)); s.quad(trim or wall, P(l, 0, a), P(r, 0, a), P(r, i, a), P(l, i, a))
                t, o = .055, i + .05
                for q in ((l, r, a, a + t), (l, r, b - t, b), (l, l + t, a, b), (r - t, r, a, b)): s.quad(frame, P(q[0], o, q[2]), P(q[1], o, q[2]), P(q[1], o, q[3]), P(q[0], o, q[3]))
                if cross: m = (a + b) / 2; s.slab(frame, P, l, r, m - .035, m + .035, i, o + .02, False)
                if trim: s.slab(trim, P, l - .12, r + .12, a - .12, a, 0, .09); s.slab(trim, P, l - .1, r + .1, b, b + .2, 0, .05)
                if ac and s.rng.random() < ac: m = (l + r) / 2; s.slab("metal_galv", P, m - .33, m + .33, a + .02, a + .42, -.1, .38)
    def cornice(s, mat, P, width, z, out=.5, h=.9, teeth=True):
        s.slab(mat, P, -out * .0, width, z, z + h * .3, 0, out * .35); s.slab(mat, P, 0, width, z + h * .65, z + h, 0, out)
        s.slab(mat, P, 0, width, z + h * .3, z + h * .65, 0, out * .5)
        if teeth:
            for u in np.arange(.3, width - .2, .62): s.slab(mat, P, u, u + .26, z + h * .32, z + h * .65, out * .5, out * .9)
    def tris(s): return sum(len(q) - 2 for P in s.p.values() for q in P["f"])
