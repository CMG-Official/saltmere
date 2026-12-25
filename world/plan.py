"""Plans the whole world: land, water, roads, rail and where every object goes.
Needs numpy only. Writes build/height.npy, build/height.r16 (Unreal landscape) and build/world.json."""
import json, math, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from config import *

rng = np.random.default_rng(SEED)
AX = np.linspace(-SIZE / 2, SIZE / 2, GRID)
X, Y = np.meshgrid(AX, AX)                    # H[row=y, col=x]

# ---------- noise ----------
def _noise(x, y, seed):
    """Smooth lattice noise in -1..1."""
    xi, yi = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64)
    fx, fy = x - xi, y - yi
    ux, uy = fx ** 3 * (fx * (fx * 6 - 15) + 10), fy ** 3 * (fy * (fy * 6 - 15) + 10)
    def g(ix, iy):
        h = (ix * 374761393 + iy * 668265263 + seed * 1274126177) & 0xFFFFFFFF
        h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
        a = ((h ^ (h >> 16)) & 0xFFFF) / 65536.0 * 2 * np.pi
        return np.cos(a) * (x - ix) + np.sin(a) * (y - iy)
    a, b, c, d = g(xi, yi), g(xi + 1, yi), g(xi, yi + 1), g(xi + 1, yi + 1)
    return ((a + (b - a) * ux) * (1 - uy) + (c + (d - c) * ux) * uy) * 1.5
def fbm(x, y, scale, octaves=5, seed=0, ridged=False):
    v, amp, tot = 0, 1.0, 0
    for o in range(octaves):
        n = _noise(x / scale * 2 ** o, y / scale * 2 ** o, seed + o * 17)
        v = v + amp * ((1 - np.abs(n) * 2) if ridged else n); tot += amp; amp *= 0.5
    return v / tot
def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------- lines ----------
def spline(pts, step=6.0):
    """Catmull-Rom through the points, resampled to even steps."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(p) - 2):
        t = np.linspace(0, 1, 60, endpoint=False)[:, None]; a, b, c, d = p[i - 1:i + 3]
        out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    out = np.vstack(out + [p[-2][None]]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(out, axis=0).T))]
    n = max(2, int(s[-1] / step)); q = np.linspace(0, s[-1], n + 1)
    return np.c_[np.interp(q, s, out[:, 0]), np.interp(q, s, out[:, 1])]
def near(line, val=None):
    """Distance from every height sample to a line, and the line's value there. Chunked to keep memory low."""
    D = np.full(X.shape, 1e9, np.float32); V = np.zeros(X.shape, np.float32)
    val = np.zeros(len(line)) if val is None else val; h = AX[1] - AX[0]; R = 260
    for i, (px, py) in enumerate(line):
        c, r = int((px + SIZE / 2) / h), int((py + SIZE / 2) / h); k = int(R / h)
        s = (slice(max(0, r - k), max(0, r + k)), slice(max(0, c - k), max(0, c + k)))
        d = np.hypot(X[s] - px, Y[s] - py); m = d < D[s]
        D[s] = np.where(m, d, D[s]); V[s] = np.where(m, val[i], V[s])
    return D, V

RIVER = spline([(300, 3000), (520, 2300), (330, 1750), (760, 1350), (640, 800), (560, 420), (610, 60), (640, -300), (700, -900)])
#  name: (points, width, kind)
ROADS = {
    "coast_highway": ([(-3000, -120), (-2350, 40), (-1500, 130), (-900, 60), (-430, 0), (-360, 0)], 13, "highway"),
    "east_bridge":   ([(360, 0), (480, 0), (620, 0), (760, 0), (930, -90), (1300, -140), (1750, -60), (2300, -330), (3000, -260)], 13, "highway"),
    "north_road":    ([(0, 280), (0, 420), (30, 600), (60, 850), (-40, 1150), (-160, 1500), (60, 1820), (-120, 2150), (-60, 2480)], 9, "road"),
    "village_road":  ([(60, 850), (400, 900), (640, 930), (900, 980), (1250, 1120), (1650, 1250), (2050, 1120), (2300, 700), (2330, 200), (2300, -330)], 8, "road"),
    "forest_road":   ([(-160, 1500), (-600, 1480), (-1050, 1250), (-1500, 1300), (-1900, 1600), (-2100, 1850), (-2250, 1990)], 6, "road"),
    "airport_road":  ([(-1500, 130), (-1480, 0), (-1470, -110)], 11, "road"),
    "port_road":     ([(930, -90), (960, -200), (980, -330), (1180, -350)], 11, "road"),
    "works_road":    ([(1000, -112), (1010, 60), (1060, 230), (1250, 260)], 9, "road"),
    "wash_track":    ([(2330, 200), (2420, 330), (2560, 380), (2650, 455)], 4, "track"),
    "sub_a":         ([(-300, 720), (-120, 690), (60, 720), (330, 700)], 8, "lane"),
    "sub_b":         ([(-330, 860), (-120, 870), (60, 850), (330, 890)], 8, "lane"),
    "sub_c":         ([(-300, 1010), (-120, 1030), (30, 1010), (320, 1040)], 8, "lane"),
}
RAIL = spline([(1230, -480), (1190, -250), (1080, -40), (880, 150), (760, 250), (600, 330), (300, 352), (0, 352), (-300, 352), (-640, 420),
               (-820, 700), (-560, 1090), (0, 1240), (420, 1180), (640, 1130), (1000, 1190), (1500, 1330), (2000, 1500), (2600, 1450), (3000, 1500)])

def land():
    base = 10 + 26 * fbm(X, Y, 900, 5, 1) + 6 * fbm(X, Y, 160, 3, 5)
    coast = -470 + 150 * fbm(X, Y * 0, 1100, 4, 9) - .10 * np.maximum(X - 1300, 0)
    inland = Y - coast
    h = base * smooth(-40, 700, inland) + 46 * smooth(300, 1900, inland)
    h = np.where(inland < 60, np.minimum(h, -60 * smooth(60, -900, inland) + 3.0 * smooth(-10, 60, inland)), h)
    # the northern range: ridges, bent by a second noise so they do not look like a pattern
    wx, wy = X + 160 * fbm(X, Y, 700, 3, 31), Y + 160 * fbm(X, Y, 700, 3, 41)
    north = smooth(1350, 2700, Y + 260 * fbm(X, Y, 900, 3, 3) + .10 * np.abs(X))
    h += north * (560 * np.clip(fbm(wx, wy, 1500, 6, 21, True) + .25, 0, None) + 60 * fbm(X, Y, 260, 4, 4))
    # the eastern dry land: dunes and flat-topped rocks
    dry = smooth(1650, 2150, X - .25 * np.maximum(Y, 0) + 160 * fbm(X, Y, 600, 3, 6)) * smooth(-40, 250, inland)
    mesa = smooth(.12, .20, fbm(X, Y, 620, 4, 61)) * 75 + smooth(.30, .36, fbm(X, Y, 620, 4, 61)) * 45
    h = h * (1 - .55 * dry) + dry * (mesa + 5 * np.abs(np.sin((X * .6 + Y + 60 * fbm(X, Y, 200, 2, 8)) / 34)))
    return h, dry, north, inland

def erode(h, mask, steps=70):
    """Slides steep ground downhill, which cuts gullies and leaves fans at the bottom."""
    cell = AX[1] - AX[0]
    for i in range(steps):
        for ax in (0, 1):
            for s in (1, -1):
                d = h - np.roll(h, s, ax); mv = np.clip(d - cell * .82, 0, None) * .16 * mask
                h -= mv; h += np.roll(mv, -s, ax)
    return h

def zat(H, x, y):
    fx = np.clip((np.asarray(x) + SIZE / 2) / SIZE * (GRID - 1), 0, GRID - 1.001); fy = np.clip((np.asarray(y) + SIZE / 2) / SIZE * (GRID - 1), 0, GRID - 1.001)
    i, j = np.floor(fx).astype(int), np.floor(fy).astype(int); u, v = fx - i, fy - j
    return (H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - v) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * v

def level(line, H, sm, lo=3.2):
    """Height of a road along its length: the land, made gentle."""
    z = np.maximum(zat(H, line[:, 0], line[:, 1]), lo); k = np.hanning(sm * 2 + 1); k /= k.sum()
    for _ in range(2): z = np.convolve(np.pad(z, sm, mode="edge"), k, "valid")
    return z

def build():
    H, dry, north, inland = land(); H = erode(H, north)
    D, _ = near(RIVER, None); flat = np.zeros_like(H)
    for name, (x, y, r, z) in REGIONS.items():
        if z is None: continue
        d = np.maximum(np.abs(X - x) / 1.18, np.abs(Y - y)) if name in ("downtown", "airport") else np.hypot(X - x, Y - y)
        m = 1 - smooth(r * .82, r * 1.25, d); m = m * smooth(-25, 20, inland + (170 if name in ("port", "downtown") else 0)) if name != "airport" else m
        H = H * (1 - m) + (z + (.0 if name in ("downtown", "port", "airport", "asylum", "hideout") else 1) * 3 * fbm(X, Y, 220, 3, 71)) * m; flat = np.maximum(flat, m)
    bed = -4.5 + 40 * smooth(2350, 3000, Y); w = 34 + 14 * fbm(X, Y, 260, 3, 81); rough = 1 + 1.1 * fbm(X, Y, 190, 5, 83)
    H = np.where(D < 260, np.minimum(H, bed + np.maximum(D - w, 0) * (.55 + 1.5 * north) * rough + 420 * smooth(110, 260, D) * north * rough), H)
    H = np.where((D < w + 40), np.minimum(H, bed + smooth(w * .55, w + 26, D) * (H - bed)), H)
    # quays: the city and the port end in a straight wall with deep water in front
    H = np.where((np.abs(X) < 520) & (Y < -341), np.minimum(H, -7), H); H = np.where((X > 740) & (X < 1230) & (Y < -514), np.minimum(H, -9), H)
    roads = {}
    wet = lambda L: zat(H, L[:, 0], L[:, 1]) < 1.6
    for name, (p, width, kind) in ROADS.items():
        L = spline(p, 6); z = level(L, H, {"highway": 22, "road": 9}.get(kind, 5), 3.4)
        inn = (np.abs(L[:, 0]) < 440) & (np.abs(L[:, 1]) < 330); z[inn] = CITY_Z
        for end in (0, -1):                                   # meet roads that were laid earlier at the same height
            for o in roads.values():
                q = np.array(o["pts"]); k = np.argmin(np.hypot(q[:, 0] - L[end, 0], q[:, 1] - L[end, 1]))
                if math.hypot(q[k, 0] - L[end, 0], q[k, 1] - L[end, 1]) < 9:
                    t = np.arange(len(z)) if end == 0 else np.arange(len(z))[::-1]; z = z + (q[k, 2] - z[end]) * np.clip(1 - t / 14, 0, 1)
        goal = dict(forest_road=196., wash_track=40.).get(name)
        if goal: z = z + (goal - z[-1]) * np.clip(1 - np.arange(len(z))[::-1] / 45, 0, 1) ** 1.3
        dd, vv = near(L, z); over = wet(L); br = near(L[over])[0] < 14 if over.any() else np.zeros_like(H, bool)
        m = (1 - smooth(width / 2 + 5, width / 2 + 34, dd)) * ~br * (inland > -30); H = H * (1 - m) + (vv - .12) * m
        roads[name] = dict(kind=kind, width=width, pts=np.c_[L, z].round(2).tolist(), bridge=[int(b) for b in over])
    for n in ("asylum", "hideout"):                            # keep their ground whole where the road arrives
        x, y, r, zz = REGIONS[n]; m = 1 - smooth(r * .62, r * 1.15, np.hypot(X - x, Y - y)); H = H * (1 - m) + (zz + .5 * fbm(X, Y, 40, 3, 77)) * m
    z = level(RAIL, H, 26, 4.2); zz = near(RAIL, z); over = wet(RAIL); br = near(RAIL[over])[0] < 12
    m = (1 - smooth(6, 30, zz[0])) * ~br; H = H * (1 - m) + (zz[1] - .3) * m
    rail = dict(pts=np.c_[RAIL, z].round(2).tolist(), bridge=[int(b) for b in over])
    return H, dry, north, inland, D, roads, rail

# ---------- placing things ----------
class Things:
    def __init__(s): s.d = {}
    def put(s, name, x, y, z, rot=0., scale=1.): s.d.setdefault(str(name), []).append([round(float(v), 3) for v in (x, y, z, rot % (2 * math.pi), scale)])

def city(T):
    """Downtown blocks: each has a north row and a south row of buildings with a service alley between them."""
    cz = CITY_Z + KERB; names = list(CITY)
    for i in range(8):
        for j in range(8):
            x0, x1 = AVES[i] + AVE_W / 2 + WALK_A, AVES[i + 1] - AVE_W / 2 - WALK_A; y0, y1 = STREETS[j] + ST_W / 2 + WALK_S, STREETS[j + 1] - ST_W / 2 - WALK_S
            c = max(0, 1 - math.hypot((x0 + x1) / 2, (y0 + y1) / 2) / 330)
            if (i, j) == (4, 3): T.put("park", (x0 + x1) / 2, (y0 + y1) / 2, cz); continue
            if (i, j) == (6, 1): T.put("mall", (x0 + x1) / 2, (y0 + y1) / 2, cz); continue
            if (i, j) == (1, 6): T.put("building_site", (x0 + x1) / 2, (y0 + y1) / 2, cz); continue
            for side in (0, 1):
                x, last = x0, None
                while True:
                    fit = [n for n in names if CITY[n][0] <= x1 - x + .01 and n != last]
                    if not fit: break
                    w = np.array([CITY[n][3] * c + CITY[n][4] * (1 - c) ** 1.5 + 1e-6 for n in fit]); n = fit[rng.choice(len(fit), p=w / w.sum())]; W, dep, _, _, _ = CITY[n]
                    T.put(n, x + W / 2, (y0 + dep / 2) if side == 0 else (y1 - dep / 2), cz, 0 if side == 0 else math.pi); x += W + (0 if rng.random() < .75 else 2.4); last = n
            ya = (y0 + y1) / 2
            for x in np.arange(x0 + 6, x1 - 4, 11): T.put(rng.choice(["dumpster", "trashbag", "trashbag", "boxes"]), x + rng.uniform(-3, 3), ya + rng.uniform(-2, 2), cz, rng.uniform(0, 6.3))
    cars = ["sedan", "sedan", "hatch", "taxi", "van", "suv", "pickup"]
    def along(horizontal):
        lines, cross = (STREETS, AVES) if horizontal else (AVES, STREETS); half, walk = (ST_W / 2, WALK_S) if horizontal else (AVE_W / 2, WALK_A); chalf = (AVE_W if horizontal else ST_W) / 2
        for l in lines:
            for a, b in zip(cross[:-1], cross[1:]):
                for s in (-1, 1):
                    at = lambda t, off: (t, l + s * off) if horizontal else (l + s * off, t); face = (0 if s > 0 else math.pi) if horizontal else (-math.pi / 2 if s > 0 else math.pi / 2)
                    lo, hi = a + chalf + 9, b - chalf - 9
                    for k, t in enumerate(np.arange(lo, hi, 8.5)):
                        tree = (k + (s > 0)) % 3 == 1; x, y = at(t, half + .75)
                        if (k + (s > 0)) % 4 == 0: T.put("streetlight", x, y, cz, face)
                        elif tree: T.put("street_tree", x, y, cz, rng.uniform(0, 6.3), rng.uniform(.8, 1.15))
                        elif rng.random() < .5: T.put(rng.choice(["bin", "hydrant", "utility_box", "bollard", "bench", "newsbox", "trashbag"]), x, y, cz, face)
                    for t in np.arange(lo + 2, hi, 6.2):
                        if rng.random() < .42: x, y = at(t, half - 1.15); T.put(rng.choice(cars), x, y, CITY_Z, (0 if s < 0 else math.pi) + (0 if horizontal else math.pi / 2) + rng.normal(0, .02))
    along(True); along(False)
    for x in AVES:
        for y in STREETS:
            for sx, sy, r in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)):
                if (sx * sy) > 0: T.put("traffic_light", x + sx * (AVE_W / 2 + .7), y + sy * (ST_W / 2 + .7), cz, r * math.pi / 2)
            T.put("manhole", x + rng.uniform(-3, 3), y + rng.uniform(-3, 3), CITY_Z)
    for x in np.arange(-420, 430, 9): T.put("railing", x, -338, CITY_Z, 0)

def beside(T, H, road, names, step, off, a=0., b=1., jitter=0., other=None, both=True):
    """Lines a road with things that face it."""
    p = np.array(road["pts"]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p[:, :2], axis=0).T))]
    for d in np.arange(s[-1] * a + step / 2, s[-1] * b, step):
        x, y = np.interp(d, s, p[:, 0]), np.interp(d, s, p[:, 1]); x2, y2 = np.interp(d + 2, s, p[:, 0]), np.interp(d + 2, s, p[:, 1]); t = math.atan2(y2 - y, x2 - x)
        for side in ((1, -1) if both else (1,)):
            o = road["width"] / 2 + off + rng.uniform(-jitter, jitter); q = (x - math.sin(t) * o * side, y + math.cos(t) * o * side)
            if other is not None and other(*q, off): continue
            T.put(rng.choice(names), *q, zat(H, *q), t + (0 if side > 0 else math.pi))

def place(H, dry, north, inland, D, roads, rail):
    T = Things(); city(T)
    allp = np.vstack([np.array(r["pts"])[:, :2] for r in roads.values()] + [np.array(rail["pts"])[:, :2]]); own = lambda x, y, off: np.hypot(allp[:, 0] - x, allp[:, 1] - y).min() < off * .8
    # suburbs and village
    for n in ("sub_a", "sub_b", "sub_c"): beside(T, H, roads[n], ["house_a", "house_b", "house_c"], 24, 13, jitter=1.5, other=own); beside(T, H, roads[n], ["streetlight"], 48, 1.4, both=False); beside(T, H, roads[n], ["sedan", "suv", "hatch"], 57, 5, other=lambda x, y, o: False)
    vx, vy, vr, _ = REGIONS["village"]; vil = np.array(roads["village_road"]["pts"]); k = np.where(np.hypot(vil[:, 0] - vx, vil[:, 1] - vy) < vr * .75)[0]; f = lambda i: i / len(vil)
    beside(T, H, roads["village_road"], ["cottage_a", "cottage_b", "cottage_a", "village_shop"], 19, 9, f(k[0]), f(k[-1]), 2, own); T.put("church", vx + 20, vy + 62, zat(H, vx + 20, vy + 62), 0)
    # farms: a barn, a farmhouse and a silo beside each set of fields
    fields = []
    for x, y in ((950, 860), (1240, 960), (1020, 1110), (1330, 1010), (880, 1060)):
        T.put("barn", x, y, zat(H, x, y), rng.uniform(0, 3)); T.put("house_c", x + 34, y + 8, zat(H, x + 34, y + 8), .4); T.put("silo", x - 16, y + 10, zat(H, x - 16, y + 10)); fields.append([x + 10, y - 62, 120, 80, .1])
    # industry
    beside(T, H, roads["works_road"], ["warehouse", "factory", "warehouse", "workshop"], 62, 26, .12, 1, 0, own); T.put("power_plant", 1290, 120, zat(H, 1290, 120), 0)
    # port
    for i in range(5): T.put("crane", 840 + i * 74, -506, 3.2, 0)
    for r in range(4):
        for c in range(16):
            for lv in range(1 + int(rng.random() * 3.4)): T.put("container_" + "abcd"[int(rng.integers(4))], 830 + c * 13.2 + (r % 2) * .4, -462 + r * 16 + (lv % 2) * .1, 3.2 + lv * 2.6, 0)
    T.put("ship", 940, -532, 0, 0); T.put("ship", 1150, -900, 0, .6); T.put("warehouse", 1130, -400, 3.2, 0); T.put("boat", 560, -410, 0, 1.2); T.put("boat", 590, -440, 0, .3)
    # airport
    ax, ay = REGIONS["airport"][:2]; az = 7.0
    T.put("terminal", ax + 30, ay + 170, az, 0); T.put("control_tower", ax + 170, ay + 175, az)
    for i in range(3): T.put("airliner", ax - 50 + i * 62, ay + 105, az, math.pi / 2)
    for i in range(3): T.put("hangar", ax - 330 + i * 64, ay + 150, az, 0)
    T.put("light_plane", ax - 290, ay + 105, az, 1.9); T.put("light_plane", ax - 240, ay + 100, az, 1.5)
    # stations, far places
    T.put("station", 0, 372, CITY_Z, 0); i = int(np.argmin(np.hypot(RAIL[:, 0] - 1500, RAIL[:, 1] - 1330))); T.put("halt", RAIL[i, 0], RAIL[i, 1] + 9, rail["pts"][i][2], .3)
    T.put("train", 60, 352, CITY_Z + .1, 0)
    x, y, _, z = REGIONS["asylum"]; T.put("asylum", x, y + 14, z, 0); x, y, _, z = REGIONS["hideout"]
    for a in range(6): T.put("shack", x + 24 * math.cos(a), y + 20 * math.sin(a), z, a + 1.6)
    T.put("campfire", x, y, z); T.put("water_tower", 1650 + 120, 1250 - 70, zat(H, 1770, 1180)); T.put("cave", -480, 2130, zat(H, -480, 2130), 0); T.put("lighthouse", -620, -430, zat(H, -620, -430))
    for i in range(6): x, y = 2050 + i * 85, 760 + 40 * math.sin(i * 2); T.put("wind_turbine", x, y, zat(H, x, y), .5)
    for n in ("coast_highway", "east_bridge", "village_road", "north_road"): beside(T, H, roads[n], ["power_pole"], 52, 7, .06, 1, 0, lambda x, y, o: abs(x) < 430 and abs(y) < 330 or zat(H, x, y) < 2, False)
    # plants: how likely each kind is depends on height, slope, water and region
    gy, gx = np.gradient(H, AX[1] - AX[0]); slope = np.hypot(gx, gy); clear = np.zeros_like(H, bool)
    for n, (x, y, r, z) in REGIONS.items():
        if n not in ("forest", "mountains", "desert", "farms", "suburbs"): clear |= np.hypot(X - x, Y - y) < r * (1.05 if n != "village" else .55)
    dr = np.full_like(H, 1e9)
    for r in list(roads.values()) + [rail]: dr = np.minimum(dr, near(np.array(r["pts"])[:, :2])[0])
    for x, y, w, h, a in fields: clear |= (np.abs(X - x) < w / 2 + 4) & (np.abs(Y - y) < h / 2 + 4)
    built = np.array([[t[0], t[1]] for n, l in T.d.items() if n.startswith(("house", "cottage", "barn", "silo", "warehouse", "factory", "church", "shack", "asylum", "wind", "water_t", "power_pl", "halt", "station")) for t in l])
    ok = (H > 2.2) & ~clear & (dr > 11) & (D > 48); fx, fy, fr, _ = REGIONS["forest"]
    wood = np.clip(fbm(X, Y, 420, 4, 91) * 1.6 + 1.25 * (1 - smooth(fr * .6, fr * 1.3, np.hypot(X - fx, Y - fy))) + .5 * north - 1.6 * dry - .15, 0, 1)
    def scatter(name, dens, n, lo=.75, hi=1.3, gap=9):
        p = (dens * ok).ravel(); p = p / p.sum(); c = rng.choice(p.size, n, p=p); st = AX[1] - AX[0]
        x, y = X.ravel()[c] + rng.uniform(-st, st, n) / 2, Y.ravel()[c] + rng.uniform(-st, st, n) / 2
        for px, py in zip(x, y):
            if np.hypot(built[:, 0] - px, built[:, 1] - py).min() > gap: T.put(name, px, py, zat(H, px, py) - .1, rng.uniform(0, 6.3), rng.uniform(lo, hi))
    line = 1 - smooth(250, 330, H)
    scatter("pine", wood * line * (slope < .9) * smooth(35, 110, H + 40 * wood), 9000); scatter("broadleaf", wood * (1 - smooth(60, 140, H)) * (slope < .5) + .035 * (H < 80) * (1 - dry), 4200)
    scatter("shrub", (.25 + wood) * line * (slope < .8), 3500, .6, 1.5, 6); scatter("cactus", dry * (slope < .5), 700); scatter("dry_shrub", dry * (slope < .7), 1800, .6, 1.4)
    scatter("boulder", (north * smooth(.4, .9, slope) + dry * smooth(.3, .8, slope) + .01), 1500, .5, 2.6)
    return T, fields

def main():
    H, *m, roads, rail = build(); T, fields = place(H, *m, roads, rail); os.makedirs(BUILD, exist_ok=True)
    np.save(BUILD + "/height.npy", H.astype(np.float32)); np.save(BUILD + "/masks.npy", np.stack([m[0], m[1]]).astype(np.float32))
    lo, hi = -80.0, float(H.max()) + 5; ((np.clip(H[::-1], lo, hi) - lo) / (hi - lo) * 65535).astype("<u2").tofile(BUILD + "/height.r16")
    json.dump(dict(name="Saltmere", size=SIZE, grid=GRID, sea=SEA, height_range=[lo, hi], aves=AVES, streets=STREETS, ave_w=AVE_W, st_w=ST_W, walk=[WALK_A, WALK_S], kerb=KERB, city_z=CITY_Z,
                   regions={k: v for k, v in REGIONS.items()}, roads=roads, rail=rail, river=RIVER.round(1).tolist(), fields=fields, things=T.d), open(BUILD + "/world.json", "w"), separators=(",", ":"))
    print("height", round(float(H.min())), round(float(H.max())), "things", sum(map(len, T.d.values())), {k: len(v) for k, v in T.d.items()})
    return H, m
if __name__ == "__main__": main()
