"""Street furniture, plants and small things."""
import math
import numpy as np
TAU = 2 * math.pi
def streetlight(k, lod=0): k.lathe("metal_dark", 0, 0, [(.2, 0), (.2, .5), (.12, .62), (.085, 7.6)], 10); k.tube("metal_dark", [(0, 0, 7.3), (0, -.5, 8.1), (0, -1.6, 8.35), (0, -2.3, 8.3)], .055, 7); k.box("metal_dark", -.17, -2.9, 8.24, .17, -2.05, 8.4); k.box("lamp", -.13, -2.82, 8.2, .13, -2.15, 8.245)
def traffic_light(k, lod=0):
    k.cyl("metal_dark", 0, 0, 0, 6.2, .1, 10); k.tube("metal_dark", [(0, 0, 6), (-3, -3 * .3, 6.25), (-5.4, -5.4 * .3, 6.3)], .06, 7)
    for x, y, z in ((-5.2, -1.6, 5.8), (-2.8, -.86, 5.7), (.24, 0, 2.7)):
        k.box("paint_yellow", x - .17, y - .15, z - .5, x + .17, y + .15, z + .5)
        for i, m in enumerate(("sig_green", "sig_off", "sig_red")): k.lathe(m, x, z - .32 + i * .32, [(.115, y - .16), (.115, y - .153)], 12, "y"); k.lathe("metal_dark", x, z - .32 + i * .32, [(.14, y - .3), (.14, y - .15)], 12, "y", False, .5)
def bin(k, lod=0): k.lathe("metal_dark", 0, 0, [(.24, 0), (.28, .85), (.3, .9), (.3, .95), (.2, 1.05), (.17, 1.05)], 16); [k.tube("metal_dark", [(.27 * math.cos(a), .27 * math.sin(a), .08), (.31 * math.cos(a), .31 * math.sin(a), .85)], .012, 3) for a in np.arange(0, TAU, .39)]
def hydrant(k, lod=0): k.lathe("paint_red", 0, 0, [(.17, 0), (.17, .05), (.11, .07), (.11, .5), (.15, .52), (.15, .57), (.12, .66), (.04, .73), (.04, .78)], 14); [k.lathe("paint_red", 0, .42, [(.055, 0), (.055, .17 * s), (.075, .17 * s), (.075, .21 * s)][::s], 10, "x") for s in (1, -1)]; k.lathe("paint_red", 0, .4, [(.09, -.21), (.09, -.16), (.07, -.16), (.07, 0)], 12, "y")
def utility_box(k, lod=0): k.box("paint_green", -.4, -.22, .08, .4, .22, 1.25); k.box("concrete", -.45, -.27, 0, .45, .27, .08); k.box("metal_dark", -.005, -.225, .12, .005, -.22, 1.2); k.box("metal_galv", .06, -.24, .6, .1, -.22, .75)
def bollard(k, lod=0): k.lathe("metal_dark", 0, 0, [(.1, 0), (.08, .1), (.075, .8), (.09, .84), (.05, .93)], 12)
def bench(k, lod=0): [k.box("wood", -.9, y, .44, .9, y + .09, .48) for y in (-.25, -.13, -.01, .11)]; [k.obox("wood", (0, .27 + i * .03, .62 + i * .13), (1.8, .03, .09), roll=-.2) for i in range(3)]; [k.tube("metal_dark", [(x, -.24, 0), (x, -.24, .43), (x, .22, .43), (x, .34, .95)], .025, 5) or k.tube("metal_dark", [(x, .24, 0), (x, .22, .43)], .025, 5) for x in (-.75, .75)]
def newsbox(k, lod=0): k.box("paint_blue", -.24, -.2, .25, .24, .2, 1.15); k.box("glass", -.19, -.215, .65, .19, -.2, 1.05); [k.box("metal_dark", x, y, 0, x + .04, y + .04, .25) for x in (-.22, .18) for y in (-.18, .14)]
def trashbag(k, lod=0):
    r = k.rng
    for x, y, s in ((0, 0, .36), (.5, .15, .3), (.2, -.4, .27)):
        n, m = 12, 7; v = [(x, y, 0)] + [(x + s * (math.sin(math.pi * (i + .6) / (m + .4)) + r.normal(0, .06)) * math.cos(TAU * j / n), y + s * (math.sin(math.pi * (i + .6) / (m + .4)) + r.normal(0, .06)) * math.sin(TAU * j / n), s * .95 * (1 - math.cos(math.pi * (i + .6) / (m + .4))) * .82) for i in range(m) for j in range(n)] + [(x, y, s * 1.95)]
        k._add("plastic_black", v, [[0, 1 + (j + 1) % n, 1 + j] for j in range(n)] + [[1 + i * n + j, 1 + i * n + (j + 1) % n, 1 + (i + 1) * n + (j + 1) % n, 1 + (i + 1) * n + j] for i in range(m - 1) for j in range(n)] + [[len(v) - 1, 1 + (m - 1) * n + j, 1 + (m - 1) * n + (j + 1) % n] for j in range(n)])
def boxes(k, lod=0):
    r = k.rng; z = 0
    for x, y, s in ((0, 0, .55), (.6, .1, .42), (.05, .05, .4), (-.5, .35, .35)): zz = .55 if x == .05 else 0; k.obox("cardboard", (x, y, zz + s * .36), (s, s * .85, s * .72), r.uniform(-.4, .4)); k.obox("cardboard", (x, y + s * .5, zz + s * .74), (s, s * .3, .008), .1, 0, .5)
def dumpster(k, lod=0): k.box("paint_green", -1.1, -.65, .15, 1.1, .65, 1.3, "u"); k.box("metal_dark", -1.05, -.6, .5, 1.05, .6, .52); [k.box("paint_green", x, -.72, .3, x + .07, -.65, 1.25) for x in (-.9, -.3, .3, .85)]; k.obox("plastic_black", (-.55, .1, 1.42), (1.08, 1.4, .05), roll=-.16); k.obox("plastic_black", (.55, .1, 1.36), (1.08, 1.4, .05), roll=-.05); [k.lathe("rubber", x, .1, [(.1, y), (.1, y + .06)], 10, "y") for x in (-.9, .9) for y in (-.5, .5)]
def manhole(k, lod=0): k.cyl("metal_dark", 0, 0, .002, .012, .36, 24); [k.box("metal_galv", -.3, y, .012, .3, y + .03, .017) for y in np.arange(-.24, .25, .1)]
def railing(k, lod=0): [k.cyl("metal_dark", x, 0, 0, 1.1, .045, 8) for x in (-4.5, -1.5, 1.5)]; [k.tube("metal_dark", [(-4.5, 0, z), (4.5, 0, z)], .026, 6) for z in (.3, .7, 1.08)]
def barrier(k, lod=0):
    """Concrete road block with warning stripes."""
    q = [(-.3, 0), (.3, 0), (.3, .12), (.13, .36), (.09, .84), (-.09, .84), (-.13, .36), (-.3, .12)]; n = 8; v = [(x, y, z) for x in (-1.5, 1.5) for y, z in q]; k._add("concrete", v, [[i, (i + 1) % n, n + (i + 1) % n, n + i][::-1] for i in range(n)] + [list(range(n)), list(range(n, 2 * n))[::-1]])
    for s in (-1, 1):
        for i in range(7): x = -1.3 + i * .38; q = [(x, s * .142, .4), (x + .17, s * .142, .4), (x + .28, s * .102, .8), (x + .11, s * .102, .8)]; k.quad("reflect_red", *q[::-s])
def barrel(k, lod=0): k.lathe("rubber", 0, 0, [(.36, 0), (.36, .07), (.3, .09)], 18); k.lathe("reflect_red", 0, 0, [(.29, .08), (.27, .42), (.25, .44), (.24, .74), (.22, .76), (.2, .98), (.1, 1.02)], 18); [k.lathe("reflect_white", 0, 0, [(a + .006, z), (a - .008, z + .13)], 18, caps=False) for a, z in ((.283, .22), (.248, .54), (.226, .8))]
def lighttower(k, lod=0):
    """A builder's flood lamp on a trailer, still running."""
    k.box("paint_yellow", -.9, -.55, .45, .9, .55, 1.25); k.box("metal_dark", -1.3, -.5, .35, 1.5, .5, .45); [k.lathe("rubber", x, .3, [(.3, y), (.3, y + .16)], 14, "y") for x in (-.3,) for y in (-.72, .56)]; k.cyl("metal_galv", 0, 0, 1.2, 8.2, .06, 8); k.box("metal_dark", -.9, -.05, 8.1, .9, .05, 8.2)
    for x in (-.66, -.22, .22, .66): k.obox("metal_dark", (x, -.02, 8.45), (.40, .16, .34), 0, 0, -.25); k.obox("flood", (x, -.115, 8.43), (.34, .012, .28), 0, 0, -.25)
def litter(k, lod=0):
    r = k.rng
    for i in range(34):
        x, y, a = r.uniform(-4, 4), r.uniform(-4, 4), r.uniform(0, 6.3); s = .035 + .13 * r.random() ** 2.2; t = r.random(); n = 4
        if t < .72: g = [(-1, -1), (0, -1), (1, -1), (-1, 1), (0, 1), (1, 1)]; v = [(x + s * (p * math.cos(a) - q * .7 * math.sin(a)), y + s * (p * math.sin(a) + q * .7 * math.cos(a)), .012 + abs(r.normal(0, s * .22))) for p, q in g]; k._add("paper" if t < .5 else "cardboard", v, [[0, 1, 4, 3], [1, 2, 5, 4]])
        elif t < .85: k.tube(["glass", "paint_red", "paint_blue"][int(r.integers(3))], [(x, y, .033), (x + .13 * math.cos(a), y + .13 * math.sin(a), .033)], .033, 8)
        else: k.obox("concrete", (x, y, .02), (s * .5, s * .4, s * .35), a, .3)
def flare(k, lod=0): k.tube("paint_red", [(0, 0, .02), (.2, 0, .02)], .016, 7); k.lathe("flare", .23, 0, [(.004, .0), (.03, .03), (.018, .07), (.002, .12)], 8)
def tree(k, h=8, seed=0, leaf="leaf", spread=.55, n_leaf=1, bark="bark", trunk=.16, size=.34, lod=0, start=.32, per=7):
    r = np.random.default_rng(seed); tips = []
    def grow(p, d, L, rad, lv):
        pts = [p]; seg = 5 if lv < 2 else 3
        for i in range(seg): d = d + r.normal(0, .11 + .05 * lv, 3) + np.array([0, 0, .06]); d /= np.linalg.norm(d); p = p + d * L / seg; pts.append(p)
        if lv < (3 if lod == 0 else 2) or lv == 0: k.tube(bark, pts, rad, max(3, 9 - lv * 2 - lod * 2), rad * .55, lv == 0)
        if lv >= 3: tips.extend(pts[1:]); return
        if lv == 2: tips.extend(pts[2:])
        for i in range((6, 4, 4)[lv]):
            t = r.uniform(start if lv == 0 else .3, 1); q = pts[min(seg, int(t * seg) + 1)]; a = r.uniform(0, TAU); s = np.array([math.cos(a), math.sin(a), 0]); e = d * (1 - spread) + s * (spread + .25); e /= np.linalg.norm(e); grow(np.array(q), e, L * r.uniform(.55, .75), rad * (.5 - .04 * lv), lv + 1)
    grow(np.array([0, 0, -.1]), np.array([0, 0, 1.]), h * .55, trunk, 0); v, f, uv = [], [], []
    for p in tips[::1 + lod]:
        for _ in range(per * n_leaf):
            c = p + r.normal(0, .30, 3); a, b = r.normal(size=3), r.normal(size=3); a /= np.linalg.norm(a); b -= a * a.dot(b); b /= np.linalg.norm(b); s = size * r.uniform(.6, 1.2) * (1 + .6 * lod); o = len(v); v += [c - a * s * .5, c + b * s * .32, c + a * s * .5, c - b * s * .32]; f.append([o, o + 1, o + 2, o + 3]); uv.append([(0, .5), (.5, 1), (1, .5), (.5, 0)])
    if f: k._add(leaf, v, f, uv)
def street_tree(k, lod=0): tree(k, 9.5, 21, spread=.52, lod=lod, size=.27, per=6); k.box("dirt", -.7, -.7, 0, .7, .7, .02, "d"); [k.lathe("metal_dark", 0, 0, [(.9, .03), (.93, .03)], 4, caps=False)]
def broadleaf(k, lod=0): tree(k, 11, 5, spread=.6, lod=lod, size=.38, trunk=.24, per=6, start=.25)
def pine(k, lod=0):
    r = np.random.default_rng(3); H = 15; k.cyl("bark", 0, 0, -.5, H, .2, max(3, 8 - lod * 3), .02); v, f, uv = [], [], []; z = 2.4
    while z < H - .2:
        R = 3.1 * (1 - z / H) ** .85 + .15; n = (9, 5, 4)[min(lod, 2)]
        for i in range(n):
            a = TAU * i / n + r.uniform(-.3, .3) + z * 2; L = R * r.uniform(.8, 1.1); c, s = math.cos(a), math.sin(a); m = (4, 2, 1)[min(lod, 2)]; w = (.34 + .22 * (lod > 1)) * L + .16
            for j in range(m):
                for g in (-1, 1): t0, t1 = j / m, (j + 1) / m; o = len(v); dz = lambda t: z - L * .42 * t + L * .13 * t * t; v += [(c * L * t0, s * L * t0, dz(t0)), (c * L * t1, s * L * t1, dz(t1)), (c * L * (t1 - .1) - g * s * w * (1 - t1 * .75), s * L * (t1 - .1) + g * c * w * (1 - t1 * .75), dz(t1) - .22), (c * L * (t0 - .05) - g * s * w * (1 - t0 * .6), s * L * (t0 - .05) + g * c * w * (1 - t0 * .6), dz(t0) - .2)]; f.append([o, o + 1, o + 2, o + 3]); uv.append([(0, t0), (0, t1), (1, t1), (1, t0)])
        z += (.42, .9, 2.0)[min(lod, 2)]
    k._add("needles", v, f, uv)
def shrub(k, lod=0): tree(k, 1.6, 8, spread=.8, lod=lod, size=.2, trunk=.03, per=3, start=.05)
def dry_shrub(k, lod=0): tree(k, 1.1, 9, "leaf_dry", .85, lod=lod, size=.1, trunk=.025, per=2, start=.05)
def _tuft(k, mat, seed, n, h, lod):
    r = np.random.default_rng(seed); v, f = [], []
    for i in range(n if lod == 0 else n // 3):
        a, q = r.uniform(0, TAU), r.uniform(0, .34) ** 1.0; x, y = q * math.cos(a), q * math.sin(a); H = h * r.uniform(.45, 1.1); b = r.uniform(0, TAU); l = H * r.uniform(.15, .7); w = r.uniform(.004, .009) * (1 + 2 * lod); c, d = math.cos(b), math.sin(b); o = len(v)
        for t, s in ((0, 1), (.5, .8), (1, .12)): e = (x + c * l * t * t, y + d * l * t * t, H * (t - .22 * t * t * l / H) - .03); v += [(e[0] - d * w * s, e[1] + c * w * s, e[2]), (e[0] + d * w * s, e[1] - c * w * s, e[2])]
        f += [[o, o + 1, o + 3, o + 2], [o + 2, o + 3, o + 5, o + 4]]
    k._add(mat, v, f)
def grass_tuft(k, lod=0): _tuft(k, "leaf", 1, 90, .34, lod)
def dry_tuft(k, lod=0): _tuft(k, "leaf_dry", 2, 80, .5, lod)
def wheat(k, lod=0): _tuft(k, "crop", 3, 70, .98, lod)
def cactus(k, lod=0): k.lathe("cactus", 0, 0, [(.2, -.2), (.24, .5), (.23, 3), (.16, 3.4), (.02, 3.55)], 12); [k.tube("cactus", [(0, 0, z), (s * .55, .1, z + .05), (s * .72, .1, z + .4), (s * .74, .1, z + h)], .13, 9, .1) for s, z, h in ((1, 1.3, 1.5), (-1, 1.8, 1.1))]
def boulder(k, lod=0):
    r = np.random.default_rng(4); n, m = (18, 11) if lod == 0 else (9, 6); ax = r.normal(size=(14, 3)); ax /= np.linalg.norm(ax, axis=1)[:, None]; cut = r.uniform(.62, 1, 14); v = []
    for i in range(m + 1):
        for j in range(n): t, a = math.pi * i / m, TAU * j / n; d = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)]); q = ax @ d; R = min(1.1, float(np.min(np.where(q > .05, cut / np.maximum(q, .05), 9)))); v.append(d * R * np.array([1.2, 1, .8]) + [0, 0, .35])
    k._add("rock", v, [[i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n] for i in range(m) for j in range(n)])
PREFABS = {n: f for n, f in list(globals().items()) if callable(f) and n not in ("tree", "_tuft")}
