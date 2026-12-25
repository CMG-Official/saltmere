"""Ground you walk and drive on: city streets with kerbs and markings, country roads, bridges, rails."""
import math
import numpy as np
from config import *
from meshkit import Kit
def rounded(x0, y0, x1, y1, r, n=5):
    out = []
    for cx, cy, a in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 1), (x0 + r, y0 + r, 2), (x1 - r, y0 + r, 3)): out += [(cx + r * math.cos((a + i / n) * math.pi / 2), cy + r * math.sin((a + i / n) * math.pi / 2)) for i in range(n + 1)]
    return out
def city():
    k = Kit(); z = CITY_Z; X0, X1, Y0, Y1 = AVES[0] - AVE_W / 2, AVES[-1] + AVE_W / 2, STREETS[0] - ST_W / 2, STREETS[-1] + ST_W / 2; k.quad("asphalt", (X0, Y0, z), (X1, Y0, z), (X1, Y1, z), (X0, Y1, z))
    for i in range(8):
        for j in range(8):
            a = AVES[i] + AVE_W / 2, STREETS[j] + ST_W / 2, AVES[i + 1] - AVE_W / 2, STREETS[j + 1] - ST_W / 2; o, q = rounded(*a, 3), rounded(a[0] + .18, a[1] + .18, a[2] - .18, a[3] - .18, 2.82); k.prism("kerb", o, z - .05, z + KERB - .012, "kerb"); k.prism("pavement", q, z, z + KERB, "pavement")
    # pavement around the outside, and the promenade along the water
    for x0, y0, x1, y1 in ((X0 - 6, -341, X1 + 6, Y0), (X0 - 6, Y1, -7, Y1 + 6), (7, Y1, X1 + 6, Y1 + 6), (X0 - 6, Y0, X0, -7), (X0 - 6, 7, X0, Y1), (X1, Y0, X1 + 6, -7), (X1, 7, X1 + 6, Y1)): k.prism("kerb", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z - .05, z + KERB - .012); k.prism("pavement", [(x0 + .1, y0 + .1), (x1 - .1, y0 + .1), (x1 - .1, y1 - .1), (x0 + .1, y1 - .1)], z, z + KERB)
    k.box("concrete", -520, -341.6, -9, 520, -340.8, z + KERB + .02, "d"); k.box("concrete", 740, -514.6, -10, 1230, -513.8, 3.3, "d"); k.box("concrete", 780, -513.8, 3, 1210, -380, 3.22, "d")
    p = z + .006; W = "road_paint"
    def seg(m, x0, y0, x1, y1): k.quad(m, (x0, y0, p), (x1, y0, p), (x1, y1, p), (x0, y1, p))
    for n, (lines, cross, w, cw) in enumerate(((AVES, STREETS, AVE_W, ST_W), (STREETS, AVES, ST_W, AVE_W))):
        F = (lambda m, a, b, c, d: seg(m, a, b, c, d)) if n == 0 else (lambda m, a, b, c, d: seg(m, b, a, d, c))
        for l in lines:
            for a, b in zip(cross[:-1], cross[1:]):
                lo, hi = a + cw / 2, b - cw / 2
                for s in (-.14, .06): F("road_yellow", l + s, lo + 5.2, l + s + .1, hi - 5.2)
                for s in (-1, 1): F(W, l + s * (w / 2 - 2.3) - .05, lo + 6, l + s * (w / 2 - 2.3) + .05, hi - 6)
                for e, d in ((lo, 1), (hi, -1)):
                    for q in np.arange(l - w / 2 + .5, l + w / 2 - .5, 1.05): F(W, q, min(e + d * 1, e + d * 3.6), q + .5, max(e + d * 1, e + d * 3.6))
                    F(W, *(l + .2, e + 4.3, l + w / 2 - 2.4, e + 4.7) if d < 0 and False else (min(l - d * .2, l - d * (w / 2 - .3)), min(e + d * 4.3, e + d * 4.75), max(l - d * .2, l - d * (w / 2 - .3)), max(e + d * 4.3, e + d * 4.75)))
    ax, ay = REGIONS["airport"][:2]; z = 7.04; k.quad("asphalt_dry", (ax - 480, ay - 60, z), (ax + 480, ay - 60, z), (ax + 480, ay - 15, z), (ax - 480, ay - 15, z)); k.quad("concrete_floor", (ax - 380, ay + 60, z - .01), (ax + 200, ay + 60, z - .01), (ax + 200, ay + 220, z - .01), (ax - 380, ay + 220, z - .01))
    p = z + .01; [seg(W, x, ay - 38, x + 30, ay - 37) for x in np.arange(ax - 440, ax + 430, 60)]; [seg(W, ax + s * 455 - 14, ay - 57 + i * 5, ax + s * 455 + 14, ay - 55 + i * 5) for s in (-1, 1) for i in range(9)]; [k.quad("asphalt_dry", (ax + x, ay - 15, z - .005), (ax + x + 20, ay - 15, z - .005), (ax + x + 20, ay + 60, z - .005), (ax + x, ay + 60, z - .005)) for x in (-420 + 60, -10, 160)]
    return k
def ribbon(k, mat, p, w, dz=0., crown=0., off=0., keep=None):
    p = np.asarray(p, float); t = np.gradient(p[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.c_[-t[:, 1], t[:, 0]]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; us = (-w / 2, 0, w / 2); v = []
    for u in us: v += [(a[0] + b[0] * (u + off), a[1] + b[1] * (u + off), a[2] + dz + (crown if u == 0 else 0)) for a, b in zip(p, n)]
    m = len(p); f, uv = [], []
    for c in range(2):
        for i in range(m - 1):
            if keep is not None and not keep[i]: continue
            f.append([c * m + i + 1, c * m + i, (c + 1) * m + i, (c + 1) * m + i + 1][::-1]); uv.append([(us[c], s[i + 1]), (us[c], s[i]), (us[c + 1], s[i]), (us[c + 1], s[i + 1])][::-1])
    if f: k._add(mat, v, f, uv)
def country(world):
    k = Kit()
    for name, r in world["roads"].items():
        p = np.array(r["pts"]); w = r["width"]; ok = ~((np.abs(p[:, 0]) < 366) & (np.abs(p[:, 1]) < 285)); br = np.array(r["bridge"], bool); K = ok & np.roll(ok, -1); track = r["kind"] == "track"
        ribbon(k, "dirt" if track else "asphalt_dry", p, w, .05, .06, keep=K)
        if not track:
            if r["kind"] != "lane":
                for s in (-1, 1): ribbon(k, "road_paint", p, .12, .10, 0, s * (w / 2 - .5), K)
            for s in ((-.12, .12) if r["kind"] == "highway" else (0,)): ribbon(k, "road_yellow", p, .11, .118, 0, s, K if r["kind"] == "highway" else K & (np.arange(len(p)) % 2 == 0))
        if br.any():
            i0, i1 = np.where(br)[0][[0, -1]]; q = p[max(0, i0 - 4):i1 + 5]; bridge(k, q, w)
    p = np.array(world["rail"]["pts"]); ribbon(k, "gravel", p, 4.2, .02, .05); [ribbon(k, "rail_steel", p, .08, .3, 0, s) for s in (-.75, .75)]; [ribbon(k, "metal_dark", p, .1, .2, 0, s) for s in (-.75, .75)]
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]; q = np.arange(0, s[-1], 1.5); P = np.c_[[np.interp(q, s, p[:, i]) for i in range(3)]].T; a = np.arctan2(*np.gradient(P[:, :2], axis=0).T[::-1])
    for c, t in zip(P, a): k.obox("concrete", (c[0], c[1], c[2] + .08), (.26, 2.5, .2), t)
    br = np.array(world["rail"]["bridge"], bool); i = np.where(br)[0]
    for g in np.split(i, np.where(np.diff(i) > 3)[0] + 1):
        if len(g): bridge(k, p[max(0, g[0] - 3):g[-1] + 4], 5, True)
    return k
def bridge(k, p, w, rail=False):
    """Cable-stayed for the road, plain girders for trains."""
    n = len(p); t = np.gradient(p[:, :2], axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.c_[-t[:, 1], t[:, 0]]
    for s in (-1, 1):
        e = np.c_[p[:, :2] + N * s * (w / 2 + .5), p[:, 2]]
        for a, b in zip(e[:-1], e[1:]): m = (a + b) / 2; L = np.linalg.norm(b - a); r = math.atan2(b[1] - a[1], b[0] - a[0]); k.obox("concrete", m - [0, 0, .5], (L + .05, .6, 1.3), r); k.obox("metal_galv", m + [0, 0, .75], (L + .05, .1, .12), r); k.obox("metal_dark", a + [0, 0, .4], (.1, .1, .8), r)
    ribbon(k, "concrete", p, w + 1, -.5); ribbon(k, "concrete_dark", p[::-1], w + 1, -1.1)
    if rail or n < 9: [k.box("concrete", p[i][0] - 1.4, p[i][1] - 1.4, -9, p[i][0] + 1.4, p[i][1] + 1.4, p[i][2] - 1) for i in range(2, n, 5)]; return
    for i in (int(n * .28), int(n * .72)):
        c, H = p[i], 46; r = math.atan2(t[i][1], t[i][0])
        for s in (-1, 1):
            a = np.r_[c[:2] + N[i] * s * (w / 2 + 2), -9]; b = np.r_[c[:2] + N[i] * s * (w / 2 - 1.2), c[2] + H]; k.tube("concrete", [a, np.r_[a[:2], c[2]], b], 1.3, 8, .8); k.lathe("beacon_red", *b[:2], [(.05, b[2]), (.25, b[2] + .3), (.05, b[2] + .6)], 6)
            for j in range(1, 7):
                for d in (-1, 1):
                    q = min(n - 1, max(0, i + d * j)); k.tube("cable", [b - [0, 0, 1.5 * j], np.r_[p[q][:2] + N[q] * s * (w / 2 + .5), p[q][2]]], .07, 5)
        k.obox("concrete", (*c[:2], c[2] + H * .55), (1.6, w + 2, 1.6), r); k.obox("concrete", (*c[:2], c[2] - 1.9), (2.4, w + 5, 1.6), r)
def fields(world, z_at):
    k = Kit(3)
    for x, y, w, h, a in world["fields"]:
        for i in range(int(h / 2.2)):
            yy = y - h / 2 + i * 2.2; xs = np.arange(x - w / 2, x + w / 2, 3.); z = z_at(xs, xs * 0 + yy); v = []
            for q, zz in zip(xs, z): g = .75 + k.rng.normal(0, .08); v += [(q, yy - .5, zz - .1), (q, yy, zz + g), (q, yy + .5, zz - .1)]
            k._add("crop", v, [f for j in range(len(xs) - 1) for f in ([3 * j, 3 * j + 3, 3 * j + 4, 3 * j + 1], [3 * j + 1, 3 * j + 4, 3 * j + 5, 3 * j + 2])])
    return k
