"""Contact sheets of the prefabs. blender -b -P gallery.py -- out.png name name ..."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as S, bpy, math, numpy as np; from mathutils import Vector, Matrix; import render as R
a = sys.argv[sys.argv.index("--") + 1:]; out, names = a[0], a[1:]; S.clear(); x = 0; row = []; hmax = 1; y = 0; dmax = 1
for n in names:
    me = S.prefab(n); v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); lo, hi = v.min(0), v.max(0); o = S.add(me, M=Matrix.Translation((x - lo[0], 0, 0))); o.color = (.25, .02, .02, 1); x += hi[0] - lo[0] + max(.4, (hi[0] - lo[0]) * .14); hmax = max(hmax, hi[2]); dmax = max(dmax, hi[1] - lo[1])
k = S.Kit(); k.quad("concrete_floor", (-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)); S.add(S.to_mesh(k, "floor")); f = 34; D = max(x / 2 / math.tan(math.radians(f / 2)), hmax * 1.3 / math.tan(math.radians(f / 2))) * 1.05 + dmax / 2
R.sky(strength=1., elevation=38, azimuth=-140); R.camera((x / 2 - D * .32, -D * .95, hmax * .5 + D * .10), (x / 2, 0, hmax * .45), f); R.setup(int(os.environ.get('W', 1500)), int(os.environ.get('H', 700)), 20); R.go(out)
