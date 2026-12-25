"""Turns kits and the world plan into a Blender scene, placing only what a shot can see."""
import json, math, os, sys, zlib
import bpy, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import buildings_city, buildings_far, props, vehicles, ground, mats
from config import *
from meshkit import Kit
PREFABS = {**buildings_city.PREFABS, **buildings_far.PREFABS, **props.PREFABS, **vehicles.PREFABS}
CAR_COLOURS = [(.02, .022, .025), (.55, .56, .57), (.20, .21, .22), (.012, .03, .09), (.22, .012, .012), (.6, .6, .56), (.03, .07, .05), (.09, .05, .03)]
def to_mesh(kit, name, angle=38):
    me = bpy.data.meshes.new(name); V, L, S_, M, U = [], [], [], [], []; o = 0
    for i, (m, P) in enumerate(kit.p.items()):
        me.materials.append(mats.make(m)); V += P["v"]
        for f in P["f"]: L += [q + o for q in f]; S_.append(len(f)); M.append(i)
        U += P["uv"]; o += P["n"]
    V = np.concatenate(V).astype(np.float32); S_ = np.array(S_, np.int32); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(len(L)); me.loops.foreach_set("vertex_index", np.array(L, np.int32)); me.polygons.add(len(S_)); me.polygons.foreach_set("loop_start", np.r_[0, np.cumsum(S_)[:-1]].astype(np.int32)); me.polygons.foreach_set("material_index", np.array(M, np.int32))
    uv = me.uv_layers.new(name="UVMap"); uv.data.foreach_set("uv", np.array(U, np.float32).ravel()); me.update(calc_edges=True); me.validate(); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(angle)); return me
_cache = {}
def prefab(name, lod=0, seed=0):
    key = (name, lod, seed)
    if key not in _cache: k = Kit(zlib.crc32(f"{name}{seed}".encode()) % 9999); PREFABS[name](k, lod); _cache[key] = to_mesh(k, f"{name}_LOD{lod}_{seed}")
    return _cache[key]
def add(me, name=None, M=None, coll=None):
    o = bpy.data.objects.new(name or me.name, me); (coll or bpy.context.scene.collection).objects.link(o)
    if M is not None: o.matrix_world = M
    return o
def put(name, x, y, z, rot=0., s=1., lod=0, seed=0): return add(prefab(name, lod, seed), M=Matrix.Translation((x, y, z)) @ Matrix.Rotation(rot, 4, "Z") @ Matrix.Scale(s, 4))
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True); _cache.clear()
def world(): return json.load(open(BUILD + "/world.json"))
class Land:
    def __init__(s): s.H = np.load(BUILD + "/height.npy")
    def z(s, x, y):
        f = lambda v: np.clip((np.asarray(v, float) + SIZE / 2) / SIZE * (GRID - 1), 0, GRID - 1.001); a, b = f(x), f(y); i, j = np.floor(a).astype(int), np.floor(b).astype(int); u, v = a - i, b - j; H = s.H; return (H[j, i] * (1 - u) + H[j, i + 1] * u) * (1 - v) + (H[j + 1, i] * (1 - u) + H[j + 1, i + 1] * u) * v
def terrain(W, land, box=None, step=1):
    """The land as one mesh; step 2 or 4 makes it lighter for shots where it is far away."""
    H = land.H; idx = np.arange(0, GRID, step); ax = np.linspace(-SIZE / 2, SIZE / 2, GRID)[idx]; ix = idx[(ax >= box[0]) & (ax <= box[2])] if box else idx; iy = idx[(ax >= box[1]) & (ax <= box[3])] if box else idx; A = np.linspace(-SIZE / 2, SIZE / 2, GRID); X, Y = np.meshgrid(A[ix], A[iy]); Z = H[np.ix_(iy, ix)].copy()
    Z[(np.abs(X) < 368) & (Y > -340) & (Y < 290)] = CITY_Z - 1.2                       # the street mesh covers this part
    n, m = Z.shape; me = bpy.data.meshes.new("terrain"); me.vertices.add(n * m); me.vertices.foreach_set("co", np.stack([X, Y, Z], -1).astype(np.float32).ravel()); r, c = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij"); a = (r * m + c).ravel(); q = np.stack([a, a + 1, a + m + 1, a + m], -1).astype(np.int32); me.loops.add(q.size); me.loops.foreach_set("vertex_index", q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set("loop_start", np.arange(0, q.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    dry = np.load(BUILD + "/masks.npy")[0][np.ix_(iy, ix)]; T = W["things"]; w = np.zeros((GRID, GRID), np.float32)
    for x, y, *_ in T["pine"] + T["broadleaf"]: w[int((y + SIZE / 2) / 6), int((x + SIZE / 2) / 6)] += 1
    for _ in range(3): w = (w + np.roll(w, 1, 0) + np.roll(w, -1, 0) + np.roll(w, 1, 1) + np.roll(w, -1, 1)) / 5
    col = me.color_attributes.new("land", "FLOAT_COLOR", "POINT"); col.data.foreach_set("color", np.stack([dry, np.clip(w[np.ix_(iy, ix)] * 5, 0, 1), dry * 0, dry * 0 + 1], -1).astype(np.float32).ravel()); me.materials.append(mats.make("terrain")); return add(me)
def sea(size=9000): k = Kit(); k.quad("sea", (-size, -size, SEA), (size, -size, SEA), (size, size, SEA), (-size, size, SEA)); return add(to_mesh(k, "sea"))
def populate(W, cam, target, fov, far=600., near_all=30., lod_at=(45, 160), skip=(), min_px=0., only=None, keep=None):
    """Places the plan's things: everything close by, and further away only what is inside the view."""
    c = np.array(cam); d = np.array(target) - c; d = d / np.linalg.norm(d); cosv = math.cos(min(math.radians(fov) * .5 + .28, 1.5)); n = 0; rng = np.random.default_rng(5)
    for name, l in W["things"].items():
        if name in skip or name not in PREFABS or (only and name not in only): continue
        size = dict(CITY).get(name, (0, 0, 0))[2]; big = max(size, dict(mall=40, park=40, power_plant=100, ship=100, asylum=40, building_site=60, terminal=90, station=90, train=80, crane=60).get(name, 12 if name in buildings_far.PREFABS else 4))
        for i, (x, y, z, r, s) in enumerate(l):
            v = np.array([x, y, z + big * .3]) - c; q = float(np.linalg.norm(v))
            if q > near_all + big * .7 and (float(v @ d) / q < cosv - big / q * .9 or q > far * (1 if big < 10 else 2.2 if big < 30 else 5)): continue
            if min_px and big / q < min_px: continue
            if keep and not keep(name, x, y): continue
            lod = 0 if q < lod_at[0] + big * .6 else 1 if q < lod_at[1] + big or name not in buildings_city.CITY else 2; o = put(name, x, y, z, r, s, lod, i % 3 if name in buildings_city.CITY else 0); n += 1
            if name in vehicles.PREFABS: o.color = (*CAR_COLOURS[zlib.crc32(f"{x}{y}".encode()) % 8], 1)
    print("placed", n, "objects,", len(_cache), "meshes"); return n
