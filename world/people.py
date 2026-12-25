"""Characters: a CC0 body mesh, clothes draped on it by cloth simulation, a skeleton with Unreal's bone names, and movement.
Faces -y, stands on z = 0. blender -b -P people.py  -> build/people.blend"""
import glob, math, os, sys
import bpy, bmesh, numpy as np
from mathutils import Matrix, Vector, Quaternion
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mats
from config import *
from meshkit import Kit
SRC = glob.glob(os.path.expanduser("~/tools/blender-dl/humans/**/*.blend"), recursive=True)
# joints for the man; the left side is +x
J = dict(m=dict(pelvis=(0, .0, .92), spine_01=(0, -.005, 1.0), spine_02=(0, .0, 1.12), spine_03=(0, .012, 1.24), neck_01=(0, .025, 1.40), head=(0, -.01, 1.485), top=(0, -.02, 1.69), clavicle=(.025, .0, 1.345), upperarm=(.178, .018, 1.325), lowerarm=(.280, .022, 1.095), hand=(.384, -.03, .845), finger=(.425, -.075, .745), thigh=(.092, .0, .88), calf=(.128, -.004, .49), foot=(.165, .055, .085), ball=(.195, -.062, .025), toe=(.205, -.13, .02)),
         f=dict(pelvis=(0, .0, .91), spine_01=(0, -.005, .98), spine_02=(0, -.01, 1.09), spine_03=(0, .0, 1.2), neck_01=(0, .012, 1.36), head=(0, -.02, 1.445), top=(0, -.03, 1.645), clavicle=(.02, .0, 1.315), upperarm=(.155, .012, 1.295), lowerarm=(.238, .012, 1.06), hand=(.35, -.03, .82), finger=(.40, -.07, .725), thigh=(.088, .0, .865), calf=(.108, -.01, .48), foot=(.122, .045, .08), ball=(.14, -.065, .025), toe=(.15, -.14, .02)))
CHAIN = [("pelvis", "spine_01", "root"), ("spine_01", "spine_02", "pelvis"), ("spine_02", "spine_03", "spine_01"), ("spine_03", "neck_01", "spine_02"), ("neck_01", "head", "spine_03"), ("head", "top", "neck_01")]
SIDE = [("clavicle", "upperarm", "spine_03"), ("upperarm", "lowerarm", "clavicle"), ("lowerarm", "hand", "upperarm"), ("hand", "finger", "lowerarm"), ("thigh", "calf", "pelvis"), ("calf", "foot", "thigh"), ("foot", "ball", "calf"), ("ball", "toe", "foot")]
def link(o): bpy.context.scene.collection.objects.link(o); return o
def only(o):
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); bpy.context.view_layer.objects.active = o
def load(sex):
    n = f"GEO-body_{'male' if sex == 'm' else 'female'}_realistic"
    with bpy.data.libraries.load(SRC[0]) as (a, b): b.objects = [x for x in a.objects if x.startswith(n)]
    body = next(o for o in b.objects if o.name.startswith(n) and "eye" not in o.name); out = [body]; body.modifiers.clear(); link(body); off = body.location.copy()
    for o in b.objects:
        if o is not body and o.type == "MESH": link(o); bpy.context.view_layer.update(); w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w; o.location -= off; out.append(o)
    body.location = (0, 0, 0); bpy.context.view_layer.update()
    for o in out: o.data.transform(o.matrix_world); o.matrix_world = Matrix(); o.data.materials.clear(); o.animation_data_clear()
    body.data.materials.append(mats.make("skin")); [o.data.materials.append(eye()) for o in out[1:]]; [o.data.shade_smooth() for o in out]
    for l in list(body.data.uv_layers)[1:]: body.data.uv_layers.remove(l)
    return body, out[1:]
def eye():
    m = bpy.data.materials.get("eye") or bpy.data.materials.new("eye"); g = mats.G(m); z = g.n("ShaderNodeSeparateXYZ", {0: g.n("ShaderNodeTexCoord").outputs["Generated"]}).outputs; d = g.math("SQRT", g.math("ADD", g.math("POWER", g.math("SUBTRACT", z[0], .5), 2.), g.math("POWER", g.math("SUBTRACT", z[2], .5), 2.))); c = g.mix(g.ramp(d, .20, .24), g.mix(g.ramp(d, .08, .1), (.002, .002, .002), (.09, .05, .025)), (.62, .58, .54)); g.out(g.bsdf(Base_Color=c, Roughness=.05)); return m
def relax_hands(body, sex):
    """Curls the fingers a little and closes the gaps between them, the way a hand hangs."""
    j = J[sex]
    for k in (1, -1):
        w, f = Vector(j["hand"]), Vector(j["finger"]); w.x *= k; f.x *= k; d = (f - w).normalized(); side = Vector((0, -1, 0)); side = (side - d * side.dot(d)).normalized(); palm = d.cross(side) * k; palm = palm if palm.x * k < 0 else -palm
        for v in body.data.vertices:
            q = v.co - w; u = q.dot(d)
            if u < .045 or q.length > .26 or v.co.x * k < .25: continue
            a, b = q.dot(side), q.dot(palm); thumb = a > .038 and u < .11
            if thumb: a = .038 + (a - .038) * .55; v.co = w + d * u + side * a + palm * (b + .012); continue
            a *= 1 - .22 * min(1, max(0, (u - .07) / .05)); e = max(0, u - .085); R = .058; t = min(e / R, 1.25); r = R - b; x = .085 + r * math.sin(t) + max(0, e - 1.25 * R) * math.cos(1.25) if e > 0 else u; y = R - r * math.cos(t) + max(0, e - 1.25 * R) * math.sin(1.25) if e > 0 else b; v.co = w + d * x + side * a + palm * y
def arm_x(z, sex): return (.185 if sex == "m" else .15) + np.maximum((1.225 if sex == "m" else 1.2) - z, 0) * (.35 if sex == "m" else .42)
def cut(body, name, keep, offset, mat, sub=1, relax=6):
    """Copies the part of the body where keep(x, y, z, is_arm) holds and lifts it off the skin."""
    me = body.data.copy(); o = link(bpy.data.objects.new(name, me)); me.materials.clear(); me.materials.append(mats.make(mat)); bm = bmesh.new(); bm.from_mesh(me); bm.normal_update()
    dead = [v for v in bm.verts if not keep(abs(v.co.x), v.co.y, v.co.z, abs(v.co.x) > arm_x(v.co.z, body["sex"]) and v.co.z < 1.5)]; bmesh.ops.delete(bm, geom=dead, context="VERTS"); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    seen, best = set(), []                                     # drop crumbs
    for v in bm.verts:
        if v in seen: continue
        st, isl = [v], []; seen.add(v)
        while st: a = st.pop(); isl.append(a); [seen.add(b) or st.append(b) for e in a.link_edges for b in [e.other_vert(a)] if b not in seen]
        if len(isl) < 60: best += isl
    bmesh.ops.delete(bm, geom=best, context="VERTS"); bm.normal_update()
    for v in bm.verts: v.co += v.normal * (offset(v.co) if callable(offset) else offset)
    for _ in range(relax): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    if sub: bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=sub, use_grid_fill=True, smooth=.6)
    bm.to_mesh(me); bm.free(); me.shade_smooth(); return o
def drape(o, body, pin, grow=.07, frames=34, stiff=12):
    """Real cloth simulation: the garment is cut a little too big, falls, and folds against the body."""
    g = o.vertex_groups.new(name="pin")
    for v in o.data.vertices:
        w = pin(v.co)
        if w > 0: g.add([v.index], w, "REPLACE")
    c = body.modifiers.get("Collision") or body.modifiers.new("Collision", "COLLISION"); body.collision.thickness_outer = .006; body.collision.cloth_friction = 12
    m = o.modifiers.new("cloth", "CLOTH"); s = m.settings; s.quality = 6; s.mass = .35; s.tension_stiffness = s.compression_stiffness = stiff; s.shear_stiffness = 5; s.bending_stiffness = .6; s.air_damping = 2; s.vertex_group_mass = "pin"; s.pin_stiffness = 1; s.shrink_min = -grow; m.collision_settings.distance_min = .005; m.collision_settings.collision_quality = 3; m.collision_settings.use_self_collision = False; m.point_cache.frame_start, m.point_cache.frame_end = 1, frames
    for f in range(1, frames + 1): bpy.context.scene.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = me; bpy.context.scene.frame_set(1); me.shade_smooth()
def thicken(o, t=.008):
    """Gives open edges (cuffs, collar, hem) some depth."""
    bm = bmesh.new(); bm.from_mesh(o.data)
    for _ in range(5): bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update(); e = [x for x in bm.edges if x.is_boundary]; r = bmesh.ops.extrude_edge_only(bm, edges=e); vs = [v for v in r["geom"] if isinstance(v, bmesh.types.BMVert)]
    for v in vs: v.co -= v.normal * t * 1.6
    bm.to_mesh(o.data); bm.free(); o.data.shade_smooth()
def uv_metres(o):
    """Box projection, so cloth weave has its real size."""
    me = o.data; uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        n = p.normal; a = max(range(3), key=lambda i: abs(n[i]))
        for l in p.loop_indices: c = me.vertices[me.loops[l].vertex_index].co; uv.data[l].uv = (c.x, c.y) if a == 2 else (c.x, c.z) if a == 1 else (c.y, c.z)
def rig(sex):
    a = bpy.data.armatures.new("rig_" + sex); o = link(bpy.data.objects.new("rig_" + sex, a)); only(o); bpy.ops.object.mode_set(mode="EDIT"); j = J[sex]; r = a.edit_bones.new("root"); r.head, r.tail = (0, 0, 0), (0, .15, 0); r.use_deform = False
    for n, t, p in CHAIN: b = a.edit_bones.new(n); b.head, b.tail = j[n], j[t]; b.parent = a.edit_bones[p]; b.align_roll((0, -1, 0))
    for s, k in (("l", 1), ("r", -1)):
        for n, t, p in SIDE: b = a.edit_bones.new(f"{n}_{s}"); m = Vector((k, 1, 1)); b.head, b.tail = Vector(j[n]) * m, Vector(j[t]) * m; b.parent = a.edit_bones[p if p in ("spine_03", "pelvis") else f"{p}_{s}"]; b.align_roll((0, -1, 0))
    bpy.ops.object.mode_set(mode="OBJECT"); [setattr(b, "rotation_mode", "QUATERNION") for b in o.pose.bones]; return o
def bind(o, arm, body=None, bone=None):
    """Weights: from the skeleton for the body, copied from the body for clothes, or fixed to one bone for gear."""
    if bone: o.vertex_groups.clear(); g = o.vertex_groups.new(name=bone); g.add(range(len(o.data.vertices)), 1, "REPLACE"); return
    if body is None: bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm; bpy.ops.object.parent_set(type="ARMATURE_AUTO"); o.modifiers.clear(); o.parent = None; return
    o.vertex_groups.clear(); m = o.modifiers.new("dt", "DATA_TRANSFER"); m.object = body; m.use_vert_data = True; m.data_types_verts = {"VGROUP_WEIGHTS"}; m.vert_mapping = "POLYINTERP_NEAREST"; only(o); bpy.ops.object.datalayout_transfer(modifier="dt"); bpy.ops.object.modifier_apply(modifier="dt")
def hold(kit, name):
    import scene; o = link(bpy.data.objects.new(name, scene.to_mesh(kit, name, 60))); return o
def soft(o, levels=2):
    m = o.modifiers.new("s", "SUBSURF"); m.levels = levels; only(o); bpy.ops.object.modifier_apply(modifier="s"); o.data.shade_smooth(); return o
def pad(name, mat, c, size, taper=.86, rot=0., lv=2, puff=1.):
    """A stuffed, rounded box: bags and pockets."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True); x, y, z = size; r = np.random.default_rng(int(abs(c[0] * 1e4) + c[2] * 1e3))
    for v in bm.verts: p = v.co; t = taper + (1 - taper) * (.5 - p.z); q = 1 + .10 * puff * (1 - (2 * p.x) ** 2) * (1 - (2 * p.z) ** 2); v.co = (p.x * x * t + r.normal(0, .003), p.y * y * q * t + r.normal(0, .003), p.z * z + r.normal(0, .003))
    bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(rot, 3, "X")); bmesh.ops.translate(bm, verts=bm.verts, vec=c); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(mats.make(mat)); o = link(bpy.data.objects.new(name, me)); soft(o, lv); uv_metres(o); return o
def backpack(back=.112):
    y = back; P = [pad("pack", "cloth_pack", (0, y + .115, 1.17), (.33, .21, .46), .9), pad("lid", "cloth_pack", (0, y + .115, 1.415), (.31, .23, .10), .95), pad("pocket", "cloth_pack", (0, y + .245, 1.08), (.24, .08, .22), .92), pad("side1", "cloth_pack", (.185, y + .11, 1.08), (.07, .14, .22)), pad("side2", "cloth_pack", (-.185, y + .11, 1.08), (.07, .14, .22))]
    k = Kit(); k.lathe("cloth_jacket", y + .14, .905, [(.02, -.21), (.075, -.205), (.08, 0), (.075, .205), (.02, .21)], 16, "x")                              # bedroll
    for s in (-1, 1): k.tube("leather", [(s * .10, y + .225, 1.30), (s * .10, y + .27, 1.2), (s * .10, y + .29, 1.08), (s * .10, y + .25, .97), (s * .10, y + .20, .85), (s * .10, y + .1, .83)], .011, 6); k.tube("metal_galv", [(s * .10 - .018, y + .292, 1.16), (s * .10 + .018, y + .292, 1.16)], .010, 5)
    k.lathe("metal_galv", .245, y + .10, [(.001, .99), (.036, .99), (.038, 1.0), (.038, 1.17), (.02, 1.2), (.02, 1.225), (.001, 1.225)], 14)                 # bottle
    k.tube("paint_red", [(-.13, y + .235, 1.33), (-.13, y + .26, 1.24), (-.12, y + .255, 1.18)], .008, 5); return P + [hold(k, "bits")]
def straps(jacket, sex="m"):
    """Shoulder straps that lie on the jacket, found by casting rays at it."""
    from mathutils.bvhtree import BVHTree; bm = bmesh.new(); bm.from_mesh(jacket.data); t = BVHTree.FromBMesh(bm); k = Kit()
    for s in (-1, 1):
        pts = []
        for a in np.linspace(-.35, math.pi * .80, 16): o = Vector((s * (.098 + .035 * max(0, a - 1.6)), .0, 1.16)); d = Vector((0, math.cos(a), math.sin(a))) if a < math.pi / 2 else Vector((s * .10 * (a - 1.57), math.cos(a), math.sin(a) if a < 2.2 else math.sin(a))); h = t.ray_cast(o + d.normalized() * .6, -d.normalized()); pts.append(h[0] + d.normalized() * .008 if h[0] else o + d * .16)
        pts.append(Vector((s * .16, -.10, 1.06))) if False else None; n = len(pts); v = []
        for i, p in enumerate(pts): q = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); up = (p - Vector((s * .1, 0, 1.16))).normalized(); w = q.cross(up).normalized() * .027; v += [p - w, p + w, p + w + up * .012, p - w + up * .012]
        k._add("cloth_pack", [tuple(x) for x in v], [[4 * i + a, 4 * i + b, 4 * i + 4 + b, 4 * i + 4 + a] for i in range(n - 1) for a, b in ((0, 1), (1, 2), (2, 3), (3, 0))])
    bm.free(); return hold(k, "straps")
def boots(body, sex):
    j = J[sex]; h = .235; o = cut(body, "boots", lambda x, y, z, a: z < h and not a, lambda c: .017 + .006 * (c.z < .05) + .006 * (c.z > .14), "leather", 0, 26); me = o.data; k = Kit()
    for v in me.vertices: v.co.z = max(v.co.z, .012)
    thicken(o); uv_metres(o); c = Vector(j["foot"]); b = Vector(j["toe"])                 # sole: outline of the boot, laid flat
    for s in (-1, 1):
        pts = np.array([v.co[:2] for v in me.vertices if v.co.z < .06 and v.co.x * s > 0]); m = pts.mean(0); ang = np.arctan2(*(pts - m).T[::-1]); out = []
        for a in np.linspace(-math.pi, math.pi, 28, endpoint=False): q = pts[np.abs((ang - a + math.pi) % (2 * math.pi) - math.pi) < .2]; r = max((float(np.hypot(*(p - m))) for p in q), default=.05); out.append(m + np.array([math.cos(a), math.sin(a)]) * (r + .004))
        k.prism("sole", [tuple(p) for p in out], 0, .026)
    return [o, hold(k, "soles")]
def head_cap(body, sex, kind):
    top = 1.69 if sex == "m" else 1.645; hy = -.02; r = np.random.default_rng(2)
    line = lambda x, y, z: z - (top - {"long": .068, "hair": .078}.get(kind, .095) - (.075 if kind != "long" else .15) * np.clip((y + .11) / .16, 0, 1) ** (1.2 if kind != "long" else .8) - (0.02 if abs(y + .05) < .03 and kind != "beanie" else 0))
    o = cut(body, "cap", lambda x, y, z, a: z > 1.4 and line(x, y, z) > 0 and not (kind == "beanie" and False), lambda c: (.011 if kind == "beanie" else .010 + (.012 if kind == "long" else .006) * (c.y > -.06)) + (.005 if c.z > top - .03 else 0), {"beanie": "cloth_jacket"}.get(kind, "hair"), 1, 4 if kind == "beanie" else 1)
    if kind != "beanie":
        for v in o.data.vertices: v.co += v.normal * (.0035 * math.sin(v.co.x * 190 + 5 * math.sin(v.co.y * 40)) + r.normal(0, .0008))
    else:
        for v in o.data.vertices: a = math.atan2(v.co.x, v.co.y + .06); v.co += v.normal * .0014 * math.sin(a * 70)
    thicken(o); uv_metres(o); L = [o]
    if kind == "beanie":
        e = [v.co for v in o.data.vertices]; k = Kit(); n = 40; pts = []
        for i in range(n):
            a = 2 * math.pi * i / n; q = [c for c in e if abs((math.atan2(c.x, -(c.y + .055)) - a + math.pi) % (2 * math.pi) - math.pi) < .12]; q = sorted(q, key=lambda c: c.z)[:6]; pts.append(sum(q, Vector()) / len(q) if q else pts[-1])
        pts = [(pts[i - 1] + pts[i] * 2 + pts[(i + 1) % n]) / 4 for i in range(n)]; v, f = [], []
        for p in pts: d = Vector((p.x, p.y + .055, 0)).normalized(); v += [p + d * .001 + Vector((0, 0, -.004)), p + d * .010 + Vector((0, 0, .004)), p + d * .011 + Vector((0, 0, .032)), p - d * .004 + Vector((0, 0, .038))]
        for i in range(n): j = (i + 1) % n; f += [[4 * i + a, 4 * j + a, 4 * j + a + 1, 4 * i + a + 1] for a in range(3)]
        k._add("cloth_jacket", [tuple(x) for x in v], f); L.append(hold(k, "brim"))
    return L
def person(kind):
    sex = "f" if kind == "woman" else "m"; body, eyes = load(sex); body["sex"] = sex; j = J[sex]; relax_hands(body, sex); arm = rig(sex); arm.name = "rig_" + kind; W, WZ = j["pelvis"][2], j["hand"][2]
    hem = dict(hero=.80, man=.84, worker=.84, woman=.60)[kind]; neck = j["neck_01"][2] + .045; bind(body, arm)
    wrist = Vector(j["hand"]); fore = (wrist - Vector(j["lowerarm"])).normalized(); on_arm = lambda x, y, z: (Vector((x, y, z)) - wrist).dot(fore) < .012
    J_ = dict(hero="cloth_jacket", man="cloth_jacket", woman="cloth_jacket", worker="reflect_red")[kind]
    trs = cut(body, "trousers", lambda x, y, z, a: .10 < z < W + .08 and not a, lambda c: .010 + .010 * (c.z < W - .1), "cloth_trousers", 1, 7); drape(trs, body, lambda c: 1 if c.z > W + .02 else .85 * max(0, 1 - (c.z - .10) / .05), .085, 28)
    def coat(c):
        top_ = 1 if c.z > neck - .055 else .0; cuff = max(0, 1 - abs((Vector((abs(c.x), c.y, c.z)) - wrist).dot(fore)) / .035) if abs(c.x) > arm_x(c.z, sex) else 0; return max(top_, .9 * cuff, .35 * (abs(c.z - hem) < .02) * (kind != "woman") * (abs(c.x) < arm_x(c.z, sex)))
    jac = cut(body, "jacket", lambda x, y, z, a: (z < neck and z > hem and not a) or (a and z > .7 and on_arm(x, y, z)), lambda c: .021 + .008 * (c.z < W + .06) + .012 * (c.z > neck - .05), J_, 1, 14)
    if kind == "woman":                                                       # close the gap between the legs, so the coat hangs as a skirt
        for v in jac.data.vertices:
            if v.co.z < .84 and abs(v.co.x) < arm_x(v.co.z, sex): v.co.x *= 1.0; v.co.y *= 1.12
    drape(jac, body, coat, .09, 34)
    for v in jac.data.vertices:                                               # gather the cuffs
        c = Vector((abs(v.co.x), v.co.y, v.co.z)); u = (c - wrist).dot(fore)
        if -.05 < u < .06 and c.x > arm_x(c.z, sex): ax = wrist + fore * u; r = c - ax; g_ = min(1, (u + .05) / .04); L_ = r.length; r *= (1 - g_) + g_ * min(1, .040 / max(L_, .001)); c = ax + r; v.co = Vector((c.x * (1 if v.co.x > 0 else -1), c.y, c.z))
    thicken(jac, .009); thicken(trs, .006); parts = [body] + eyes
    for o in (trs, jac): uv_metres(o)
    B = boots(body, sex); H = head_cap(body, sex, dict(hero="beanie", man="hair", woman="long", worker="hair")[kind]); gear = []
    col = pad("collar", J_, (0, .02, neck + .012), (.17, .165, .055), 1.12, .12) if kind != "worker" else None
    if col:                                                                    # a hollow roll around the neck
        k = Kit(); n = 28; v, f = [], []
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.sin(a), math.cos(a); y0 = .012 + (.0 if sex == "m" else -.012); lift = .018 * s; r0 = .073 if sex == "m" else .062
            for r_, z_ in ((r0 + .016, -.04), (r0 + .024, .0), (r0 + .016, .034), (r0 + .006, .036), (r0 + .002, .0)): v.append((c * r_ * 1.02, y0 + s * r_ * 1.06 - .012, neck + z_ + lift))
        for i in range(n): m = (i + 1) % n; f += [[5 * i + q, 5 * m + q, 5 * m + q + 1, 5 * i + q + 1] for q in range(4)]
        bpy.data.objects.remove(col); k._add(J_, v, f); col = soft(hold(k, "collar"), 1); uv_metres(col); bind(col, arm, bone="spine_03"); gear.append(col)
    if kind == "hero": st = straps(jac); bind(st, arm, jac if False else body); bp = backpack(max(v.co.y for v in jac.data.vertices if 1.05 < v.co.z < 1.3) - .012); [bind(o, arm, bone="spine_03") for o in bp]; gear += bp + [st]
    if kind == "worker":
        k = Kit(); k.lathe("paint_yellow", 0, -.045, [(.125, 1.605), (.118, 1.612), (.112, 1.66), (.085, 1.71), (.03, 1.735), (.001, 1.737)], 24); k.lathe("paint_yellow", 0, -.075, [(.001, 1.606), (.135, 1.602), (.135, 1.609), (.001, 1.613)], 24); hat = hold(k, "hat"); bind(hat, arm, bone="head"); gear.append(hat)
        for z in (1.02, 1.14): 
            q = [v.co for v in jac.data.vertices if abs(v.co.z - z) < .02 and abs(v.co.x) < arm_x(z, sex)]; k = Kit(); vv = []; n = 36
            for i in range(n): a = 2 * math.pi * i / n; r = max([math.hypot(c.x, c.y) for c in q if abs((math.atan2(c.y, c.x) - a + math.pi) % (2 * math.pi) - math.pi) < .16] or [.15]) + .003; vv += [(r * math.cos(a), r * math.sin(a), z - .024), (r * math.cos(a), r * math.sin(a), z + .024)]
            k._add("reflect_white", vv, [[2 * i, 2 * ((i + 1) % n), 2 * ((i + 1) % n) + 1, 2 * i + 1] for i in range(n)]); t = hold(k, "tape"); bind(t, arm, body); gear.append(t)
    for o in (trs, jac) + tuple(B): bind(o, arm, body)
    for o in H: bind(o, arm, bone="head")
    for e in eyes: bind(e, arm, bone="head")
    bm = bmesh.new(); bm.from_mesh(body.data)                                 # skin nobody can see under the clothes goes away
    hide = [v for v in bm.verts if (v.co.z < neck - (.08 if kind == "worker" else .03) and not (abs(v.co.x) > arm_x(v.co.z, sex) and not on_arm(abs(v.co.x), v.co.y, v.co.z + .03)))]; bmesh.ops.delete(bm, geom=hide, context="VERTS"); bm.to_mesh(body.data); bm.free(); body.modifiers.clear()
    everything = [body] + eyes + [trs, jac] + B + H + gear; bpy.ops.object.select_all(action="DESELECT")
    for o in everything:
        o.modifiers.clear(); o.select_set(True); me = o.data
        while len(me.uv_layers) > 1: me.uv_layers.remove(me.uv_layers[-1])
        if me.uv_layers: me.uv_layers[0].name = "UVMap"
    bpy.context.view_layer.objects.active = jac; bpy.ops.object.join(); o = jac; o.name = o.data.name = kind; o.vertex_groups.remove(o.vertex_groups["pin"]) if "pin" in o.vertex_groups else None; o.parent = arm; o.modifiers.new("Armature", "ARMATURE").object = arm; only(o); bpy.ops.object.vertex_group_limit_total(limit=4); bpy.ops.object.vertex_group_normalize_all(lock_active=False); print("PERSON", kind, "tris", sum(len(p.vertices) - 2 for p in o.data.polygons), flush=True); return arm, o

# ---------- movement ----------
def turn(arm, bone, pitch=0., yaw=0., roll=0.):
    """Rotates a bone around the body's own axes. pitch: forward, yaw: to its left, roll: lean to its left (+x)."""
    b = arm.pose.bones[bone]; pitch = -pitch if bone.split("_")[0] in ("pelvis", "spine", "neck", "head") else pitch; R = Matrix.Rotation(yaw, 3, "Z") @ Matrix.Rotation(roll, 3, "Y") @ Matrix.Rotation(-pitch, 3, "X"); B = b.bone.matrix_local.to_3x3(); b.rotation_quaternion = (B.inverted() @ R @ B).to_quaternion()
def shift(arm, x=0., y=0., z=0.): b = arm.pose.bones["pelvis"]; b.location = b.bone.matrix_local.to_3x3().inverted() @ Vector((x, y, z))
def leg(arm, sex, s, fwd, up, pitch=0., drop=0., lean=0., toe=0., out=0.):
    """Puts one ankle where it should be (metres forward and up from standing) by solving hip and knee."""
    j = J[sex]; a, b, c = (Vector(j[n]) for n in ("thigh", "calf", "foot")); l1, l2 = (b - a).length, (c - b).length; dy, dz = -(c.y - a.y) + fwd, (c.z - a.z) + up - drop; d = min(math.hypot(dy, dz), (l1 + l2) * .9995); k = math.acos(max(-1, min(1, (l1 * l1 + l2 * l2 - d * d) / (2 * l1 * l2)))); hip = math.atan2(dy, -dz) + math.acos(max(-1, min(1, (l1 * l1 + d * d - l2 * l2) / (2 * l1 * d)))); knee = math.pi - k
    r1, r2 = math.atan2(-(b.y - a.y), a.z - b.z), math.atan2(-(c.y - b.y), b.z - c.z); t = hip - r1; q = -(knee + r2 - r1) + 0; turn(arm, f"thigh_{s}", t + lean, 0, (1 if s == "l" else -1) * -out); turn(arm, f"calf_{s}", q); turn(arm, f"foot_{s}", -(t + q) + pitch); turn(arm, f"ball_{s}", toe)
def arms(arm, l=(0, 0), r=(0, 0), out=.10, down=.37):
    for s, (sw, el), k in (("l", l, 1), ("r", r, -1)): turn(arm, f"clavicle_{s}", 0, 0, 0); turn(arm, f"upperarm_{s}", sw, 0, k * (down - out)); turn(arm, f"lowerarm_{s}", el, 0, k * -.10); turn(arm, f"hand_{s}", 0, 0, k * .10)
def gait(arm, sex, p, stride, lift, bounce, lean, swing, bend, stance=.62, hip=.05, crouch=.0):
    """One moment of a walk or run. p: 0..1 through the cycle."""
    w = 2 * math.pi; drop = -crouch - bounce * (1 - math.cos(2 * w * p + (0 if stance > .5 else math.pi))) / 2; shift(arm, .018 * math.sin(w * p) * (stance > .5), 0, drop); turn(arm, "pelvis", lean * .5, hip * 1.4 * -math.cos(w * p), .03 * math.sin(w * p))
    for s, ph in (("l", 0), ("r", .5)):
        q = (p + ph) % 1
        if q < stance: t = q / stance; f = stride * (.5 - t); u = .0; heel = max(0, (t - .62) / .38); pt = .28 * max(0, 1 - t / .14) - .75 * heel ** 1.6; u = .075 * heel ** 1.7; te = .55 * heel ** 1.5
        else: t = (q - stance) / (1 - stance); e = t * t * (3 - 2 * t); f = stride * (e - .5); u = lift * math.sin(math.pi * t ** .8) + .075 * (1 - t) ** 3; pt = -.75 * (1 - t) ** 1.5 + .28 * t ** 3; te = .3 * (1 - t) ** 3
        leg(arm, sex, s, f, u, pt, drop, lean * .5, te)
    a = swing * math.cos(w * p); turn(arm, "spine_01", lean * .3, 0, -.02 * math.sin(w * p)); turn(arm, "spine_02", lean * .3, hip * 1.5 * math.cos(w * p)); turn(arm, "spine_03", lean * .2, hip * 1.6 * math.cos(w * p)); turn(arm, "neck_01", -lean * .4, -hip * math.cos(w * p)); turn(arm, "head", -lean * .4, -hip * .8 * math.cos(w * p)); arms(arm, (-a + .04, bend + .22 * max(0, -a)), (a + .04, bend + .22 * max(0, a)))
def stand(arm, sex, t=0., weight=.0):
    b = math.sin(t * 2 * math.pi); shift(arm, .022 * weight, 0, -.012 - .003 * b); turn(arm, "pelvis", 0, .04 * weight, -.03 * weight); [leg(arm, sex, s, k, 0, 0, -.012) for s, k in (("l", .03), ("r", -.05))]; turn(arm, "spine_01", .02, 0, .03 * weight); turn(arm, "spine_02", .015 + .012 * b); turn(arm, "spine_03", .02 + .014 * b); turn(arm, "neck_01", .02, .05 * math.sin(t * 6.28)); turn(arm, "head", -.05, .06 * math.sin(t * 6.28 + 1)); arms(arm, (.02 + .015 * b, .20), (.05 + .015 * b, .26), .09)
def seated(arm, sex, drive=True):
    shift(arm, 0, 0, 0); [turn(arm, b, 0) for b in ("pelvis", "spine_01", "neck_01")]; turn(arm, "pelvis", -.22); turn(arm, "spine_02", .06); turn(arm, "spine_03", .08); turn(arm, "head", .05)
    for s, k in (("l", 1), ("r", -1)): turn(arm, f"thigh_{s}", 1.52, 0, -k * .10); turn(arm, f"calf_{s}", -1.02); turn(arm, f"foot_{s}", .05); turn(arm, f"clavicle_{s}", .08); turn(arm, f"upperarm_{s}", .80 if drive else .25, 0, k * .22); turn(arm, f"lowerarm_{s}", .85 if drive else .9, k * -.25, 0); turn(arm, f"hand_{s}", .1)
def clip(arm, sex, name, t):
    """Every movement as a function of time 0..1."""
    w = 2 * math.pi; s, c = math.sin(w * t), math.cos(w * t)
    if name == "idle": stand(arm, sex, t, .6 * s)
    elif name == "walk": gait(arm, sex, t, .68, .05, .026, .05, .38, .22, .62, .055, .012)
    elif name == "run": gait(arm, sex, t, 1.02, .20, .055, .20, .62, 1.25, .40, .10, .055)
    elif name == "sprint": gait(arm, sex, t, 1.32, .30, .07, .30, .85, 1.35, .34, .13, .07)
    elif name == "jump": stand(arm, sex, 0); shift(arm, 0, 0, -.02); leg(arm, sex, "l", .16, .26, -.5, 0); leg(arm, sex, "r", -.18, .12, -.7, 0); turn(arm, "spine_01", .14); arms(arm, (.7, .8), (-.5, .7), .45)
    elif name == "fall": stand(arm, sex, 0); leg(arm, sex, "l", .1 + .05 * s, .16, -.35, 0); leg(arm, sex, "r", -.1 - .05 * s, .08, -.4, 0); turn(arm, "spine_01", .1); arms(arm, (.2 + .15 * s, .6), (.2 - .15 * s, .6), .95)
    elif name == "drive": seated(arm, sex); turn(arm, "head", .05, .10 * s)
    elif name == "ride": seated(arm, sex); turn(arm, "pelvis", .30); turn(arm, "spine_01", .2); turn(arm, "head", -.35); [turn(arm, f"thigh_{q}", 1.25, 0, -k * .30) or turn(arm, f"calf_{q}", -1.55) for q, k in (("l", 1), ("r", -1))]; [turn(arm, f"upperarm_{q}", 1.02, 0, k * -.18) or turn(arm, f"lowerarm_{q}", .42) for q, k in (("l", 1), ("r", -1))]
    elif name == "swim": shift(arm, 0, 0, .05 * s); turn(arm, "pelvis", 1.25); turn(arm, "neck_01", -.45); turn(arm, "head", -.5); [turn(arm, b, 0) for b in ("spine_01", "spine_02", "spine_03")]; [(turn(arm, f"thigh_{q}", .32 * math.sin(w * 2 * t + p)), turn(arm, f"calf_{q}", -.25 - .22 * math.sin(w * 2 * t + p + .8)), turn(arm, f"foot_{q}", -.8), turn(arm, f"upperarm_{q}", 1.5 + 1.4 * math.cos(w * t + p), 0, k * -.35), turn(arm, f"lowerarm_{q}", .5 + .4 * math.sin(w * t + p))) for q, p, k in (("l", 0, 1), ("r", math.pi, -1))]
    elif name == "climb": stand(arm, sex, 0); shift(arm, 0, 0, .04 * abs(s)); [(leg(arm, sex, q, .24, .24 + .22 * math.sin(w * t + p), .1, 0), turn(arm, f"upperarm_{q}", 2.45 + .42 * math.sin(w * t + p + math.pi), 0, k * .1), turn(arm, f"lowerarm_{q}", .75 - .5 * math.sin(w * t + p + math.pi))) for q, p, k in (("l", 0, 1), ("r", math.pi, -1))]; turn(arm, "head", -.35)
    elif name == "pickup": e = math.sin(math.pi * t) ** 1.3; stand(arm, sex, 0); shift(arm, 0, .10 * e, -.36 * e); [leg(arm, sex, q, k + .10 * e, 0, -.15 * e * (q == "r"), -.36 * e, .3 * e) for q, k in (("l", .10), ("r", -.12))]; turn(arm, "pelvis", .3 * e); turn(arm, "spine_01", .35 * e); turn(arm, "spine_02", .3 * e); turn(arm, "head", .1 * e); arms(arm, (.35 * e, .4), (.95 * e, .35), .08)
    elif name == "talk": stand(arm, sex, t, .5); turn(arm, "upperarm_r", .35 + .12 * s, 0, -.12); turn(arm, "lowerarm_r", 1.35 + .30 * math.sin(2 * w * t), .3 + .3 * s); turn(arm, "head", .03 * math.sin(3 * w * t), .10 * s); turn(arm, "lowerarm_l", .5 + .12 * c)
    elif name == "work": stand(arm, sex, 0); e = (1 - math.cos(w * t)) / 2; turn(arm, "spine_01", .22 + .06 * e); turn(arm, "head", .22); turn(arm, "upperarm_r", .75 + .75 * e, 0, -.1); turn(arm, "lowerarm_r", .9 + .7 * e); turn(arm, "upperarm_l", .85, 0, .15); turn(arm, "lowerarm_l", .75)
    elif name == "carry": gait(arm, sex, t, .62, .05, .024, .02, .0, 1.25, .62, .035, .015); [(turn(arm, f"upperarm_{q}", .42, 0, k * .10), turn(arm, f"lowerarm_{q}", 1.18, k * -.15), turn(arm, f"hand_{q}", 0)) for q, k in (("l", 1), ("r", -1))]
CLIPS = dict(idle=4., walk=1.02, run=.70, sprint=.58, jump=.3, fall=.8, drive=4., ride=2., swim=1.5, climb=1.1, pickup=1.1, talk=3., work=.9, carry=1.02)
def bake(arm, sex, fps=30):
    """Writes each movement as an action, ready for glTF or FBX."""
    bpy.context.scene.render.fps = fps; arm.animation_data_create()
    for n, sec in CLIPS.items():
        a = bpy.data.actions.new(n); a.use_fake_user = True; arm.animation_data.action = a; N = max(2, round(sec * fps))
        for f in range(0, N + 1, 2 if N > 60 else 1):
            [setattr(b, "rotation_quaternion", (1, 0, 0, 0)) for b in arm.pose.bones]; shift(arm); clip(arm, sex, n, f / N)
            for b in arm.pose.bones: b.keyframe_insert("rotation_quaternion", frame=f)
            arm.pose.bones["pelvis"].keyframe_insert("location", frame=f)
        arm.animation_data.action = None; t = arm.animation_data.nla_tracks.new(); t.name = n; st = t.strips.new(n, 0, a); st.name = n
        if hasattr(st, "action_slot") and not st.action_slot: st.action_slot = a.slots[0]
        t.mute = True
    arm.animation_data.action = None
if __name__ == "__main__":
    import time; bpy.ops.wm.read_factory_settings(use_empty=True); kinds = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["hero", "man", "woman", "worker"]
    for i, k in enumerate(kinds): t = time.time(); a, o = person(k); a.location.x = 0; print(k, round(time.time() - t), "s", flush=True)
    bpy.ops.wm.save_as_mainfile(filepath=BUILD + "/people.blend", compress=True)
