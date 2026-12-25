"""Cars. The body is one smooth surface y(x, z); windows, lights, seams and trim are patches laid on that surface.
Front of the car is +x. Origin on the ground between the wheels."""
import math
import numpy as np
C = lambda pts: (lambda x, p=np.array(pts, float): np.interp(x, p[:, 0], p[:, 1]))
def S(pts):
    """Smooth curve through points (monotone cubic, so a flat bonnet stays flat)."""
    p = np.array(pts, float); X, Y = p[:, 0], p[:, 1]; h = np.diff(X); d = np.diff(Y) / h; m = np.zeros(len(X)); m[0], m[-1] = d[0], d[-1]
    for i in range(1, len(X) - 1): m[i] = 0 if d[i - 1] * d[i] <= 0 else 2 * d[i - 1] * d[i] / (d[i - 1] + d[i])
    def f(x):
        x = np.clip(np.asarray(x, float), X[0], X[-1]); i = np.clip(np.searchsorted(X, x) - 1, 0, len(h) - 1); t = (x - X[i]) / h[i]
        return (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i] + (-2 * t ** 3 + 3 * t ** 2) * Y[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1]
    return f
# L: half length, W: half width, top: height of the bonnet, screen, roof and boot along x, side glass outline, wheels
SPEC = dict(
    sedan=dict(L=2.4, W=.915, belt=.93, roof=1.45, top=[(-2.4, .80), (-2.33, .98), (-2.2, 1.03), (-1.62, 1.07), (-.95, 1.38), (-.35, 1.45), (.25, 1.42), (1.12, 1.0), (1.7, .93), (2.2, .80), (2.36, .68), (2.4, .55)], glass=[(-1.42, .99), (.86, .96), (.22, 1.345), (-.80, 1.335)], pil=[-.36], rear=(-1.55, -1.0), front=(1.05, .33), wb=(1.42, -1.38), r=.33),
    hatch=dict(L=2.05, W=.88, belt=.95, roof=1.5, top=[(-2.05, .7), (-2.0, .98), (-1.86, 1.16), (-1.55, 1.42), (-.9, 1.5), (.1, 1.47), (.98, 1.05), (1.45, .97), (1.88, .82), (2.02, .68), (2.05, .55)], glass=[(-1.5, 1.02), (.76, .98), (.12, 1.395), (-1.28, 1.40)], pil=[-.52], rear=(-1.9, -1.56), front=(.92, .18), wb=(1.27, -1.27), r=.32),
    suv=dict(L=2.38, W=.97, belt=1.12, roof=1.78, top=[(-2.38, .8), (-2.33, 1.16), (-2.2, 1.38), (-1.98, 1.7), (-1.3, 1.78), (.1, 1.75), (.98, 1.24), (1.6, 1.16), (2.2, 1.03), (2.35, .86), (2.38, .6)], glass=[(-1.98, 1.19), (.8, 1.16), (.16, 1.65), (-1.75, 1.66)], pil=[-.42, -1.32], rear=(-2.27, -2.0), front=(.93, .18), wb=(1.45, -1.43), r=.38),
    van=dict(L=2.7, W=1.0, belt=1.2, roof=2.28, top=[(-2.7, .8), (-2.67, 2.1), (-2.55, 2.26), (-1.5, 2.28), (1.0, 2.24), (1.35, 2.1), (2.02, 1.28), (2.35, 1.12), (2.62, .9), (2.7, .6)], glass=[(.72, 1.27), (1.86, 1.24), (1.42, 1.86), (.72, 1.9)], pil=[], rear=(-2.69, -2.66), front=(1.95, 1.42), wb=(1.75, -1.6), r=.36),
    pickup=dict(L=2.75, W=.98, belt=1.1, roof=1.8, top=[(-2.75, .8), (-2.72, 1.1), (-2.6, 1.13), (-.98, 1.14), (-.9, 1.24), (-.72, 1.7), (-.3, 1.8), (.5, 1.77), (1.3, 1.24), (1.95, 1.17), (2.55, 1.04), (2.72, .86), (2.75, .6)], glass=[(-.62, 1.18), (1.12, 1.15), (.54, 1.67), (-.5, 1.68)], pil=[.22], rear=(-.9, -.74), front=(1.25, .58), wb=(1.8, -1.65), r=.4),
)
def car(k, kind, lod=0, paint="car_paint", sign=False):
    s = SPEC[kind]; L, W, belt, roofz, r = s["L"], s["W"], s["belt"], s["roof"], s["r"]; top = S(s["top"]); arch = r + .065; wz = r
    plan = S([(-L, .84), (-L + .10, .925), (-L + .5, .985), (-.6, 1), (.6, 1), (L - .75, .97), (L - .3, .89), (L - .08, .76), (L, .62)]); lo = S([(-L, .42), (-L + .25, .27), (-1, .2), (1, .2), (L - .3, .24), (L, .34)])
    def side(x, z):
        """Half width of the body at a point: bulges at the shoulder, leans in above it."""
        w = W * plan(x); z = np.asarray(z, float); t = np.clip((z - .2) / (belt - .2), 0, 1); a = w * (.925 + .075 * np.sin(np.clip(t * 1.15, 0, 1) * np.pi / 2) - .018 * np.exp(-((t - .62) / .07) ** 2)); u = np.clip((z - belt) / (roofz - belt), 0, 1.2); lean = .20 if kind != "van" else .10
        return np.where(z > belt, a * (1 - .025 * np.minimum(u * 8, 1)) - lean * u ** 1.15 * W, a)
    nx, nu, nt = (92, 17, 9) if lod == 0 else (30, 6, 4); xs = np.unique(np.r_[np.linspace(-L, L, nx), *[w + arch * np.cos(np.linspace(0, np.pi, 13 if lod == 0 else 7)) for w in s["wb"]]]); V, idx = [], []
    for x in xs:
        T, B = float(top(x)), float(lo(x)); rr = min(.10, (T - B) * .3); z = np.linspace(B, T - rr, nu); y = side(x, z)
        for w in s["wb"]:                                                         # wheel arches: lift the lower edge of the body onto the circle
            d = abs(x - w)
            if d < arch: a = wz + math.sqrt(arch ** 2 - d * d); z = np.linspace(max(a, B), T - rr, nu); y = side(x, z) + .012 * np.exp(-((z - a) / .06) ** 2)
        a = np.linspace(0, np.pi / 2, 5)[1:]; yt = float(side(x, T - rr)); cy = yt - rr * .9 + rr * .9 * np.cos(a); cz = T - rr + rr * np.sin(a) * .8; f = np.linspace(1, 0, nt)[1:]; ty = cy[-1] * f; tz = cz[-1] + rr * .2 * (1 - f ** 2) + .012 * (1 - f ** 2)
        V.append(np.c_[np.full(nu + 4 + nt - 1, x), np.r_[y, cy, ty], np.r_[z, cz, tz]])
    V = np.array(V); n, m = V.shape[:2]; k.smooth |= {paint, "car_glass"}
    for sg in (1, -1): q = V.reshape(-1, 3) * [1, sg, 1]; k._add(paint, q, [[i * m + j, (i + 1) * m + j, (i + 1) * m + j + 1, i * m + j + 1][::-sg] for i in range(n - 1) for j in range(m - 1)])
    for e, d in ((0, -1), (-1, 1)):
        q = V[e]; v = list(q * [1, 1, 1]) + list(q * [1, -1, 1]); f = [[j, j + 1, m + j + 1, m + j][::d] for j in range(m - 1)]; k._add(paint, v, f)
    def patch(mat, pts, off=.006, nu=10, nv=4, both=True):
        """A four-cornered patch in (x, z), laid on the body side."""
        p = np.array(pts, float); nu, nv = (nu, nv) if lod == 0 else (3, 1); v = []
        for i in range(nu + 1):
            for j in range(nv + 1): a, b = i / nu, j / nv; q = (p[0] * (1 - a) + p[1] * a) * (1 - b) + (p[3] * (1 - a) + p[2] * a) * b; v.append((q[0], float(side(*q)) + off, q[1]))
        F = [[i * (nv + 1) + j, (i + 1) * (nv + 1) + j, (i + 1) * (nv + 1) + j + 1, i * (nv + 1) + j + 1] for i in range(nu) for j in range(nv)]
        for sg in ((1, -1) if both else (1,)): k._add(mat, [(a, b * sg, c) for a, b, c in v], [f[::-sg] for f in F])
    def over(mat, x0, x1, f0, f1, off=.006, nx=8, ny=10):
        """A patch over the top surface, for windscreens."""
        nx, ny = (nx, ny) if lod == 0 else (3, 2); v = []
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx; f = f0 + (f1 - f0) * i / nx; hw = float(side(x, float(top(x)) - .03)) * f
            for j in range(ny + 1): t = -1 + 2 * j / ny; v.append((x, hw * t, float(top(x)) + off + .012 * (1 - t * t)))
        d = 1 if x1 > x0 else -1; k._add(mat, v, [[i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1][::d] for i in range(nx) for j in range(ny)])
    g = np.array(s["glass"]); c = g.mean(0); patch("trim_black", (g - c) * [1.035, 1.13] + c, .004); xs_ = [0] + [0] * 0
    cut = lambda x, lo_: np.interp(x, [g[0][0], g[1][0]], [g[0][1], g[1][1]]) if lo_ else np.interp(x, [g[3][0], g[2][0]], [g[3][1], g[2][1]])
    P = sorted(s["pil"]); edges = [None] + P + [None]
    for a, b in zip(edges[:-1], edges[1:]): patch("car_glass", [g[0] if a is None else (a + .035, cut(a, 1)), g[1] if b is None else (b - .035, cut(b, 1)), g[2] if b is None else (b - .035, cut(b, 0)), g[3] if a is None else (a + .035, cut(a, 0))], .008)
    a, b = s["front"]; over("trim_black", a + .05, b - .04, .93, .93, .004); over("car_glass", a, b, .89, .86, .009); a, b = s["rear"]
    if kind != "van": over("trim_black", a - .03, b + .04, .9, .9, .004); over("car_glass", a, b, .84, .82, .009)
    if lod == 0:                                                                  # seams, handles, sill, wipers
        t = .007; dz = belt - .02; doors = [g[1][0] - .02] + [p - .0 for p in P[::-1][:1]] + ([g[0][0] + .28] if kind not in ("van",) else [])
        if kind == "van": doors = [1.75, .66, -.65]
        for x in doors: patch("seam", [(x - t, .3), (x + t, .3), (x + t, dz), (x - t, dz)], .003, 1, 8)
        if len(doors) > 1: patch("seam", [(doors[-1], .3), (doors[0], .3), (doors[0], .3 + 2 * t), (doors[-1], .3 + 2 * t)], .003, 12, 1)
        for x in doors[1:]: patch("chrome", [(x + .06, dz - .13), (x + .22, dz - .13), (x + .22, dz - .1), (x + .06, dz - .1)], .022, 2, 1)
        patch("trim_black", [(s["wb"][1] + arch + .02, .2), (s["wb"][0] - arch - .02, .2), (s["wb"][0] - arch - .02, .27), (s["wb"][1] + arch + .02, .27)], .006, 12, 1); hx = float(s["front"][0]) + .1
        over("seam", hx, hx + .012, .95, .95, .003, 1); [k.tube("trim_black", [(s["front"][0] + .03, y, float(top(s["front"][0] + .03)) + .03), (s["front"][0] - .28, y + .42, float(top(s["front"][0] - .28)) + .03)], .008, 4) for y in (-.55, .02)]
    # nose and tail: patches that follow the plan curve around the corner
    def wrap(mat, end, y0, y1, z0, z1, off=.012, ny=8, both=True):
        ny = ny if lod == 0 else 2; sx = np.linspace(L - .9, L, 60) * end; hy = side(sx, (z0 + z1) / 2); v = []
        for i in range(ny + 1):
            y = y0 + (y1 - y0) * i / ny; x = L * end if y < hy[-1] else np.interp(-y, -hy, sx); [v.append((float(x) + off * end, y, z)) for z in (z0, z1)]
        F = [[2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1] for i in range(ny)]
        for sg in ((1, -1) if both else (1,)): k._add(mat, [(a, b * sg, c) for a, b, c in v], [f[::sg * end] for f in F])
    h1 = float(top(L - .12)) - .04; h0 = h1 - .15; yl = W * .86; wrap("head_white", 1, W * .5, yl, h0, h1); wrap("trim_black", 1, W * .47, yl + .02, h0 - .02, h1 + .015, .007); wrap("trim_black", 1, 0, W * .45, h0 - .02, h1 - .01); wrap("trim_black", 1, 0, W * .6, .3, .44); [wrap("chrome", 1, 0, W * .44, z, z + .012, .018) for z in np.linspace(h0, h1 - .03, 4)]
    t1 = min(belt + .02, float(top(-L + .06)) - .03); t0 = t1 - (.16 if kind not in ("van", "suv") else .3); wrap("tail_red", -1, W * (.55 if kind != "van" else .78), W * .925, t0, t1); wrap("trim_black", -1, 0, W * .8, .3, .43); wrap("plate", -1, 0, .26, t0 - .0, t0 + .11, .02); wrap("plate", 1, 0, .26, .45, .56, .02); wrap("seam", -1, 0, W * .86, t0 - .1, t0 - .088, .006)
    k.box("trim_black", -L + .15, -W * .82, .17, L - .2, W * .82, .34); mx = s["glass"][1][0] - .08
    for sg in (1, -1): y = float(side(mx, belt + .08)) * sg; k.obox(paint, (mx, y + sg * .13, belt + .12), (.13, .2, .13), .15 * sg); k.obox("chrome", (mx - .068, y + sg * .13, belt + .12), (.004, .17, .1), .15 * sg)
    if kind == "pickup": k.box("trim_black", -L + .1, -W * .82, 1.145, -1.05, W * .82, 1.16)
    if kind == "van" and lod == 0: patch("trim_black", [(-2.5, .62), (.6, .62), (.6, .7), (-2.5, .7)], .012)
    if sign: k.box("sign_taxi", -.45, -.2, roofz + .02, -.15, .2, roofz + .17)
    for x in s["wb"]:
        for sg in (1, -1): wheel(k, x, sg * (W * .985 - .115), r, sg, lod)
        k.lathe("trim_black", x, wz, [(arch - .005, -W * .9), (arch - .005, W * .9)], 20 if lod == 0 else 8, "y", False)
def wheel(k, x, y, r, sg, lod=0, w=.105, spokes=5):
    n = 28 if lod == 0 else 12; q = r * .66; k.smooth |= {"rubber", "alloy"}; k.lathe("rubber", x, r, [(q, y - sg * w), (r * .95, y - sg * w), (r, y - sg * w * .75), (r, y + sg * w * .75), (r * .95, y + sg * w), (q, y + sg * w)][::sg], n, "y", False); k.lathe("trim_black", x, r, [(q, y - sg * w * .3), (.01, y - sg * w * .3)][::-sg], n, "y", False)
    k.lathe("alloy", x, r, [(q + .012, y + sg * w * 1.0), (q - .02, y + sg * w * 1.02), (q - .025, y - sg * w * .3)][::-sg], n, "y", False); k.lathe("alloy", x, r, [(.06, y + sg * w * .5), (.05, y + sg * w * .82), (.001, y + sg * w * .84)][::sg], 12, "y", False)
    for i in range(spokes * (1 if lod else 2)): a = 2 * math.pi * i / (spokes * (1 if lod else 2)); c, d = math.cos(a), math.sin(a); k.obox("alloy", (x + c * q * .52, y + sg * w * .62, r + d * q * .52), (q * .98, .025, .045), 0, a)
def sedan(k, lod=0): car(k, "sedan", lod)
def taxi(k, lod=0): car(k, "sedan", lod, "paint_yellow", True)
def hatch(k, lod=0): car(k, "hatch", lod)
def suv(k, lod=0): car(k, "suv", lod)
def van(k, lod=0): car(k, "van", lod, "paint_white")
def pickup(k, lod=0): car(k, "pickup", lod)
PREFABS = dict(sedan=sedan, taxi=taxi, hatch=hatch, suv=suv, van=van, pickup=pickup)
