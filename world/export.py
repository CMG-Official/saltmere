"""Exports the world for real-time engines. blender -b -P export.py -- [game] [engine]
game:   game/data/kit.bin + kit.json (packed, all prefabs and detail levels), people.glb, textures, world.json, height.bin
engine: build/engine/*.glb, one per prefab and detail level, with the same material names, for Unreal's Datasmith/Interchange importer"""
import sys, os, json, math, subprocess; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
import scene as S, mats, ground, people as P, props
from config import *
GAME = ROOT + "/game/data"; WORLD_UV = {"asphalt", "asphalt_dry", "pavement", "kerb", "road_paint", "road_yellow", "grass", "dirt", "sand", "gravel", "concrete_floor"}
LAYERS = ["asphalt", "pavement", "brick_red", "brick_dark", "concrete", "plaster", "limestone", "stone_wall", "corrugated", "rust", "roof_slate", "roof_tile", "wood", "bark", "grass", "forest", "rock", "sand", "snow", "dirt", "cloth", "leather", "marble", "tiles"]
def materials(used):
    out = []
    for n in used:
        d = dict(name=n, layer=-1, size=1, tint=[1, 1, 1], rough=.8, metal=0, glow=[0, 0, 0], bump=1, world=int(n in WORLD_UV), kind=0)
        if n in mats.TEX: t, size, tint, rf, metal, bump = mats.TEX[n]; d.update(layer=LAYERS.index(t), size=size, tint=list(tint), rough=rf, metal=metal, bump=bump)
        elif n in mats.PLAIN: c, r, m = mats.PLAIN[n]; d.update(tint=list(c), rough=r, metal=m)
        elif n in mats.GLOW: c, s = mats.GLOW[n]; d.update(tint=[.02] * 3, rough=.4, glow=[round(q * min(s, 60) ** .75, 3) for q in c])
        elif n in ("road_paint", "road_yellow"): d.update(layer=0, size=4, tint=[.62, .61, .57] if n == "road_paint" else [.6, .36, .04], kind=9)
        elif n.startswith("win_"): d.update(tint=[.012, .014, .017], rough=.07, kind=dict(win_dark=1, win_warm=2, win_cool=3)[n])
        elif n == "glass": d.update(tint=[.02, .022, .022], rough=.04, kind=4)
        elif n == "car_glass": d.update(tint=[.008, .010, .011], rough=.05)
        elif n == "car_paint": d.update(tint=[1, 1, 1], rough=.28, metal=.3, kind=5)
        elif n.startswith("reflect_"): d.update(tint=[.8, .07, .02] if "red" in n else [.85, .85, .8], rough=.35)
        elif n in ("leaf", "needles", "leaf_dry", "crop"): d.update(tint=dict(leaf=[.07, .12, .025], needles=[.025, .055, .021], leaf_dry=[.24, .19, .10], crop=[.30, .225, .09])[n], rough=.55, kind=6)
        elif n == "skin": d.update(tint=[.46, .25, .17], rough=.46, kind=7)
        elif n == "eye": d.update(tint=[.045, .03, .022], rough=.1)
        if n in ("cloth_jacket", "cloth_trousers", "hair"): d["kind"] = dict(cloth_jacket=10, cloth_trousers=11, hair=12)[n]
        if n in ("sig_red", "sig_green"): d["kind"] = 13 if n == "sig_red" else 14
        if n == "tail_red": d["kind"] = 15
        if n == "head_white": d["kind"] = 16
        out.append(d)
    return out
MATS = []
def mat_id(n):
    n = n.split(".")[0]
    if n not in MATS: MATS.append(n)
    return MATS.index(n)
def pack(me):
    """Unique corners as 16-byte vertices: position + material (4 x int16), normal (4 x int8), uv (2 x int16)."""
    me.calc_loop_triangles(); T = len(me.loop_triangles); li = np.empty(T * 3, np.int32); me.loop_triangles.foreach_get("loops", li); mi = np.empty(T, np.int32); me.loop_triangles.foreach_get("material_index", mi); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
    no = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3); uv = np.zeros(len(me.loops) * 2, np.float32)
    if me.uv_layers: me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2); ids = np.array([mat_id(m.name) for m in me.materials]); p = co[vi[li]][:, [0, 2, 1]] * [1, 1, -1]; n = no[li][:, [0, 2, 1]] * [1, 1, -1]; scale = float(np.abs(p).max()) + 1e-6; u = uv[li]
    a = np.zeros(len(li), dtype=[("p", "<i2", 4), ("n", "i1", 4), ("u", "<i2", 2)]); a["p"][:, :3] = np.round(p / scale * 32767); a["p"][:, 3] = np.repeat(ids[mi], 3); a["n"][:, :3] = np.round(n * 127); a["u"] = np.clip(np.round(u * 256), -32768, 32767); q, inv = np.unique(a.view("V16"), return_inverse=True); return q.tobytes(), inv.astype(np.uint32).ravel(), scale, len(q), [p.min(0).round(2).tolist(), p.max(0).round(2).tolist()]
def lod_list(n):
    if n in CITY: return [0, 1, 2]
    if n in ("street_tree", "broadleaf", "shrub", "dry_shrub"): return [0, 1, 4]
    if n == "pine": return [0, 1, 2]
    return [0, 1]
def game():
    os.makedirs(GAME, exist_ok=True); S.clear(); W = S.world(); blob = bytearray(); index = {}; names = sorted(set(W["things"]) & set(S.PREFABS)) + ["grass_tuft", "dry_tuft", "wheat", "barrier", "barrel", "litter", "flare", "lighttower"]
    def store(key, me):
        v, i, scale, n, box = pack(me); i = i.astype("<u2") if n < 65536 else i; o = len(blob); blob.extend(v); io = len(blob); blob.extend(i.tobytes()); blob.extend(b"\0" * (-len(blob) % 4)); index.setdefault(key, []).append(dict(v=o, n=n, i=io, c=len(i), w=i.dtype.itemsize, s=scale, box=box))
    for n in names:
        last = None
        for l in lod_list(n):
            me = S.prefab(n, l); t = sum(len(p.vertices) - 2 for p in me.polygons)
            if last and t > last * .9: continue
            store(n, me); last = t
    L = S.Land(); store("_city", S.to_mesh(ground.city(), "city")); r = ground.country(W); [r.p.pop(k, None) for k in ("cable",)]; store("_roads", S.to_mesh(r, "roads")); store("_fields", S.to_mesh(ground.fields(W, L.z), "fields"))
    for m in ("skin", "eye", "cloth_jacket", "cloth_trousers", "cloth_pack", "leather", "sole", "hair", "paint_red", "metal_galv", "reflect_red", "reflect_white", "paint_yellow", "flood", "lamp", "bulb"): mat_id(m)
    mats.GLOW.setdefault("bulb", ((1, .9, .75), 120)); people(); __import__("gzip").open(GAME + "/kit.bin.gz", "wb", 9).write(bytes(blob)); json.dump(dict(mats=materials(MATS), layers=LAYERS, kit=index), open(GAME + "/kit.json", "w"), separators=(",", ":"))
    H = L.H; lo, hi = W["height_range"]; (np.clip((H - lo) / (hi - lo), 0, 1) * 65535).astype("<u2").tofile(GAME + "/height.bin"); dry = np.load(BUILD + "/masks.npy")[0]; (np.clip(dry[::2, ::2], 0, 1) * 255).astype("u1").tofile(GAME + "/dry.bin"); W["things"] = {k: [[round(q[0], 2), round(q[1], 2), round(q[2], 2), round(q[3], 2), round(q[4], 2)] for q in v] for k, v in W["things"].items()}
    json.dump(W, open(GAME + "/world.json", "w"), separators=(",", ":")); textures(); print("kit", len(blob) // 1024, "KB,", len(index), "prefabs,", len(MATS), "materials"); print({k: [q["c"] // 3 for q in v] for k, v in index.items()})
def people():
    """Characters with skeleton, 14 movements and three detail levels. The material number travels in a second UV map."""
    bpy.ops.wm.open_mainfile(filepath=BUILD + "/people.blend"); S._cache.clear(); rigs = [o for o in bpy.data.objects if o.type == "ARMATURE"]; plain = bpy.data.materials.new("person")
    for r in rigs:
        for b in r.pose.bones: b.rotation_mode = "QUATERNION"
        m = [o for o in bpy.data.objects if o.type == "MESH" and o.parent == r][0]; me = m.data; ids = [mat_id(q.name) for q in me.materials]; uv = me.uv_layers.new(name="mat"); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); x = np.repeat(np.array(ids)[mi], lt); d = np.zeros(len(x) * 2, np.float32); d[::2] = (x + .5) / 128; uv.data.foreach_set("uv", d)
        for l, ratio in ((0, .30), (1, .09), (2, .022)):
            c = m.copy(); c.data = me.copy(); c.name = c.data.name = f"{m.name}_{l}"; bpy.context.scene.collection.objects.link(c); c.modifiers.clear(); q = c.modifiers.new("d", "DECIMATE"); q.ratio = ratio; q.delimit = {"MATERIAL"}; P.only(c); bpy.ops.object.modifier_apply(modifier="d"); c.data.materials.clear(); c.data.materials.append(plain); [setattr(p, "material_index", 0) for p in c.data.polygons]; c.data.validate(); c.data.shade_smooth(); c.modifiers.new("Armature", "ARMATURE").object = r; c.parent = r; print(c.name, sum(len(p.vertices) - 2 for p in c.data.polygons))
        bpy.data.objects.remove(m)
    sexes = {"rig_woman": "f"}
    for r in rigs[:1] + [r for r in rigs if r.name == "rig_woman"]: pass
    P.bake(rigs[0], "m"); bpy.ops.export_scene.gltf(filepath=GAME + "/people.glb", export_format="GLB", export_animations=True, export_animation_mode="NLA_TRACKS", export_yup=True, export_skins=True, export_all_influences=False, export_materials="PLACEHOLDER", export_normals=True, export_tangents=False, export_optimize_animation_size=True, export_force_sampling=True, export_def_bones=False); print("people.glb", os.path.getsize(GAME + "/people.glb") // 1024, "KB")
def people_only(): MATS.extend(m["name"] for m in json.load(open(GAME + "/kit.json"))["mats"]); people()
def textures(px=512):
    """Colour + roughness and normal maps, shrunk for the browser with ffmpeg."""
    for t in LAYERS:
        a = f"{ASSETS}/{t}"; subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a + "_c.jpg", "-vf", f"scale={px}:{px}:flags=lanczos", "-q:v", "4", f"{GAME}/{t}_c.jpg"], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a + "_n.jpg", "-i", a + "_arm.jpg", "-filter_complex", f"[0]scale={px}:{px}:flags=lanczos,setsar=1,format=gbrp[n];[1]scale={px}:{px}:flags=lanczos,setsar=1,format=gbrp[r];[n][r]mergeplanes=0x001002:gbrp", "-q:v", "3", f"{GAME}/{t}_n.jpg"], check=True)
def engine():
    out = BUILD + "/engine"; os.makedirs(out, exist_ok=True); S.clear(); W = S.world()
    for n in sorted(set(W["things"]) & set(S.PREFABS)):
        for l in lod_list(n):
            o = S.add(S.prefab(n, l), f"SM_{n}_LOD{l}"); P.only(o); bpy.ops.export_scene.gltf(filepath=f"{out}/SM_{n}_LOD{l}.glb", export_format="GLB", use_selection=True, export_yup=True, export_materials="PLACEHOLDER", export_animations=False); bpy.data.objects.remove(o)
    L = S.Land(); r = ground.country(W); [r.p.pop(k, None) for k in ("cable",)]
    for n, k in (("city", ground.city()), ("roads", r), ("fields", ground.fields(W, L.z))):
        o = S.add(S.to_mesh(k, n), f"SM_ground_{n}"); P.only(o); bpy.ops.export_scene.gltf(filepath=f"{out}/SM_ground_{n}.glb", export_format="GLB", use_selection=True, export_yup=True, export_materials="PLACEHOLDER", export_animations=False)
    print("engine files", len(os.listdir(out)))
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["game"]; [dict(game=game, engine=engine, people=people_only)[k]() for k in a]
