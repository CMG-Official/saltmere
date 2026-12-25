"""The pictures. blender -b -P shots.py -- name out.png width height samples"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Matrix, Vector
import scene as S, render as R, mats, ground, people as P
from config import *
Z = CITY_Z; W = S.world(); L = S.Land(); AMBER, RED, TEAL = (1, .50, .13), (1, .035, .02), (.16, .85, .72)
def cast(who, clip, t, x, y, z, rot, colour=None):
    """Brings in a posed person. rot 0 faces south (-y)."""
    rig = bpy.data.objects.get("rig_" + who)
    if not rig:
        with bpy.data.libraries.load(BUILD + "/people.blend") as (a, b): b.objects = [n for n in a.objects if n in (who, "rig_" + who)]
        for o in b.objects:
            for q in o.data.materials if o.type == "MESH" else []: pass
            if o.type == "MESH":
                for i, m in enumerate(o.data.materials):
                    if m and m.name.split(".")[0] != "eye": n = m.name.split(".")[0]; m.name = "old_" + n; o.data.materials[i] = mats.make(n)
        rig = bpy.data.objects["rig_" + who]
    src = bpy.data.objects[who]; r = rig.copy(); m = src.copy(); [bpy.context.scene.collection.objects.link(o) for o in (r, m)]; m.parent = r; m.modifiers["Armature"].object = r; r.location = (x, y, z); r.rotation_euler = (0, 0, rot); P.clip(r, "f" if who == "woman" else "m", clip, t); return r
def lamps(W, cam, reach=70, color=(1, .58, .22), power=900, dead=()):
    """Real lights under the street lamps near the camera; the bulbs themselves only glow."""
    for i, (x, y, z, r, s) in enumerate(W["things"]["streetlight"]):
        if math.hypot(x - cam[0], y - cam[1]) > reach or i in dead: continue
        q = Matrix.Rotation(r, 3, "Z") @ Vector((0, -2.45, 8.1)); R.light("SPOT", (x + q.x, y + q.y, z + q.z), color, power, .12, (x + q.x, y + q.y, z), 135, .7)
def city_ground(): S.add(S.to_mesh(ground.city(), "city"))
def wet(v, night=1.): mats.WET, mats.NIGHT = v, night
def clear_of(cars=(), rest=()):
    """Keeps parked cars and small things out of the given rectangles."""
    def keep(n, x, y): return not any(a <= x <= c and b <= y <= d for a, b, c, d in (cars if n in S.vehicles.PREFABS else rest if n in S.props.PREFABS else ()))
    return keep
def sodium():
    """Night, rain just over, one flood lamp left burning at the crossing."""
    wet(1.); cam = (1.35, -62.2, Z + 1.75); look = (.35, -40, Z + 1.75); city_ground(); S.populate(W, cam, look, 62, 230, 26, keep=clear_of([(1, -64, 9, -26), (-9, -63, -2, -50)]))
    R.sky(plain=(.10, .16, .24), strength=.02); cast("hero", "walk", .04, -.12, -57.6, Z, math.pi + .16); cast("man", "walk", .3, -2.3, -35, Z, .25); cast("man", "idle", .4, -4.6, -29, Z, 1.2); cast("woman", "walk", .55, 6.9, -41, Z + KERB, .2)
    o = S.put("sedan", 5.2, -50.2, Z, math.pi / 2 - .30); o.color = (.30, .31, .32, 1); o = S.put("suv", 3.2, -27, Z, math.pi / 2 + .5); o.color = (.02, .02, .022, 1)
    for x, y, r in ((2.5, -43.2, .16), (5.6, -42.6, .05)): S.put("barrier", x, y, Z, r)
    S.put("barrel", .55, -43.7, Z); S.put("barrel", 3.95, -42.7, Z); S.put("barrel", 1.6, -40.2, Z + .3, 0, 1); S.put("flare", 1.75, -46.3, Z, .7); R.light("POINT", (1.98, -46.2, Z + .25), RED, 420, .05); R.fog((.2, -47.6, Z, 4.6, -39, Z + 3.4), .10, (.95, .9, .9), .3, .95, .55, 1.1); S.put("flare", 4.6, -40.6, Z, 2); R.light("POINT", (4.6, -40.4, Z + .25), RED, 500, .05)
    for i, (x, y) in enumerate(((-1.5, -57), (2, -51), (-3, -47), (1, -42))): S.put("litter", x, y, Z + .004, i * 1.3, 1, 0, i % 3)
    R.light("SPOT", (-2.6, -10, Z + 8.5), (1, .40, .07), 52000, .35, (-1.2, -44, Z + .5), 85, .5); R.light("SPOT", (-1.4, -9, Z + 8.7), (1, .40, .07), 16000, .35, (3, -40, Z + 2), 80, .5); S.put("lighttower", -2, -9, Z)
    lamps(W, cam, 60, (.55, .95, .80), 60); R.fog((-140, -100, Z - .5, 140, 160, Z + 70), .017, (.95, .95, .95), .60); R.camera(cam, look, 55, 5.0, 2.8); R.setup(960, 540, 48, volume=True, exposure=-.35, look="AgX - High Contrast")
def spot_of(name, rot, near=(0, 0)):
    return min((t for t in W["things"][name] if abs(t[3] - rot) < .01), key=lambda t: math.hypot(t[0] - near[0], t[1] - near[1]))
def headlights(x, y, z, rot, power=900, color=(1, .86, .66)):
    d = Vector((math.cos(rot), math.sin(rot), 0)); n = Vector((-d.y, d.x, 0))
    for s in (-1, 1): p = Vector((x, y, z + .68)) + d * 2.46 + n * s * .66; R.light("SPOT", p, color, power, .06, p + d * 10 - Vector((0, 0, .7)), 62, .8); b = S.Kit(); b.obox("bulb", tuple(p + d * .01), (.02, .2, .1), rot); S.add(S.to_mesh(b, "bulb"))
def neon():
    """Shops still open in the rain, cold light from the crossing, people on their way home."""
    wet(1.); t = spot_of("walkup_a", 0, (-140, -60)); fx, fy = t[0], t[1] - 11; cam = (fx - 10.5, fy - 2.7, Z + KERB + 1.62); look = (fx + 9, fy - 3.4, Z + 2.05); city_ground(); mats.GLOW["bulb"] = ((1, .9, .75), 120); S.populate(W, cam, look, 66, 260, 30, keep=clear_of([(fx - 14, fy - 14, fx + 12, fy - 5.5)], [(fx - 14, fy - 5, fx - 2, fy)]))
    R.sky(plain=(.10, .30, .34), strength=.03); f = Z + KERB; cast("hero", "walk", .06, fx - 5.6, fy - 2.65, f, math.pi / 2 + .08); cast("woman", "walk", .5, fx + 1.8, fy - 3.35, f, -math.pi / 2 - .1); cast("man", "talk", .3, fx + 6.4, fy - 1.3, f, .9); cast("man", "idle", .2, fx + 7.3, fy - 1.9, f, -2.3)
    o = S.put("taxi", fx + 9, fy - 9.2, Z, math.pi + .03); headlights(fx + 9, fy - 9.2, Z, math.pi + .03, 700); o = S.put("sedan", fx + 24, fy - 6.4, Z, 0); o.color = (.02, .03, .06, 1); S.put("litter", fx - 3, fy - 6.2, Z + .004); S.put("litter", fx + 3, fy - 2.4, f + .004, 1)
    R.light("SPOT", (fx + 62, fy - 13, Z + 9), TEAL, 60000, .4, (fx + 8, fy - 6, Z), 80, .5); lamps(W, cam, 60, (.6, 1, .85), 260); R.fog((cam[0] - 60, fy - 60, Z - .5, cam[0] + 200, fy + 40, Z + 60), .013, (.93, .97, 1), .55); R.camera(cam, look, 58, 5.2, 2.4); R.setup(960, 540, 48, volume=True, exposure=.25, look="AgX - Medium High Contrast")
def meadow(name, cam, look, n, near, far, half, size=(.7, 1.5), skip=lambda a, b: False):
    """Grass in front of the camera, thick close by and thinner further out."""
    r = np.random.default_rng(8); d = math.atan2(look[1] - cam[1], look[0] - cam[0])
    for i in range(n):
        q = near + (far - near) * r.random() ** 1.7; t = d + r.uniform(-half, half); a, b = cam[0] + q * math.cos(t), cam[1] + q * math.sin(t)
        if not skip(a, b): S.put(name if r.random() < .8 or name == "wheat" else ("dry_tuft" if name == "grass_tuft" else "grass_tuft"), a, b, float(L.z(a, b)) - .01, r.uniform(0, 6), r.uniform(*size), 0 if q < 14 else 1)
def haze(box, d, col=(1, 1, 1), g=.55): return R.fog(box, d, col, g)
def skyline():
    """Low sun over the port, the bridge, downtown and the northern range."""
    wet(0., .05); cam = (1210, -760, 74); look = (60, 260, 62); city_ground(); S.terrain(W, L, None, 2); S.sea(); S.add(S.to_mesh(ground.country(W), "roads")); S.populate(W, cam, look, 46, 3200, 0, lod_at=(500, 1100), min_px=.0042, skip=("shrub", "dry_shrub", "litter"))
    R.sky(1.0, 7.5, -100, 1.6); haze((-3000, -1500, -2, 1500, 3000, 420), .00016, (1, .97, .94), .6); R.camera(cam, look, 40); R.setup(960, 540, 48, volume=True, exposure=.1, bounces=4)
def asylum():
    """The hospital that closed forty years ago. Cold morning fog, one window still lit."""
    wet(.35, .9); x, y, _, z = REGIONS["asylum"]; g = lambda a, b: float(L.z(a, b)); cam = (x + 7.5, y - 49, g(x + 7.5, y - 49) + 1.9); look = (x - 1, y + 10, z + 6.6); S.terrain(W, L, (x - 1100, y - 300, x + 1000, y + 1000), 1); S.populate(W, cam, look, 60, 900, 40, lod_at=(90, 200)); hx, hy = x + 5.6, y - 43.2; cast("hero", "walk", .05, hx, hy, g(hx, hy), math.pi + .1)
    r = np.random.default_rng(4)
    for i in range(190):
        a, b = x + r.uniform(-85, 85), y + r.uniform(-40, 75)
        if abs(a - x - 1) > (17 + (y - 6 - b) * -.12 if b < y - 6 else 52): S.put("pine", a, b, g(a, b) - .2, r.uniform(0, 6), r.uniform(.7, 1.35))
    for i in range(420): a, b = x + r.uniform(-40, 40), y + r.uniform(-47, 2); (abs(a - x - 2) > 2.4 + r.uniform(0, 2)) and S.put("dry_shrub", a, b, g(a, b) - .05, r.uniform(0, 6), r.uniform(.25, .8), 1)
    for a, b, t in ((9.5, -40, .4), (-4.5, -36, 2.2)): S.put("litter", x + a, y + b, g(x + a, y + b) + .01, t)
    S.put("van", x - 15, y - 12, z, 2.5); k = S.Kit(); k.quad("win_warm", (x + 10.05, y + 6.79, z + 9.1), (x + 11.25, y + 6.79, z + 9.1), (x + 11.25, y + 6.79, z + 11.3), (x + 10.05, y + 6.79, z + 11.3), uv=[(0, 0), (1, 0), (1, 1), (0, 1)]); S.add(S.to_mesh(k, "last_light")); R.light("POINT", (x + 10.65, y + 6.2, z + 10.2), (1, .5, .2), 60, .3); meadow("dry_tuft", cam, look, 3600, 1.2, 40, .62, (.6, 1.3), lambda a, b: abs(a - x - 3.5) < 1.5 + .25 * math.sin(b)); R.sky(plain=(.42, .56, .72), strength=1.15); R.light("SUN", (0, 0, 500), (1, .80, .60), 3.2, .03, (-300, -170, 420)); haze((x - 160, y - 80, z - 30, x + 160, y + 160, z + 60), .0085, (.92, .96, 1), .5); R.camera(cam, look, 54, 6., 4); R.setup(960, 540, 48, volume=True, exposure=.6, bounces=4)
def hideout():
    """A settlement that is not on any map, in the dry east."""
    wet(0., .8); x, y, _, z = REGIONS["hideout"]; g = lambda a, b: float(L.z(a, b)); cam = (x - 13, y - 27, g(x - 13, y - 27) + 1.9); look = (x + 7, y + 14, z + 4.2); S.terrain(W, L, (x - 700, y - 300, x + 420, y + 1300), 1); S.populate(W, cam, look, 60, 1300, 30, lod_at=(80, 200)); cast("man", "talk", .2, x + 2.2, y + .6, g(x + 2.2, y + .6), 1.7); cast("woman", "idle", .3, x - 1.9, y + 1.2, g(x - 1.9, y + 1.2), .9); hx, hy = x - 10.6, y - 20.8; cast("hero", "walk", .05, hx, hy, g(hx, hy), math.pi - .5); S.put("pickup", x + 11, y - 6, g(x + 11, y - 6), 2.2).color = (.25, .10, .04, 1); S.put("barrel", x + 4.5, y - 4, z); S.put("boxes", x - 7, y + 3, z); r = np.random.default_rng(6)
    for i in range(160): a, b = x + r.uniform(-34, 34), y + r.uniform(-26, 30); math.hypot(a - x, b - y) > 5 and S.put("dry_shrub", a, b, g(a, b) - .04, r.uniform(0, 6), r.uniform(.2, .6), 1)
    for i in range(26): a, b = x + r.uniform(-40, 40), y + r.uniform(-25, 40); math.hypot(a - x, b - y) > 8 and S.put("boulder", a, b, g(a, b) - .1, r.uniform(0, 6), r.uniform(.12, .5))
    R.light("POINT", (x, y, z + 1.1), (1, .42, .12), 2600, .3); R.sky(1.5, 2.2, -62, 2.2); haze((x - 650, y - 280, z - 60, x + 400, y + 1250, z + 160), .0011, (1, .95, .9), .6); R.camera(cam, look, 54, 8, 4); R.setup(960, 540, 48, volume=True, exposure=.95, bounces=4)
def valley():
    """Morning mist over the farms, the village and the railway."""
    wet(0., .12); g = lambda a, b: float(L.z(a, b)); cx, cy = 1330, 897; cam = (cx, cy, g(cx, cy) + 2.6); look = (1392, 1050, g(1392, 1050) + 5.5); S.terrain(W, L, (900, 600, 3000, 3000), 1); S.add(S.to_mesh(ground.country(W), "roads")); S.add(S.to_mesh(ground.fields(W, L.z), "fields")); S.populate(W, cam, look, 58, 1900, 30, lod_at=(160, 500))
    meadow("grass_tuft", cam, look, 2600, 1., 26, .6, (.8, 1.7), lambda a, b: b > 906); meadow("wheat", cam, look, 5200, 3, 62, .52, (.85, 1.12), lambda a, b: b < 908); cast("worker", "walk", .05, cx + 6.2, cy + 13, g(cx + 6.2, cy + 13), math.pi - .4); R.sky(1., 11, 100, 1.4); haze((750, 650, 0, 2700, 2300, 82), .0011, (1, .98, .95), .6); R.camera(cam, look, 46); R.setup(960, 540, 48, volume=True, exposure=-.1, bounces=4)
SHOTS = {n: f for n, f in globals().items() if n in ("sodium", "neon", "skyline", "asylum", "hideout", "valley")}
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; S.clear(); SHOTS[a[0]](); s = bpy.context.scene; s.render.resolution_x, s.render.resolution_y, s.cycles.samples = int(a[2]), int(a[3]), int(a[4])
    if len(a) > 5: bpy.ops.wm.save_as_mainfile(filepath=a[5])
    R.go(a[1])
