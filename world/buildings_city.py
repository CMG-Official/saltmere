"""Downtown prefabs. Each function fills a Kit; the origin is the middle of the footprint at pavement level, front faces -y."""
import math
import numpy as np
from config import CITY
GOODS = ["paint_red", "paint_yellow", "paint_green", "paint_white", "cardboard", "paint_blue"]

def shop(k, P, u0, u1, h, kind, wall="metal_dark", deep=6.5, lod=0, awn=None, door=.72):
    """A ground-floor shop you can walk into: glazed front, open doorway, lit room, shelves, counter, neon shape above."""
    r, w = k.rng, u1 - u0; dl = u0 + w * door; dr = dl + 1.25; g0, g1, top = .55, h - .95, h - .75
    k.slab(wall, P, u0, u0 + .28, 0, h, -.3, .06); k.slab(wall, P, u1 - .28, u1, 0, h, -.3, .06); k.slab(wall, P, u0, u1, top, h, -.3, .16); k.slab(wall, P, u0 + .28, dl, 0, g0, -.12, .02); k.slab(wall, P, dr, u1 - .28, 0, g0, -.12, .02)
    for a, b in ((u0 + .28, dl), (dr, u1 - .28)):
        if b - a < .3: continue
        k.quad("glass", P(a, -.05, g0), P(b, -.05, g0), P(b, -.05, top), P(a, -.05, top)); n = max(1, round((b - a) / 1.7))
        for i in range(n + 1): x = a + (b - a) * i / n; k.slab(wall, P, x - .035, x + .035, g0, top, -.1, .02, True)
        k.slab(wall, P, a, b, g1 - .03, g1 + .04, -.1, .01, False)
    k.slab(wall, P, dl, dr, 2.25, 2.33, -.1, .02, False); k.quad("glass", P(dl, -.05, 2.33), P(dr, -.05, 2.33), P(dr, -.05, top), P(dl, -.05, top))
    d = -.14; b = -deep; c = h - .35                                       # the room
    k.quad("floor_tile", P(u0 + .1, d, .02), P(u1 - .1, d, .02), P(u1 - .1, b, .02), P(u0 + .1, b, .02)); k.quad("interior", P(u0 + .1, b, .02), P(u1 - .1, b, .02), P(u1 - .1, b, c), P(u0 + .1, b, c)); k.quad("interior", P(u0 + .1, d, 0), P(u0 + .1, b, 0), P(u0 + .1, b, c), P(u0 + .1, d, c))
    k.quad("interior", P(u1 - .1, b, 0), P(u1 - .1, d, 0), P(u1 - .1, d, c), P(u1 - .1, b, c)); k.quad("interior", P(u0 + .1, b, c), P(u1 - .1, b, c), P(u1 - .1, d, c), P(u0 + .1, d, c))
    lamp = dict(pharmacy="ceil_cool", grocer="ceil_cool", cafe="ceil_warm", bar="ceil_warm", garage="ceil_cool")[kind]
    for x in np.arange(u0 + 1.4, u1 - .8, 2.6):
        for o in (-1.8, -4.4): k.slab(lamp, P, x - .55, x + .55, c - .06, c - .02, o - .14, o + .14)
    if lod < 2:
        if kind in ("grocer", "pharmacy"):
            rows = [(b + .02, b + .45, u0 + .4, u1 - .4)] + [(o - .42, o + .02, u0 + 1, dl - .5) for o in (-1.6, -3.3)]
            for o0, o1, a, e in rows:
                for lv in range(4 if o0 == b + .02 else 3):
                    z = .25 + lv * .48; k.slab("metal_galv", P, a, e, z - .03, z, o0, o1)
                    if lod: k.slab(GOODS[int(r.integers(6))], P, a + .05, e - .05, z, z + .3, o0 + .05, o1 - .03); continue
                    x = a + .04
                    while x < e - .3: q = r.uniform(.12, .34); k.slab(GOODS[int(r.integers(6))], P, x, x + q * .9, z, z + r.uniform(.14, .36), o0 + .05, o1 - .03 - r.uniform(0, .1)); x += q
        else:
            for x in np.arange(u0 + 1.4, dl - .4, 1.9): t = P(x, -1.7, 0); k.cyl("wood", t[0], t[1], .72, .77, .36, 14); k.cyl("metal_dark", t[0], t[1], .02, .72, .035, 6); [k.cyl("metal_dark", *P(x + s * .62, -1.7, 0)[:2], .02, .46, .17, 10) for s in (-1, 1)]
            for i in range(26): x = r.uniform(u0 + .7, u1 - .9); z = 1.35 + .4 * int(r.integers(3)); t = P(x, b + .2, 0); k.cyl(["glass", "paint_green", "win_warm", "paint_red"][int(r.integers(4))], t[0], t[1], z, z + .27, .04, 7)
            for z in (1.32, 1.72, 2.12): k.slab("wood", P, u0 + .5, u1 - .6, z, z + .03, b, b + .3)
        for u, g in ((u0 + .1, 1), (u1 - .1, -1)):                             # end walls: panelling, a rail and framed pictures
            q = lambda m, a, b, z0, z1, t: k.quad(m, *[P(u + g * t, o, z) for o, z in ((a, z0), (b, z0), (b, z1), (a, z1))][::1 if g > 0 else -1]); q("wood", d, b, .02, 1.02, .02); q("trim_black", d, b, 1.02, 1.07, .03)
            for i, o in enumerate(np.arange(-1.1, b + .8, -1.35)): h_ = .32 + .12 * (i % 2); q("trim_black", o + .36, o - .36, 1.72 - h_, 1.72 + h_, .025); q("paper", o + .33, o - .33, 1.75 - h_, 1.69 + h_, .03); q(GOODS[int(r.integers(6))], o + .22, o - .2, 1.6, 1.62 + h_ * .7, .034); q(GOODS[int(r.integers(6))], o + .02, o - .26, 1.5, 1.72, .037)
        k.slab("wood", P, dr - .2 if dr + 1.2 < u1 else u0 + .8, min(dr + 2.4, u1 - .5) if dr + 1.2 < u1 else u0 + 3.2, .02, 1.02, b + 1.1, b + 1.7)
    if awn:                                                                # striped canopy
        n = max(4, int(w / .5)); o = 1.35; z0, z1 = top - .1, top - .62
        for i in range(n): a, e = u0 + w * i / n, u0 + w * (i + 1) / n; m = awn if i % 2 else "paint_white"; k.quad(m, P(a, o, z1), P(e, o, z1), P(e, .1, z0), P(a, .1, z0)); k.quad(m, P(a, .1, z0 - .01), P(e, .1, z0 - .01), P(e, o, z1 - .01), P(a, o, z1 - .01)); k.quad(m, P(a, o, z1 - .2), P(e, o, z1 - .2), P(e, o, z1), P(a, o, z1)); k.quad(m, P(e, o - .01, z1 - .2), P(a, o - .01, z1 - .2), P(a, o - .01, z1), P(e, o - .01, z1))
    neon(k, P, (u0 + u1) / 2 - w * .18, h + .55 if not awn else h + .6, kind)

def neon(k, P, u, z, kind):
    """Signs are shapes, never words, so pictures stay free of text."""
    def rod(pts, m, r=.035): k.tube(m, [P(a + u, .3, b + z) for a, b in pts], r, 6)
    if kind == "pharmacy":
        s = .55; a = .19; q = [(-a, -s), (a, -s), (a, -a), (s, -a), (s, a), (a, a), (a, s), (-a, s), (-a, a), (-s, a), (-s, -a), (-a, -a), (-a, -s)]; rod(q, "neon_red", .045); rod([(x * .55, y * .55) for x, y in q], "neon_red", .03)
    elif kind == "cafe": rod([(-.42, .3), (-.36, -.2), (-.2, -.36), (.2, -.36), (.36, -.2), (.42, .3), (-.42, .3)], "neon_amber"); rod([(.4, .2), (.66, .14), (.62, -.12), (.35, -.16)], "neon_amber"); [rod([(x, .42), (x + .07, .54), (x - .05, .66), (x + .04, .8)], "neon_white", .024) for x in (-.18, .1)]
    elif kind == "bar": rod([(-.4, .5), (0, 0), (.4, .5), (-.4, .5)], "neon_teal"); rod([(0, 0), (0, -.5)], "neon_teal"); rod([(-.24, -.5), (.24, -.5)], "neon_teal"); rod([(.1, .3), (.5, .85)], "neon_red", .026)
    elif kind == "grocer": rod([(.42 * math.cos(t) * (1 + .12 * math.cos(2 * t)), .42 * math.sin(t)) for t in np.linspace(0, 6.283, 22)], "neon_green"); rod([(0, .42), (.06, .62)], "neon_amber"); rod([(.06, .55), (.3, .72), (.36, .6), (.06, .55)], "neon_green", .026)
    else: rod([(.45 * math.cos(t), .45 * math.sin(t)) for t in np.linspace(0, 6.283, 20)], "neon_amber"); rod([(.2 * math.cos(t), .2 * math.sin(t)) for t in np.linspace(0, 6.283, 14)], "neon_white", .026)
    x0 = [P(u + a, 0, z) for a in (-.3, .3)]; [k.tube("metal_dark", [q, P(u + a, .3, z)], .02, 4) for q, a in zip(x0, (-.3, .3))]

def roof(k, w, d, z, lod=0, tank=False, par=.9, wall="brick_dark", ac=3):
    r = k.rng; k.quad("roof_gravel", (-w / 2, -d / 2, z), (w / 2, -d / 2, z), (w / 2, d / 2, z), (-w / 2, d / 2, z)); t = .28
    for a in ((-w / 2, -d / 2, w / 2, -d / 2 + t), (-w / 2, d / 2 - t, w / 2, d / 2), (-w / 2, -d / 2 + t, -w / 2 + t, d / 2 - t), (w / 2 - t, -d / 2 + t, w / 2, d / 2 - t)): k.box(wall, a[0], a[1], z, a[2], a[3], z + par, "d"); k.box("concrete", a[0] - .03, a[1] - .03, z + par, a[2] + .03, a[3] + .03, z + par + .08)
    k.box(wall, w * .1, d * .05, z, w * .1 + 3, d * .05 + 3.4, z + 2.7, "d"); k.box("metal_dark", w * .1 + .9, d * .05 - .03, z, w * .1 + 1.9, d * .05, z + 2.1)
    if lod > 1: return
    for i in range(ac): x, y = r.uniform(-w / 2 + 1.5, w * .05 - .5), r.uniform(-d / 2 + 1.5, d / 2 - 2.5); k.box("metal_galv", x, y, z + .25, x + 1.3, y + 1.1, z + 1.25); k.cyl("metal_dark", x + .65, y + .55, z + 1.25, z + 1.33, .42, 12); [k.box("metal_dark", x + a, y + .1, z, x + a + .08, y + 1, z + .25) for a in (.1, 1.1)]
    for i in range(3): x, y = r.uniform(-w / 2 + 1, w / 2 - 1), r.uniform(-d / 2 + 1, d / 2 - 1); k.cyl("metal_galv", x, y, z, z + r.uniform(.6, 1.5), .08, 7)
    if tank:
        x, y = -w * .22, d * .2; [k.tube("metal_dark", [(x + a, y + b, z), (x + a * .9, y + b * .9, z + 2.6)], .07, 5) for a in (-1.1, 1.1) for b in (-1.1, 1.1)]; k.cyl("wood", x, y, z + 2.6, z + 5.4, 1.5, 18); k.lathe("metal_dark", x, y, [(1.65, z + 5.4), (.02, z + 6.5)], 18); [k.lathe("metal_dark", x, y, [(1.53, z + q), (1.53, z + q + .06)], 18) for q in (3, 3.8, 4.7)]
    x, y = w * .32, -d * .2; k.tube("metal_dark", [(x, y, z), (x, y, z + 4.2)], .035, 5); [k.tube("metal_dark", [(x - .6, y, z + q), (x + .6, y, z + q)], .018, 4) for q in (3.1, 3.5, 3.9)]

def escape(k, P, u, z0, floors, fh, w=3.4):
    """An iron fire escape down the front."""
    for f in range(floors):
        z = z0 + f * fh; k.slab("metal_dark", P, u, u + w, z, z + .05, .05, 1.15); a, b = (u + .5, u + w - .7) if f % 2 else (u + w - .7, u + .5)
        for o in (.05, 1.15): k.tube("metal_dark", [P(u, o, z + 1), P(u + w, o, z + 1)], .022, 4)
        for x in np.arange(u, u + w + .01, .28): k.tube("metal_dark", [P(x, 1.15, z), P(x, 1.15, z + 1)], .011, 3, caps=False)
        for x in (u, u + w): k.tube("metal_dark", [P(x, .05, z + 1), P(x, 1.15, z + 1)], .022, 4); k.tube("metal_dark", [P(x, .02, z - .9), P(x, 1.05, z)], .03, 4)
        if f < floors - 1:
            for o in (.3, .85): k.tube("metal_dark", [P(a, o, z + .05), P(b, o, z + fh)], .028, 4)
            for i in range(11): t = (i + .5) / 11; k.slab("metal_dark", P, a + (b - a) * t - .12, a + (b - a) * t + .12, z + fh * t, z + fh * t + .025, .3, .85, False)

def walkup(k, lod, name, wall, floors, cols, kinds, fe=False, trim="limestone", awn=None, tank=True, fh=3.35, gh=4.1):
    w, d = CITY[name][:2]; P = {s: k.face(s, w, d) for s in "fblr"}; n = len(kinds)
    for i, kd in enumerate(kinds): shop(k, P["f"], w * i / n, w * (i + 1) / n, gh, kd, ["metal_dark", "paint_green", "paint_red"][i % 3], lod=lod, awn=awn if i == 0 else None)
    z1 = gh + floors * fh; k.slab(trim, P["f"], 0, w, gh, gh + .22, 0, .2)
    k.windows(wall, P["f"], w, gh + .2, floors, fh, cols, 1.15, 1.85, .75, trim=trim, margin=.7, lod=lod, ac=.16, lit=(.24, .05))
    k.quad(wall, P["b"](0, 0, 0), P["b"](w, 0, 0), P["b"](w, 0, gh), P["b"](0, 0, gh)); k.windows(wall, P["b"], w, gh, floors, fh, max(2, cols - 1), 1., 1.5, .9, lod=lod, margin=.8, ac=.2, lit=(.2, .04)); k.box("metal_dark", w / 2 - 3, d / 2, 0, w / 2 - 1.9, d / 2 + .05, 2.2)
    for s in "lr": k.quad(wall, P[s](0, 0, 0), P[s](d, 0, 0), P[s](d, 0, z1 + .2), P[s](0, 0, z1 + .2))
    k.quad(wall, P["f"](0, 0, z1 + .2), P["f"](w, 0, z1 + .2), P["f"](w, 0, z1 + 1.1), P["f"](0, 0, z1 + 1.1)); k.cornice(trim if fe else "metal_dark", P["f"], w, z1 + .15, .55, .95, lod == 0); roof(k, w, d, z1 + .2, lod, tank, .9, wall)
    if fe and lod < 2: escape(k, P["f"], w * .5 - 1.7, gh + .9, floors, fh)
    if lod < 2: k.tube("metal_galv", [P["f"](.25, .1, 0), P["f"](.25, .1, z1)], .055, 6); [k.tube("plastic_black", [P["b"](u, .05, gh), P["b"](u, .05, z1)], .02, 4) for u in (.5, w - .4)]

def walkup_a(k, lod=0): walkup(k, lod, "walkup_a", "brick_red", 4, 4, ["cafe", "grocer"], True, awn="paint_green")
def walkup_b(k, lod=0): walkup(k, lod, "walkup_b", "brick_dark", 5, 5, ["pharmacy"], False, "concrete", None, True)
def walkup_c(k, lod=0): walkup(k, lod, "walkup_c", "plaster", 3, 3, ["bar"], False, "limestone", "paint_red", False, 3.5)
def corner_store(k, lod=0):
    walkup(k, lod, "corner_store", "brick_red", 2, 5, ["grocer"], False, "limestone", "paint_green", True, 3.4, 4.4)

def office(k, lod, name, wall, floors, cols, fh, ww, wh, trim=None, base="limestone", lit=(.12, .3)):
    w, d = CITY[name][:2]; gh = 5.2
    for s in "fblr":
        L = w if s in "fb" else d; P = k.face(s, w, d); c = cols if s in "fb" else max(3, round(cols * d / w)); k.windows(wall, P, L, gh, floors, fh, c, ww, wh, .85, trim=trim, lit=lit, lod=lod, cross=False, margin=.4)
        if s == "f": lobby(k, P, L, gh, base, lod)
        else: k.windows(base, P, L, 0, 1, gh, c, 1.7, 2.6, 1.1, lit=(.3, .2), lod=lod, cross=False)
        k.slab(base, P, 0, L, gh - .1, gh + .35, 0, .22); k.cornice(base, P, L, gh + floors * fh - .1, .4, .8, False)
        if lod == 0:
            for c_ in range(c + 1): u = .4 + (L - .8) * c_ / c; k.slab(wall, P, u - .22, u + .22, gh + .35, gh + floors * fh, 0, .18)
    roof(k, w, d, gh + floors * fh, lod, False, 1.1, wall, 6)
def lobby(k, P, L, h, base, lod):
    m = L / 2; k.quad(base, P(0, 0, 0), P(m - 5, 0, 0), P(m - 5, 0, h), P(0, 0, h)); k.quad(base, P(m + 5, 0, 0), P(L, 0, 0), P(L, 0, h), P(m + 5, 0, h)); k.slab(base, P, m - 5, m + 5, h - .9, h, -.3, .0); k.slab("metal_dark", P, m - 5.4, m + 5.4, h - 1.35, h - 1.1, 0, 2.6); k.slab("ceil_warm", P, m - 4.8, m + 4.8, h - 1.38, h - 1.355, 2.2, 2.32)
    k.quad("floor_tile", P(m - 5, 0, .02), P(m + 5, 0, .02), P(m + 5, -7, .02), P(m - 5, -7, .02)); k.quad("marble", P(m - 5, -7, 0), P(m + 5, -7, 0), P(m + 5, -7, h), P(m - 5, -7, h)); k.quad("interior", P(m - 5, -7, h - .4), P(m + 5, -7, h - .4), P(m + 5, 0, h - .4), P(m - 5, 0, h - .4))
    k.quad("marble", P(m - 5, 0, 0), P(m - 5, -7, 0), P(m - 5, -7, h), P(m - 5, 0, h)); k.quad("marble", P(m + 5, -7, 0), P(m + 5, 0, 0), P(m + 5, 0, h), P(m + 5, -7, h)); k.slab("wood", P, m - 2, m + 2, 0, 1.1, -5.6, -4.8)
    for x in (-3, 0, 3): k.slab("ceil_warm", P, m + x - .7, m + x + .7, h - .46, h - .42, -4, -3.6)
    for x in (-5, -2.6, -1.1, 1.1, 2.6, 5): k.slab("metal_dark", P, m + x - .05, m + x + .05, 0, h - .9, -.12, .0)
    for a, b in ((-5, -2.6), (-2.6, -1.1), (1.1, 2.6), (2.6, 5)): k.quad("glass", P(m + a, -.06, 0), P(m + b, -.06, 0), P(m + b, -.06, h - .9), P(m + a, -.06, h - .9))
def office_a(k, lod=0): office(k, lod, "office_a", "limestone", 10, 8, 3.6, 1.7, 1.9, None, "marble")
def office_b(k, lod=0): office(k, lod, "office_b", "concrete", 14, 7, 3.75, 3.2, 1.75, None, "concrete_dark", (.1, .36))

def tower_glass(k, lod=0):
    w, d = CITY["tower_glass"][:2]; fh, gh, n = 3.9, 7., 30
    for s in "fblr":
        L = w if s in "fb" else d; P = k.face(s, w, d); c = 16 if s in "fb" else 12
        k.windows("metal_dark", P, L, gh, n, fh, c, L / c - .12, fh - .75, .5, .06, lit=(.05, .3), lod=1, cross=False); (lobby(k, P, L, gh, "marble", lod) if s == "f" else k.windows("marble", P, L, 0, 1, gh, 6, 3, 4.6, 1, lit=(.5, .3), lod=lod, cross=False))
        if lod == 0:
            for i in range(c + 1): k.slab("metal_galv", P, L * i / c - .045, L * i / c + .045, gh, gh + n * fh, 0, .2)
        for f in range(0, n + 1, 10): k.slab("metal_dark", P, 0, L, gh + f * fh - .4, gh + f * fh + .5, 0, .3)
    z = gh + n * fh; roof(k, w, d, z, lod, False, 2.2, "metal_dark", 6); k.box("metal_dark", -7, -5, z, 7, 5, z + 5, "d"); k.tube("metal_galv", [(0, 0, z + 5), (0, 0, z + 21)], .28, 8, .05); k.lathe("beacon_red", 0, 0, [(.05, z + 21), (.2, z + 21.15), (.05, z + 21.4)], 8)
def tower_deco(k, lod=0):
    w, d = CITY["tower_deco"][:2]; z, fh = 6., 3.7
    for i, (sc, fl) in enumerate(((1, 9), (.8, 10), (.58, 5))):
        W, D = w * sc, d * sc
        for s in "fblr":
            L = W if s in "fb" else D; P = k.face(s, W, D); c = max(3, round(L / 2.7)); k.windows("limestone" if i else "brick_dark", P, L, z, fl, fh, c, 1.3, 2.2, .7, trim="limestone" if lod == 0 and i == 0 else None, lit=(.24, .07), lod=lod, cross=lod == 0)
            if i == 0: (lobby(k, P, L, 6, "limestone", lod) if s == "f" else k.windows("limestone", P, L, 0, 1, 6, max(3, c // 2), 2, 3.6, 1.2, lit=(.4, .2), lod=lod))
            if lod == 0:
                for c_ in range(c + 1): u = L * c_ / c; k.slab("limestone", P, max(0, u - .2), min(L, u + .2), z, z + fl * fh + .9, 0, .24)
            k.cornice("limestone", P, L, z + fl * fh - .3, .35, .9, False)
        z += fl * fh; roof(k, W, D, z, 2, False, 1., "limestone")
    for r, h in ((5.2, 3), (3.6, 3), (2., 3)): k.box("limestone", -r, -r * .8, z, r, r * .8, z + h, "d"); z += h
    k.lathe("copper", 0, 0, [(1.9, z), (1.3, z + 3), (.35, z + 7), (.08, z + 14)], 8); k.lathe("beacon_red", 0, 0, [(.05, z + 14), (.22, z + 14.2), (.05, z + 14.5)], 8)
def tower_slab(k, lod=0):
    w, d = CITY["tower_slab"][:2]; fh, n, gh = 3., 27, 4.5
    for s in "fb":
        P = k.face(s, w, d); k.windows("concrete", P, w, gh, n, fh, 10, 2.1, 1.7, .8, lit=(.3, .08), lod=lod, cross=False)
        if lod < 2:
            for f in range(n):
                for u in (1, 4, 6, 9): x = w * u / 10; z = gh + f * fh; k.slab("concrete", P, x - 1.5, x + 1.5, z - .08, z + .06, 0, 1.25); k.slab("glass" if f % 3 else "paint_white", P, x - 1.5, x + 1.5, z + .06, z + 1.02, 1.2, 1.25)
        (lobby(k, P, w, gh, "concrete_dark", lod) if s == "f" else k.windows("concrete_dark", P, w, 0, 1, gh, 6, 2, 2, 1.4, lod=lod))
    for s in "lr": P = k.face(s, w, d); k.windows("concrete", P, d, 0, n, (n * fh + gh) / n, 3, .9, 1.2, 1, lit=(.4, .1), lod=max(lod, 1), cross=False)
    roof(k, w, d, gh + n * fh, lod, True, 1.2, "concrete")

def mall(k, lod=0):
    w, d, h = 70, 50, 15
    for s in "fblr":
        L = w if s in "fb" else d; P = k.face(s, w, d); n = int(L / 10)
        for i in range(n):
            a, b = L * i / n, L * (i + 1) / n
            if s in "fb": shop(k, P, a, b, 5, ["cafe", "grocer", "pharmacy", "bar", "garage", "grocer", "cafe"][i % 7], "metal_dark", lod=max(lod, 1), awn=None)
            else: k.quad("concrete", P(a, 0, 0), P(b, 0, 0), P(b, 0, 5), P(a, 0, 5))
        k.windows("concrete", P, L, 5, 2, 5, n * 2, 4.2, 3.4, .8, lit=(.6, .3), lod=lod, cross=False); k.slab("paint_white", P, 0, L, 4.9, 5.3, 0, .5); k.slab("neon_white", P, 1, L - 1, 5.32, 5.38, .3, .36)
    k.quad("roof_gravel", (-w / 2, -d / 2, h), (w / 2, -d / 2, h), (w / 2, d / 2, h), (-w / 2, d / 2, h)); k.box("glass", -22, -7, h, 22, 7, h + 3, "d"); [k.box("metal_galv", x, 12, h, x + 4, 17, h + 2.4) for x in (-28, -20, 10, 20)]
def park(k, lod=0):
    r = k.rng; k.box("grass", -35, -26.5, 0, 35, 26.5, .06, "d"); [k.obox("pavement", (0, 0, .07), (88, 3, .04), a) for a in (.62, -.62)]; k.cyl("pavement", 0, 0, .05, .1, 9, 40); k.lathe("limestone", 0, 0, [(5, .1), (5, .7), (4.5, .7), (4.5, .3)], 40, caps=False); k.cyl("water_pool", 0, 0, .1, .52, 4.6, 40); k.lathe("limestone", 0, 0, [(.7, .2), (.35, 1.4), (1.8, 2.1), (1.9, 2.3), (.3, 2.2), (.2, 3.2), (.9, 3.6), (.05, 3.7)], 24)
    for a in range(8): t = a * math.pi / 4 + .39; k.obox("wood", (7.4 * math.cos(t), 7.4 * math.sin(t), .5), (.5, 1.8, .06), t); k.obox("metal_dark", (7.4 * math.cos(t), 7.4 * math.sin(t), .28), (.4, 1.6, .4), t)
def building_site(k, lod=0):
    """A tower going up: slabs, columns, scaffold, tower crane. It grows with the game's calendar."""
    k.box("dirt", -35, -26.5, 0, 35, 26.5, .1, "d")
    for f in range(9):
        z = 1 + f * 3.8; k.box("concrete", -15, -11, z, 15, 11, z + .3)
        for x in (-14, -5, 5, 14):
            for y in (-10, 0, 10): k.box("concrete", x - .3, y - .3, z + .3, x + .3, y + .3, z + 3.8 if f < 8 else z + 1.8); [k.tube("metal_dark", [(x + a, y + b, z + 1.8), (x + a, y + b, z + 3)], .015, 3) for a in (-.2, .2) for b in (-.2, .2)] if f == 8 else None
        if f < 6:
            for x in np.arange(-16, 16.1, 2): k.tube("metal_galv", [(x, -12, z - .8), (x, -12, z + 3)], .03, 4); k.tube("metal_galv", [(x, -12.9, z - .8), (x, -12.9, z + 3)], .03, 4)
            k.box("wood", -16, -12.9, z + 1.2, 16, -12, z + 1.25); [k.tube("metal_galv", [(-16, y, z + 2.2), (16, y, z + 2.2)], .025, 4) for y in (-12, -12.9)]
    x, y, h = 20, 8, 62
    for z in np.arange(0, h, 2.2): [k.tube("paint_yellow", [(x + a, y + b, z), (x + c, y + e, z + 2.2)], .05, 4) for a, b, c, e in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1))]
    [k.tube("paint_yellow", [(x + a, y + b, 0), (x + a, y + b, h)], .09, 4) for a in (-1, 1) for b in (-1, 1)]
    for a, b, c in ((-1, 0, .1), (1, 0, .1), (0, 1.6, .08)): k.tube("paint_yellow", [(x - 44, y + a, h + 1 + b), (x + 14, y + a, h + 1 + b)], c, 4)
    for u in np.arange(x - 44, x + 14, 2): k.tube("paint_yellow", [(u, y - 1, h + 1), (u + 1, y, h + 2.6), (u + 2, y + 1, h + 1)], .04, 3)
    k.box("concrete", x + 10, y - 1.2, h - 1.4, x + 13.6, y + 1.2, h + .8); k.box("paint_white", x - 2.4, y - 2.4, h - 1.6, x - .8, y - 1, h + .6); k.tube("metal_dark", [(x - 30, y, h + 1), (x - 30, y, 34)], .03, 4); k.obox("concrete", (x - 30, y, 33.4), (3, 1.4, 1), .4); k.lathe("beacon_red", x, y, [(.05, h + 6), (.2, h + 6.2), (.05, h + 6.4)], 8)
    k.tube("paint_yellow", [(x - 1, y, h + 1), (x, y, h + 6), (x + 1, y, h + 1)], .08, 4); [k.tube("metal_dark", [(x, y, h + 6), (x + u, y, h + 2.6)], .025, 3) for u in (-30, 11)]
    for u in np.arange(-34, 34.1, 3.4):
        for v in (-26.3, 26.3): k.box("plywood", u, v, 0, u + 3.35, v + .05, 2.3)
    k.box("container", -32, 14, .1, -26, 16.4, 2.7); k.box("sand", -30, -20, .1, -24, -15, 1.1)
PREFABS = {f.__name__: f for f in (walkup_a, walkup_b, walkup_c, corner_store, office_a, office_b, tower_glass, tower_deco, tower_slab, mall, park, building_site)}
