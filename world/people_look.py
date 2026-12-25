import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, render as R, people as P; from config import *
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=BUILD + "/people.blend"); sc = bpy.context.scene; x = 0
rigs = [o for o in sc.objects if o.type == "ARMATURE"]; h = rigs[0]; shots = [(r, "idle", .1, None) for r in rigs]
if len(a) > 1: shots = [(h, c.split("@")[0], float(c.split("@")[1]), None) for c in a[1:]]
mesh = [o for o in sc.objects if o.type == "MESH"]
for i, (r, c, t, _) in enumerate(shots):
    if len(a) > 1: n = r.copy(); sc.collection.objects.link(n); m = [q for q in mesh if q.parent == r][0].copy(); sc.collection.objects.link(m); m.parent = n; m.modifiers["Armature"].object = n; r = n
    r.location.x = i * .95; r.rotation_euler.z = [.5, -.6, 2.6, 1.6][i % 4] if len(a) == 1 else -math.pi / 2; P.clip(r, "f" if "woman" in r.name else "m", c, t)
if len(a) > 1: h.location.x = 90
import scene as S; k = S.Kit(); k.quad("concrete_floor", (-90, -90, 0), (90, -90, 0), (90, 90, 0), (-90, 90, 0)); S.add(S.to_mesh(k, "floor")); w = (len(shots) - 1) * .95; R.sky(1., 40, -120); R.camera((w / 2, -3.2 - w * 1.15, 1.35), (w / 2, 0, .9), 40); R.setup(1500, 800, 24); R.go(a[0])
