"""Everything built outside downtown: homes, farms, industry, port, airport, rail, lonely places."""
import math
import numpy as np
from buildings_city import shop
TAU = 2 * math.pi
def room(k, w, d, h, wall, cols=(3, 2), lod=0, lit=(.4, .05), door=True, ww=1.1, wh=1.25, z=0., trim="paint_white", x=0., y=0.):
    """One storey of a small house with a door on the front."""
    for s, c in zip("fblr", (cols[0], cols[0], cols[1], cols[1])):
        L = w if s in "fb" else d; Q = k.face(s, w, d); P = lambda u, o, q, Q=Q: (lambda t: (t[0] + x, t[1] + y, t[2]))(Q(u, o, q)); k.windows(wall, P, L, z, 1, h, c, ww, wh, .85, trim=trim, lit=lit, lod=lod, margin=.3, frame="paint_white")
        if s == "f" and door: u = L / 2 + (L - .6) / cols[0] * (.5 if cols[0] % 2 else 0) * .98; k.slab("paint_white", P, u - .62, u + .62, z, z + 2.25, 0, .07); k.slab("paint_green", P, u - .47, u + .47, z, z + 2.1, .0, .1); k.slab("lamp", P, u + .75, u + .87, z + 1.85, z + 2.1, .02, .14)
def house_a(k, lod=0):
    room(k, 13, 8.5, 3, "siding", (4, 3), lod, z=.4); k.box("concrete", -6.6, -4.35, -1.2, 6.6, 4.35, .4, "u"); k.gable("roof_tile", "siding", -6.5, -4.25, 6.5, 4.25, 3.4, 2.6); k.box("brick_red", 3.6, .6, 3, 4.5, 1.4, 6.9)
    k.box("wood", -4, -6.6, -.6, 4, -4.25, .38); [k.box("paint_white", x, -6.5, .38, x + .14, -6.36, 3) for x in (-3.9, -1.4, 1.3, 3.8)]; k.obox("roof_tile", (0, -5.5, 3.1), (8.6, 2.7, .1), roll=.14); [k.obox("wood", (0, -6.75 - i * .3, .28 - i * .2), (1.6, .3, .2)) for i in range(4)]
    k.box("paint_white", 6.5, -3.4, -.4, 6.52, .8, 2.2) if lod else [k.box("paint_white", 6.5, -3.4, .4 + i * .5, 6.56, .8, .88 + i * .5) for i in range(5)]; k.box("grass", -11, -8, -1.4, 11, 8, -.55 + .5, "d") if False else None; fence(k, 11, 9)
def house_b(k, lod=0):
    room(k, 9.5, 9, 3, "brick_red", (3, 3), lod, z=.4); room(k, 9.5, 9, 2.8, "siding", (3, 3), lod, z=3.4, door=False); k.box("concrete", -4.8, -4.6, -1.2, 4.8, 4.6, .4, "u"); k.gable("roof_slate", "siding", -4.75, -4.5, 4.75, 4.5, 6.2, 3); room(k, 5, 6, 2.7, "brick_red", (1, 1), 1, z=.2, x=7.2, y=.6, door=False); k.gable("roof_slate", "brick_red", 4.7, -2.4, 9.7, 3.6, 2.9, 1.6); k.box("paint_white", 5.4, -2.5, .2, 9, -2.42, 2.4); k.box("concrete", -1.2, -5.8, -.6, 1.6, -4.5, .38); fence(k, 11, 9)
def house_c(k, lod=0):
    room(k, 15, 7.5, 3, "plaster", (5, 2), lod, z=.35, ww=1.7); k.box("concrete", -7.6, -3.9, -1.2, 7.6, 3.9, .35, "u"); k.gable("roof_tile", "plaster", -7.5, -3.75, 7.5, 3.75, 3.35, 1.7, .8); k.box("limestone", -5.2, -.5, 3, -4.1, .5, 5.9); k.box("concrete", 2, -8, -.7, 7, -3.75, .05); fence(k, 11, 9)
def fence(k, w, d):
    for a, b in (((-w, -d), (-w, d)), ((w, -d), (w, d)), ((-w, d), (w, d))):
        for z in (.4, .9): k.tube("wood", [(*a, z), (*b, z)], .04, 4)
        n = 9
        for i in range(n + 1): t = i / n; x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; k.box("wood", x - .05, y - .05, -.8, x + .05, y + .05, 1.1)
def cottage_a(k, lod=0): room(k, 10, 6.5, 2.7, "stone_wall", (3, 1), lod, z=.2, trim="wood"); k.box("stone_wall", -5.1, -3.35, -1.5, 5.1, 3.35, .2, "u"); k.gable("roof_slate", "stone_wall", -5, -3.25, 5, 3.25, 2.9, 3, .35); [k.box("stone_wall", x, -.4, 4.6, x + .8, .4, 6.8) for x in (-4.9, 4.1)]
def cottage_b(k, lod=0): room(k, 8, 7, 2.6, "plaster", (3, 2), lod, z=.2, trim="wood"); room(k, 8, 7, 2.4, "plaster", (2, 1), lod, z=2.8, door=False, trim="wood"); k.box("stone_wall", -4.1, -3.6, -1.5, 4.1, 3.6, .2, "u"); k.gable("roof_tile", "plaster", -4, -3.5, 4, 3.5, 5.2, 2.6, .5); k.box("stone_wall", 3.9, -.5, 0, 4.7, .5, 8.6); [k.box("wood", -4, -3.56, z, 4, -3.48, z + .16) for z in (2.7, 5.1)]
def village_shop(k, lod=0):
    P = k.face("f", 9, 7); shop(k, P, 0, 9, 3.2, "grocer", "paint_green", 5.8, lod, "paint_red"); [k.quad("stone_wall", P2(0, 0, -1), P2(L, 0, -1), P2(L, 0, 3.2), P2(0, 0, 3.2)) for P2, L in ((k.face("b", 9, 7), 9), (k.face("l", 9, 7), 7), (k.face("r", 9, 7), 7))]; room(k, 9, 7, 2.6, "stone_wall", (3, 2), lod, z=3.2, door=False, trim="wood"); k.gable("roof_slate", "stone_wall", -4.5, -3.5, 4.5, 3.5, 5.8, 2.6)
def church(k, lod=0):
    room(k, 22, 10, 7, "stone_wall", (6, 2), lod, ww=1.2, wh=4.4, trim="limestone", lit=(.8, 0)); k.gable("roof_slate", "stone_wall", -11, -5, 11, 5, 7, 6); k.box("stone_wall", -16, -2.6, -2, -11, 2.6, 17, "d"); k.lathe("roof_slate", -13.5, 0, [(3.9, 17), (.05, 27)], 4); k.tube("metal_dark", [(-13.5, 0, 27), (-13.5, 0, 28.6)], .05); k.tube("metal_dark", [(-14, 0, 28.1), (-13, 0, 28.1)], .05); k.box("wood", -16.06, -1, 0, -16, 1, 3)
    [k.box("limestone", x, y, -.6, x + .7, y + .14, .9) for x in range(-8, 12, 3) for y in (-12, -15, -18)]
def barn(k, lod=0): k.box("wood_red", -9, -6, -1, 9, 6, 5, "du"); k.gable("corrugated", "wood_red", -9, -6, 9, 6, 5, 4, .5); [k.box("paint_white", x, -6.05, .1, x + 2.1, -6, 3.4) for x in (-2.2, .1)]; k.box("wood", -1.95, -6.09, .2, 1.95, -6.04, 3.2)
def silo(k, lod=0): k.cyl("corrugated", 0, 0, -1, 11, 2.4, 24); k.lathe("metal_galv", 0, 0, [(2.5, 11), (1.6, 12.6), (.2, 13.2)], 24)
def warehouse(k, lod=0):
    w, d, h = 46, 26, 9
    for s in "fblr":
        L = w if s in "fb" else d; P = k.face(s, w, d); k.quad("concrete", P(0, 0, -2), P(L, 0, -2), P(L, 0, 2), P(0, 0, 2)); k.quad("corrugated", P(0, 0, 2), P(L, 0, 2), P(L, 0, h), P(0, 0, h))
        if s == "f":
            for i in range(4): u = 4 + i * 11; k.slab("metal_galv", P, u, u + 4.4, 0, 4.6, 0, .06); k.slab("lamp", P, u + 1.9, u + 2.5, 5.2, 5.4, .1, .6); k.slab("rubber", P, u - .3, u, .3, 1.2, 0, .3)
    k.gable("corrugated", "corrugated", -w / 2, -d / 2, w / 2, d / 2, h, 3.4, .6); [k.cyl("metal_galv", x, 0, h + 3, h + 4.4, .5, 10) for x in range(-18, 19, 9)]
def factory(k, lod=0):
    w, d, h = 48, 28, 11
    for s in "fblr": L = w if s in "fb" else d; P = k.face(s, w, d); k.windows("brick_dark", P, L, -.4, 2, 5.6, int(L / 4), 2.6, 3.4, 1.2, lit=(.35, .1), lod=lod)
    for i in range(6):
        x0, x1 = -w / 2 + i * 8, -w / 2 + i * 8 + 8; k.quad("corrugated", (x0, -d / 2, h), (x1, -d / 2, h + 3.2), (x1, d / 2, h + 3.2), (x0, d / 2, h)); k.quad("win_cool", (x1, -d / 2, h), (x1, d / 2, h), (x1, d / 2, h + 3.2), (x1, -d / 2, h + 3.2)); [k._add("brick_dark", [(x0, y, h), (x1, y, h), (x1, y, h + 3.2)], [[0, 1, 2] if y < 0 else [2, 1, 0]]) for y in (-d / 2, d / 2)]
    for x in (14, 20): k.lathe("brick_red", x, d / 2 + 4, [(2, -2), (1.35, 34), (1.6, 34.2), (1.6, 35.4)], 20); k.lathe("beacon_red", x, d / 2 + 4, [(.05, 35.6), (.2, 35.8), (.05, 36)], 6)
    k.cyl("metal_galv", -18, d / 2 + 5, -1, 9, 3, 20); k.tube("metal_galv", [(-15, d / 2 + 5, 6), (0, d / 2 + 5, 6), (0, d / 2 - 1, 6)], .3, 8)
def workshop(k, lod=0):
    P = k.face("f", 18, 11); shop(k, P, 0, 6, 4.4, "cafe", "metal_dark", 6, lod); shop(k, P, 6, 18, 4.4, "garage", "paint_blue", 9, lod, door=.4); [k.quad("corrugated", Q(0, 0, -1), Q(L, 0, -1), Q(L, 0, 5.4), Q(0, 0, 5.4)) for Q, L in ((k.face("b", 18, 11), 18), (k.face("l", 18, 11), 11), (k.face("r", 18, 11), 11))]; k.quad("corrugated", P(0, 0, 4.4), P(18, 0, 4.4), P(18, 0, 5.4), P(0, 0, 5.4)); k.box("roof_gravel", -9, -5.5, 5.3, 9, 5.5, 5.4)
def power_plant(k, lod=0):
    n = 40 if lod == 0 else 24; prof = [(33 - 15 * math.sin(min(1, t / .78) * math.pi / 2) + (3.5 * ((t - .78) / .22) ** 2 if t > .78 else 0), 5 + 92 * t) for t in np.linspace(0, 1, 16)]
    for x in (-42, 42): k.lathe("concrete", x, 40, prof, n, caps=False); k.lathe("concrete_dark", x, 40, [(r - .6, z) for r, z in prof][::-1], n, caps=False); [k.tube("concrete", [(x + 35 * math.cos(a), 40 + 35 * math.sin(a), -2), (x + 33 * math.cos(a + .1), 40 + 33 * math.sin(a + .1), 5.4)], .5, 5) for a in np.arange(0, TAU, TAU / 28)]
    k.box("concrete_dark", -40, -40, -2, 20, -10, 26); k.box("corrugated", 20, -38, -2, 46, -12, 16)
    for x in (30, 40): k.lathe("concrete", x, -2, [(2.6, -2), (1.9, 70)], 20); [k.lathe("paint_red", x, -2, [(2.02, z), (2, z + 4)], 20) for z in (52, 62)]; k.lathe("beacon_red", x, -2, [(.05, 70.2), (.3, 70.6), (.05, 71)], 8)
    for i in range(5): k.box("metal_galv", -36 + i * 9, -58, -1, -31 + i * 9, -52, 4); k.tube("metal_dark", [(-34 + i * 9, -55, 4), (-34 + i * 9, -55, 9)], .1, 5)
    for i in range(6): k.slab("win_cool", k.face("f", 1, 1), -38 + i * 9.4, -31 + i * 9.4, 15, 18, 39.52, 39.56)
def crane(k, lod=0):
    """Ship-to-shore gantry crane; the boom reaches over the water (-y)."""
    c = "paint_blue"; [k.box(c, x - .7, y - .7, 0, x + .7, y + .7, 32) for x in (-9, 9) for y in (-7, 11)]; [k.box(c, x - .5, -7, z, x + .5, 11, z + 1.4) for x in (-9, 9) for z in (11, 31)]; [k.box(c, -9, y - .5, z, 9, y + .5, z + 1.4) for y in (-7, 11) for z in (14, 31)]
    for x in (-3, 3): k.box("paint_white", x - .4, -48, 32.4, x + .4, 28, 34.2)
    for y in range(-48, 28, 6): k.box("paint_white", -3, y, 33, 3, y + .3, 33.4)
    [k.tube(c, [(x, -7, 32), (0, 0, 50), (x, 11, 32)], .4, 6) for x in (-9, 9)]; [k.tube("metal_dark", [(0, 0, 50), (x, y, 34)], .1, 4) for x in (-3, 3) for y in (-44, -24, 26)]; k.box("paint_white", -4, 12, 34, 4, 24, 38); k.box("glass", -1.4, -22, 29.6, 1.4, -19, 32.2); [k.tube("metal_dark", [(x, -26, 32), (x, -26, 15)], .03, 3) for x in (-2, 2)]; k.box("paint_yellow", -6, -27, 14.4, 6, -25, 15); [k.lathe("flood", x, -7.8, [(.05, 30), (.4, 30.2), (.05, 30.5)], 8) for x in (-9, 0, 9)]
def _container(k, m):
    k.box(m, -6.05, -1.2, .08, 6.05, 1.2, 2.55); k.box("metal_dark", -6.08, -1.22, 0, 6.08, 1.22, .1)
    for y, s in ((-1.2, -1), (1.2, 1)):
        for x in np.arange(-5.8, 5.7, .42): k.box(m, x, min(y, y + s * .05), .15, x + .21, max(y, y + s * .05), 2.45, "f" if s > 0 else "b")
    [k.tube("metal_galv", [(6.1, y, .2), (6.1, y, 2.4)], .025, 4) for y in (-.7, -.3, .3, .7)]
def container_a(k, lod=0): _container(k, "paint_red")
def container_b(k, lod=0): _container(k, "paint_blue")
def container_c(k, lod=0): _container(k, "paint_green")
def container_d(k, lod=0): _container(k, "paint_yellow")
def _hull(k, L, W, z0, z1, m, bow=.22, wl=None):
    n = 28; ps = lambda f: [(-L / 2 + L * t, (W / 2) * f * (1 if t < 1 - bow else math.cos((t - 1 + bow) / bow * math.pi / 2) ** .7) * (.86 + .14 * min(1, t * 9))) for t in np.linspace(0, 1, n)]; a, b = ps(.72), ps(1); zz = z1 + 0
    for lo, hi, za, zb, mm in ((a, b, z0, wl or 0, "paint_red"), (b, b, wl or 0, zz, m)):
        for s in (1, -1):
            v = [(x, y * s, za) for x, y in lo] + [(x + (3 * (i / n) ** 6 if mm == m else 0), y * s, zb + (2.2 * (i / n) ** 5)) for i, (x, y) in enumerate(hi)]; k._add(mm, v, [[i, i + 1, n + i + 1, n + i][::-s] for i in range(n - 1)])
        k.quad(mm, (lo[0][0], lo[0][1], za), (lo[0][0], -lo[0][1], za), (hi[0][0], -hi[0][1], zb), (hi[0][0], hi[0][1], zb))
    k._add("metal_dark", [(x, y, zz - .6) for x, y in b] + [(x, -y, zz - .6) for x, y in b], [[i, n + i, n + i + 1, i + 1] for i in range(n - 1)])
def ship(k, lod=0):
    _hull(k, 170, 27, -7, 11, "paint_navy", .2, 1.5); k.box("paint_white", -72, -12, 10, -58, 12, 32); [k.box("win_warm", -57.98, -11, z, -57.9, 11, z + 1) for z in (16, 20, 24, 29)]; k.box("paint_red", -80, -4, 10, -74, 4, 30)
    for i in range(8):
        for y in range(9):
            for z in range(int(k.rng.integers(2, 6))): x = -46 + i * 13.4; k.box("paint_" + ["red", "blue", "green", "yellow", "white"][int(k.rng.integers(5))], x, -11.2 + y * 2.5, 10.6 + z * 2.6, x + 12.2, -8.8 + y * 2.5, 13.1 + z * 2.6)
def boat(k, lod=0): _hull(k, 9, 2.9, -.7, 1.1, "paint_white", .45, .1); k.box("paint_white", -2, -.9, .5, 1, .9, 2.3); k.box("win_warm", .98, -.8, 1.4, 1.03, .8, 2.1); k.tube("metal_dark", [(-1, 0, 2.3), (-1, 0, 4.4)], .03); k.lathe("lamp", -1, 0, [(.02, 4.4), (.09, 4.5), (.02, 4.6)], 6)
def terminal(k, lod=0):
    for s in "fb": P = k.face(s, 150, 34); k.windows("metal_galv", P, 150, 0, 2, 6.4, 36, 3.9, 5.6, .4, lit=(.5, .3), lod=1, cross=False)
    for s in "lr": k.windows("concrete", k.face(s, 150, 34), 34, 0, 2, 6.4, 6, 3, 4, 1, lit=(.3, .3), lod=1)
    n = 18; v = [(x, -23 + 46 * i / n, 12.8 + 5 * math.sin(math.pi * i / n)) for x in (-78, 78) for i in range(n + 1)]; k._add("paint_white", v, [[i, n + 1 + i, n + 2 + i, i + 1] for i in range(n)]); k._add("metal_dark", [(a, b, c - .5) for a, b, c in v], [[i, i + 1, n + 2 + i, n + 1 + i] for i in range(n)])
    for x in (-50, 12): k.box("metal_galv", x, -44, 4, x + 3.4, -17, 7.4); k.box("concrete", x + .8, -42, 0, x + 2.4, -40, 4)
    k.box("concrete", -75, 17, 5.6, 75, 26, 6.3); [k.cyl("concrete", x, 25, 0, 5.6, .5, 10) for x in range(-70, 71, 14)]
def control_tower(k, lod=0): k.lathe("concrete", 0, 0, [(4, 0), (2.7, 6), (2.7, 38), (5.4, 43)], 20); k.lathe("win_cool", 0, 0, [(5.4, 43), (6.6, 46.6)], 12); k.lathe("paint_white", 0, 0, [(7.2, 46.6), (7.2, 47.4), (2, 48.4)], 12); k.tube("metal_dark", [(0, 0, 48), (0, 0, 57)], .1); k.lathe("beacon_red", 0, 0, [(.05, 57), (.25, 57.2), (.05, 57.5)], 8)
def hangar(k, lod=0):
    n = 16; v = [(-22 * math.cos(math.pi * i / n), y, 14 * math.sin(math.pi * i / n) + 2) for y in (-20, 20) for i in range(n + 1)]; k._add("corrugated", v, [[i, n + 1 + i, n + 2 + i, i + 1][::-1] for i in range(n)] + [list(range(n + 1, 2 * n + 2))]); k.box("concrete", -22, -20, -.5, 22, 20, .02); [k.box("corrugated", s * 22 - .2, -20, 0, s * 22 + .2, 20, 2) for s in (-1, 1)]; k.box("metal_galv", -15, -20.3, 0, -8, -20, 11); k.box("metal_galv", 8, -20.3, 0, 15, -20, 11); [k.box("ceil_cool", x, -14, 11, x + 4, -13.6, 11.1) for x in (-10, -2, 6)]
def _plane(k, L, r, span, chord, m="paint_white", engines=2, z=None):
    z = z or r * 1.9; prof = [(.05, 0), (.45, .012), (.8, .045), (1, .10), (1, .68), (.8, .82), (.45, .93), (.12, 1)]; k.lathe(m, 0, z, [(a * r, L * (.5 - b)) for a, b in prof], 20, "x"); k.lathe("win_dark", 0, z + r * .1, [(r * .82, L * (.5 - .042)), (r * .97, L * (.5 - .066))], 20, "x", False, .5) if False else None
    for s in (1, -1):
        w = [(L * .08, s * r * .8, z - r * .4), (L * .08 - chord, s * r * .8, z - r * .4), (L * .08 - chord * 1.45, s * span / 2, z + span * .035), (L * .08 - chord * 1.08, s * span / 2, z + span * .035)]; t = [(L * -.38, s * r * .3, z + r * .3), (L * -.46, s * r * .3, z + r * .3), (L * -.49, s * span * .17, z + r * .5), (L * -.45, s * span * .17, z + r * .5)]
        for q, th in ((w, r * .22), (t, r * .1)): u = [(a, b, c + th) for a, b, c in q]; o = 1 if s > 0 else -1; k.quad(m, *u[::-o]); k.quad(m, *q[::o]); [k.quad(m, *([q[i], q[(i + 1) % 4], u[(i + 1) % 4], u[i]][::-o])) for i in range(4)]
        if engines == 2: k.lathe("metal_galv", s * span * .17, z - r * .95, [(r * .36, L * .10), (r * .46, L * .085), (r * .44, L * .03), (r * .25, L * -.005)], 16, "x"); k.lathe("metal_dark", s * span * .17, z - r * .95, [(r * .34, L * .1005), (.02, L * .09)], 16, "x")
        n = int(L * .55 / 1.1)
        for i in range(n): x = L * .36 - i * 1.1; k.box("win_warm" if k.rng.random() < .5 else "win_dark", x, s * r * .985 - .02, z + r * .12, x + .3, s * r * .985 + .02, z + r * .12 + .42)
    q = [(L * -.36, 0, z + r * .8), (L * -.47, 0, z + r * .8), (L * -.505, 0, z + r * 3), (L * -.455, 0, z + r * 3)]; [k.quad("paint_red", *[(a, y, c) for a, _, c in q][::s]) for y, s in ((-.12, 1), (.12, -1))]; [k.quad("paint_red", (*q[i][:1], -.12, q[i][2]), (q[(i + 1) % 4][0], -.12, q[(i + 1) % 4][2]), (q[(i + 1) % 4][0], .12, q[(i + 1) % 4][2]), (q[i][0], .12, q[i][2])) for i in range(4)]
    for x, ys in ((L * .36, (0,)), (-L * .04, (-r * .9, r * .9))):
        for y in ys: k.cyl("metal_dark", x, y, .3, z - r * .8, r * .07, 8); k.lathe("rubber", x, r * .26, [(r * .26, y - .22), (r * .26, y + .22)], 14, "y")
def airliner(k, lod=0): _plane(k, 40, 2.05, 36, 6.4)
def light_plane(k, lod=0): _plane(k, 8.2, .62, 11, 1.5, "paint_white", 0, 1.35); k.box("glass", .3, -.55, 1.7, 2, .55, 2.35); k.obox("metal_dark", (4.12, 0, 1.35), (.05, 2, .16), 0, 0, .6)
def station(k, lod=0):
    P = k.face("b", 70, 12); room(k, 44, 12, 5.4, "brick_red", (12, 3), lod, ww=1.6, wh=2.9, trim="limestone", lit=(.6, .1), y=8); k.gable("roof_slate", "brick_red", -22, 2, 22, 14, 5.4, 4); k.box("brick_red", -3, 1, 0, 3, 9, 15); k.gable("roof_slate", "brick_red", -3, 1, 3, 9, 15, 3); [k.lathe("ceil_warm", 0, y, [(1.3, 12.2)] if False else [(1.3, 0), (1.3, .06)], 24, "z") for y in ()]
    for y0, y1 in ((-14.8, -2), (-30, -23.4)):
        k.box("pavement", -80, y0 if y0 < -20 else -17.6, 0, 80, y1, 1.0) if y0 < -20 else k.box("pavement", -80, -17.4, 0, 80, -2, 1.0); yy = (y0 + y1) / 2
        for x in range(-70, 71, 14): k.cyl("metal_dark", x, yy, 1, 4.8, .14, 10); k.tube("metal_dark", [(x, yy - 3, 5), (x, yy, 4.5), (x, yy + 3, 5)], .09, 5); k.box("ceil_warm", x + 5, yy - .1, 4.7, x + 7, yy + .1, 4.76)
        k.quad("corrugated", (-76, yy - 3.6, 5.2), (76, yy - 3.6, 5.2), (76, yy, 4.8), (-76, yy, 4.8)); k.quad("corrugated", (-76, yy, 4.8), (76, yy, 4.8), (76, yy + 3.6, 5.2), (-76, yy + 3.6, 5.2))
        k.box("paint_yellow", -80, y0 - 2.4 if y0 > -20 else y1 - .8, 1, 80, y0 - 2.1 if y0 > -20 else y1 - .5, 1.01)
def halt(k, lod=0): k.box("concrete", -30, -5, -1, 30, 0, 1); room(k, 9, 4, 3, "wood", (3, 1), lod, z=1, y=-2 + 4); k.gable("roof_slate", "wood", -4.5, 0, 4.5, 4, 4, 1.6)
def train(k, lod=0):
    for c in range(6):
        x = -70 + c * 24.4; k.box("paint_white", x, -1.45, 1, x + 23.6, 1.45, 3.9); k.box("paint_blue", x - .01, -1.47, 1, x + 23.61, 1.47, 1.7); k.box("metal_galv", x + .2, -1.2, 3.9, x + 23.4, 1.2, 4.15)
        for i in range(9): [k.box("win_warm", x + 1 + i * 2.5, s * 1.47 - .015, 2.1, x + 2.9 + i * 2.5, s * 1.47 + .015, 3.2) for s in (1, -1)]
        for b in (3, 20): k.box("metal_dark", x + b - 1.7, -1.1, .4, x + b + 1.7, 1.1, 1); [k.lathe("metal_galv", x + b + a, .45, [(.45, y - .07), (.45, y + .07)], 14, "y") for a in (-1.1, 1.1) for y in (-.75, .75)]
    k.box("win_dark", 75.58, -1.2, 2.3, 75.64, 1.2, 3.5); [k.box("head_white", 75.6, y - .16, 1.4, 75.66, y + .16, 1.65) for y in (-1, 1)]; [k.box("tail_red", -70.05, y - .16, 1.4, -70, y + .16, 1.65) for y in (-1, 1)]
def asylum(k, lod=0):
    """Closed for forty years: dark windows, one still lit."""
    for x, w, h in ((0, 16, 4), (-24, 32, 3), (24, 32, 3)):
        for s in "fblr": L = w if s in "fb" else 14; Q = k.face(s, w, 14); k.windows("stone_wall", lambda u, o, z, Q=Q, x=x: (Q(u, o, z)[0] + x,) + Q(u, o, z)[1:], L, -.5, h, 4.2, max(3, int(L / 3)), 1.2, 2.3, 1, trim="limestone", lit=(.012, 0), lod=lod)
        k.gable("roof_slate", "stone_wall", x - w / 2, -7, x + w / 2, 7, h * 4.2 - .5, 5, .5)
    k.box("stone_wall", -2.5, -3, 15, 2.5, 3, 27); k.lathe("copper", 0, 0, [(3.6, 27), (2.6, 29), (.05, 36)], 8); [k.box("limestone", -4 + i * .4, -7.9 - i * .4, -.8, 4 - i * .4, -7, -.1 - i * .15) for i in range(4)]
def shack(k, lod=0): room(k, 5, 4, 2.4, "corrugated", (2, 1), lod, trim="wood", lit=(.7, 0)); k.obox("corrugated", (0, 0, 2.65), (5.8, 5, .06), roll=.1); k.cyl("metal_dark", 1.6, 1, 2.5, 4, .09); k.box("plywood", -2.55, -.6, .3, -2.5, .9, 1.8)
def campfire(k, lod=0): [k.obox("rock", (math.cos(a), math.sin(a), .1), (.4, .35, .3), a) for a in np.arange(0, 6.2, .57)]; [k.tube("bark", [(.7 * math.cos(a), .7 * math.sin(a), .05), (-.1 * math.cos(a), -.1 * math.sin(a), .6)], .07) for a in np.arange(0, 6.2, 1.1)]; [k.lathe("fire", x, y, [(.02, .1), (.2, .3), (.13, .65), (.01, h)], 7) for x, y, h in ((0, 0, 1.2), (.18, .1, .9), (-.15, .1, .8))]
def water_tower(k, lod=0): [k.tube("metal_dark", [(5 * math.cos(a), 5 * math.sin(a), -2), (3.6 * math.cos(a), 3.6 * math.sin(a), 24)], .25, 6) for a in np.arange(0, 6.2, math.pi / 3)]; k.lathe("paint_white", 0, 0, [(.8, 20), (4.6, 24), (5, 27), (4.6, 31), (0.1, 34)], 24); k.cyl("metal_galv", 0, 0, 0, 21, .5); k.lathe("beacon_red", 0, 0, [(.05, 34), (.2, 34.2), (.05, 34.5)], 6)
def lighthouse(k, lod=0): k.lathe("paint_white", 0, 0, [(4, -3), (2.5, 24)], 24); [k.lathe("paint_red", 0, 0, [(4 - 1.5 * (z + 3) / 27 + .03, z), (4 - 1.5 * (z + 7) / 27 + .03, z + 4)], 24, caps=False) for z in (4, 13)]; k.cyl("metal_dark", 0, 0, 24, 24.4, 3.4, 24); k.cyl("flood", 0, 0, 24.8, 27, .9, 12); k.lathe("glass", 0, 0, [(1.9, 24.4), (1.9, 27.4)], 12, caps=False); k.lathe("paint_red", 0, 0, [(2.2, 27.4), (.05, 29.6)], 16); k.box("paint_white", 4, -3, -3, 10, 3, 3); k.gable("roof_tile", "paint_white", 4, -3, 10, 3, 3, 1.8)
def wind_turbine(k, lod=0): k.lathe("paint_white", 0, 0, [(2, -2), (1.1, 60)], 16); k.box("paint_white", -1.4, -3, 60, 1.4, 4.4, 62.8); k.lathe("paint_white", 0, 61.4, [(1.3, -3), (.8, -4), (.05, -4.8)], 14, "y"); [k.obox("paint_white", (17 * math.sin(a), -3.8, 61.4 + 17 * math.cos(a)), (1.7, .22, 32), tilt=-a) for a in (.3, .3 + TAU / 3, .3 + 2 * TAU / 3)]
def power_pole(k, lod=0): k.cyl("wood", 0, 0, -1, 9.4, .16, 8, .11); k.box("wood", -.08, -1.3, 8.5, .08, 1.3, 8.68); [k.lathe("paint_white", 0, y, [(.04, 8.68), (.07, 8.76), (.05, 8.9)], 7) for y in (-1.15, -.45, .45, 1.15)]
def cave(k, lod=0):
    """A mouth in the rock, big enough to walk into."""
    r = k.rng; n, m = 14, 12; v = [((4.2 + r.normal(0, .4) + 2.2 * (i == 0)) * math.cos(a) * (1 + .1 * math.sin(i)), 3 - i * -2.4, (3.9 + r.normal(0, .35) + 2 * (i == 0)) * math.sin(a) - .3) for i in range(m) for a in np.linspace(0, math.pi, n)]
    k._add("rock", v, [[i * n + j, i * n + j + 1, (i + 1) * n + j + 1, (i + 1) * n + j] for i in range(m - 1) for j in range(n - 1)]); [k.obox("rock", (r.uniform(-9, 9), r.uniform(-2, 4), r.uniform(-1, 5)), tuple(r.uniform(2, 5, 3)), r.uniform(0, 3), r.uniform(-.5, .5), r.uniform(-.5, .5)) for _ in range(12) if False]; k.lathe("lamp", 1.5, 24, [(.02, .4), (.12, .55), (.02, .75)], 8); k.box("wood", -2, 22, -.1, -.6, 23, .7)
PREFABS = {n: f for n, f in list(globals().items()) if callable(f) and n not in ("room", "fence", "shop", "_container", "_hull", "_plane")}
