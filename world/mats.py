"""Cycles materials. Names match the mesh parts, and stay the same in the game and in Unreal."""
import os
import bpy
from config import ASSETS
NIGHT = 1.0          # how bright lit windows look: 1 at night, near 0 by day
WET = 0.0            # 0 dry .. 1 pouring; set before building the scene
#        texture, metres per repeat, tint, roughness factor, metal, bump
TEX = dict(asphalt=("asphalt", 4, (.62, .62, .64), 1, 0, 1), asphalt_dry=("asphalt", 4, (.8, .8, .8), 1, 0, 1), pavement=("pavement", 3, (.72, .72, .72), 1, 0, 1), kerb=("concrete", 2, (.7, .7, .7), 1, 0, .6), brick_red=("brick_red", 2, (.8, .72, .7), 1, 0, 1.2), brick_dark=("brick_dark", 2, (.75, .7, .68), 1, 0, 1.2),
    concrete=("concrete", 3, (.8, .8, .8), 1, 0, .8), concrete_dark=("concrete", 3, (.38, .39, .4), 1, 0, .8), concrete_floor=("concrete", 5, (.75, .75, .73), 1, 0, .5), plaster=("plaster", 3, (.85, .8, .7), 1, 0, .7), limestone=("limestone", 3, (.85, .82, .76), 1, 0, .7), stone_wall=("stone_wall", 3, (.8, .8, .8), 1, 0, 1.2), marble=("marble", 2, (.6, .58, .55), .5, 0, .2),
    corrugated=("corrugated", 2.5, (.75, .77, .8), .9, .4, 1), roof_gravel=("asphalt", 2, (.55, .55, .55), 1.1, 0, 1), roof_slate=("roof_slate", 2.5, (.7, .72, .78), 1, 0, 1.2), roof_tile=("roof_tile", 2.5, (.8, .72, .68), 1, 0, 1.2), wood=("wood", 2, (.75, .68, .6), 1, 0, .8), wood_red=("wood", 2, (.62, .16, .11), 1, 0, .8), plywood=("wood", 3, (.8, .62, .4), 1, 0, .3), siding=("wood", 1.6, (1.5, 1.5, 1.45), .8, 0, .6),
    bark=("bark", 1.2, (.8, .75, .7), 1, 0, 1.5), rock=("rock", 5, (.9, .9, .9), 1, 0, 1.5), sand=("sand", 3, (1, 1, 1), 1, 0, 1), dirt=("dirt", 3, (.8, .75, .7), 1, 0, 1), grass=("grass", 2.5, (.8, .85, .7), 1, 0, 1), gravel=("dirt", 1.5, (.6, .6, .62), 1, 0, 1.5), floor_tile=("tiles", 2, (.9, .9, .9), .6, 0, .3), container=("rust", 3, (.6, .7, 1), 1, .3, .8), rust=("rust", 2, (1, 1, 1), 1, .4, 1),
    cloth_jacket=("cloth", .35, (.27, .22, .15), 1, 0, .6), cloth_trousers=("cloth", .3, (.27, .23, .21), 1, 0, .6), cloth_pack=("cloth", .25, (.36, .26, .15), 1, 0, .8), leather=("leather", .4, (.10, .08, .07), .9, 0, .8))
PLAIN = dict(metal_dark=((.03, .032, .035), .42, .7), metal_galv=((.5, .52, .54), .38, .85), rail_steel=((.6, .6, .6), .2, 1), cable=((.6, .6, .6), .4, .5), head_white=((.42, .43, .44), .06, .75), chrome=((.75, .76, .78), .1, 1), alloy=((.5, .51, .53), .25, 1), copper=((.16, .36, .30), .6, .3), paint_white=((.72, .72, .69), .35, 0), paint_red=((.42, .03, .025), .32, 0), paint_yellow=((.72, .42, .03), .3, 0), paint_green=((.03, .12, .07), .4, 0), paint_blue=((.03, .11, .28), .35, 0), paint_navy=((.015, .03, .07), .35, 0),
    rubber=((.018, .018, .018), .75, 0), trim_black=((.012, .012, .013), .35, 0), seam=((.004, .004, .004), .8, 0), plastic_black=((.012, .012, .014), .28, 0), plate=((.7, .7, .65), .4, 0), cardboard=((.36, .23, .13), .85, 0), paper=((.68, .66, .6), .8, 0), interior=((.55, .5, .43), .8, 0), sig_off=((.05, .03, .0), .3, 0), sig_red=((.06, .004, .003), .3, 0), crop=((.30, .225, .09), .8, 0), cactus=((.09, .17, .07), .7, 0), water_pool=((.02, .05, .06), .03, 0), hair=((.02, .013, .009), .5, 0), sole=((.03, .028, .025), .7, 0))
GLOW = dict(lamp=((1, .62, .26), 260), flood=((.82, .93, 1), 300), ceil_warm=((1, .7, .4), 26), ceil_cool=((.82, .95, 1), 26), neon_red=((1, .03, .03), 34), neon_teal=((.03, 1, .75), 26), neon_amber=((1, .4, .05), 30), neon_white=((1, .9, .8), 22), neon_green=((.1, 1, .15), 20), beacon_red=((1, .02, .01), 60), sig_green=((.05, 1, .45), 22), tail_red=((.8, .02, .01), .12), sign_taxi=((1, .75, .3), 5), fire=((1, .35, .06), 60), flare=((1, .12, .05), 1800))
class G:
    """Short way to write a node tree."""
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear(); s.i = 0
    def n(s, kind, inp=None, **kw):
        o = s.t.nodes.new(kind); s.i += 1; o.location = (s.i * 60, -(s.i % 9) * 120)
        for a, b in kw.items(): setattr(o, a, b)
        for a, b in (inp or {}).items(): s.put(o.inputs[a], b)
        return o
    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.t.links.new(v, sock)
        elif isinstance(v, (tuple, list)) and len(v) == 3 and sock.type == "RGBA": sock.default_value = (*v, 1)
        else: sock.default_value = v
    def math(s, op, a, b=0., c=0.): return s.n("ShaderNodeMath", {0: a, 1: b, 2: c}, operation=op).outputs[0]
    def ramp(s, x, a, b, lo=0., hi=1.): return s.n("ShaderNodeMapRange", {"Value": x, "From Min": a, "From Max": b, "To Min": lo, "To Max": hi}, interpolation_type="SMOOTHSTEP").outputs[0]
    def mix(s, f, a, b, mode="MIX"): o = s.n("ShaderNodeMix", data_type="RGBA", blend_type=mode); s.put(o.inputs[0], f); s.put(o.inputs[6], a); s.put(o.inputs[7], b); return o.outputs[2]
    def noise(s, vec, scale, detail=4., rough=.55): return s.n("ShaderNodeTexNoise", {"Vector": vec, "Scale": scale, "Detail": detail, "Roughness": rough}).outputs[0]
    def pos(s): return s.n("ShaderNodeNewGeometry").outputs["Position"]
    def image(s, name, kind, vec):
        p = f"{ASSETS}/{name}_{kind}.jpg"; im = bpy.data.images.get(os.path.basename(p)) or bpy.data.images.load(p); im.colorspace_settings.name = "sRGB" if kind == "c" else "Non-Color"; return s.n("ShaderNodeTexImage", {"Vector": vec}, image=im).outputs[0]
    def out(s, sh, vol=None, disp=None):
        o = s.n("ShaderNodeOutputMaterial"); s.t.links.new(sh, o.inputs[0]); vol and s.t.links.new(vol, o.inputs[1]); disp and s.t.links.new(disp, o.inputs[2])
    def bsdf(s, **kw): return s.n("ShaderNodeBsdfPrincipled", {k.replace("_", " "): v for k, v in kw.items()}).outputs[0]
def has(t): return os.path.exists(f"{ASSETS}/{t}_c.jpg")
def textured(g, name, vec=None):
    """Colour, roughness and normal of a photo surface, broken up by large soft stains so the repeat does not show."""
    t, size, tint, rf, metal, bump = TEX[name]; vec = vec or g.n("ShaderNodeTexCoord").outputs["UV"]; m = g.n("ShaderNodeMapping", {"Vector": vec, "Scale": (1 / size,) * 3}).outputs[0]
    if not has(t): c = g.mix(.0, (.4, .4, .4), (.4, .4, .4)); return g.mix(1., c, tint, "MULTIPLY"), .8, metal, None
    P = g.pos(); st = g.ramp(g.noise(P, .23, 5), .3, .75, .72, 1.1); c = g.mix(1., g.image(t, "c", m), tint, "MULTIPLY"); v = g.n("ShaderNodeVectorMath", {0: c, 1: g.n("ShaderNodeCombineXYZ", {0: st, 1: st, 2: st}).outputs[0]}, operation="MULTIPLY").outputs[0]
    arm = g.n("ShaderNodeSeparateColor", {0: g.image(t, "arm", m)}).outputs; r = g.math("MULTIPLY", arm[1], rf); n = g.n("ShaderNodeNormalMap", {"Color": g.image(t, "n", m), "Strength": bump}).outputs[0] if os.path.exists(f"{ASSETS}/{t}_n.jpg") else None; return v, r, metal, n
def ground_wet(g, c, r, n, puddle=1.):
    """Rain on flat ground: dark damp patches, and still pools where the noise dips."""
    P = g.pos(); w = WET; pool = g.ramp(g.math("ADD", g.noise(P, .33, 5, .6), g.math("MULTIPLY", g.noise(P, 3.1, 3), .07)), .57 - .10 * w * puddle, .60 - .08 * w * puddle); damp = g.ramp(g.noise(P, .8, 5), .25, .7, .55 * w, w)
    c = g.mix(damp, c, g.mix(1., c, (.42, .42, .44), "MULTIPLY")); c = g.mix(g.math("MULTIPLY", pool, .8), c, g.mix(1., c, (.35, .34, .33), "MULTIPLY")); r = g.math("MULTIPLY", r, g.math("SUBTRACT", 1., g.math("MULTIPLY", damp, .62))); r = g.math("ADD", g.math("MULTIPLY", r, g.math("SUBTRACT", 1., pool)), g.math("MULTIPLY", pool, .025))
    flat = g.n("ShaderNodeNewGeometry").outputs["Normal"]; rip = g.n("ShaderNodeBump", {"Height": g.noise(P, 9, 2), "Strength": .012, "Distance": .05}).outputs[0]
    if n is not None: mx = g.n("ShaderNodeMix", data_type="VECTOR"); g.put(mx.inputs[0], pool); g.put(mx.inputs[4], n); g.put(mx.inputs[5], rip); n = mx.outputs[1]
    return c, r, n
def make(name):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); g = G(m)
    if name in ("road_paint", "road_yellow"):
        c, r, _, n = textured(g, "asphalt"); P = g.pos(); worn = g.ramp(g.math("ADD", g.noise(P, 2.2, 8, .7), g.math("MULTIPLY", g.noise(P, 22, 3), .25)), .50, .72); c = g.mix(worn, (.62, .61, .57) if name == "road_paint" else (.60, .36, .04), c); c, r, n = ground_wet(g, c, r, n) if WET else (c, r, n); g.out(g.bsdf(Base_Color=c, Roughness=r, **({"Normal": n} if n else {})))
    elif name in TEX:
        c, r, mt, n = textured(g, name)
        if name in ("asphalt", "pavement", "kerb", "asphalt_dry", "concrete_floor", "dirt") and WET: c, r, n = ground_wet(g, c, r, n, 1 if "asphalt" in name else .45)
        elif WET and name not in ("floor_tile", "marble") and not name.startswith("cloth"): c = g.mix(.5 * WET, c, g.mix(1., c, (.5, .5, .52), "MULTIPLY")); r = g.math("MULTIPLY", r, 1 - .35 * WET)
        elif WET and name.startswith("cloth"): c = g.mix(1., c, (.7, .7, .72), "MULTIPLY"); r = g.math("MULTIPLY", r, .72)
        g.out(g.bsdf(Base_Color=c, Roughness=r, Metallic=mt, **({"Normal": n} if n else {})))
    elif name in GLOW: c, s = GLOW[name]; g.out(g.n("ShaderNodeEmission", {"Color": c, "Strength": s}).outputs[0])
    elif name.startswith("win_"):
        uv = g.n("ShaderNodeSeparateXYZ", {0: g.n("ShaderNodeTexCoord").outputs["UV"]}).outputs; P = g.pos(); cell = g.n("ShaderNodeVectorMath", {0: P, 1: (2.9, 2.9, 3.3)}, operation="SNAP").outputs[0]; rnd = g.n("ShaderNodeTexWhiteNoise", {0: cell}).outputs; k = rnd[0]
        if name == "win_dark": g.out(g.bsdf(Base_Color=(.012, .015, .018), Roughness=.06, Specular_IOR_Level=.9, Emission_Color=(.4, .5, .6), Emission_Strength=.004))
        else:                                                # a hint of a room: ceiling glow, curtains at the sides, blinds
            warm = name == "win_warm"; side = g.math("ABSOLUTE", g.math("SUBTRACT", uv[0], .5)); cur = g.ramp(g.math("ADD", side, g.math("MULTIPLY", g.math("SINE", g.math("MULTIPLY", uv[0], 60)), .02)), g.math("MULTIPLY_ADD", k, .22, .22), g.math("MULTIPLY_ADD", k, .22, .26), 1., .35); up = g.ramp(uv[1], 0., 1.1, .25, 1.25); room = g.ramp(g.noise(P, 1.1, 1), .3, .65, .6, 1.1)
            col = g.n("ShaderNodeMix", {0: k}, data_type="RGBA"); g.put(col.inputs[6], (1, .48, .17) if warm else (.55, .8, 1)); g.put(col.inputs[7], (1, .72, .42) if warm else (.85, 1, .92)); s = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", cur, up), room), g.math("MULTIPLY_ADD", rnd[0], 3.2 * NIGHT, .8 * NIGHT)); g.out(g.bsdf(Base_Color=(.01, .01, .01), Roughness=.08, Emission_Color=col.outputs[2], Emission_Strength=s))
    elif name in ("glass", "car_glass"):
        if name == "glass": g.out(g.n("ShaderNodeMixShader", {0: g.math("ADD", g.math("MULTIPLY", g.n("ShaderNodeFresnel", {0: 1.45}).outputs[0], .9), .02), 1: g.n("ShaderNodeBsdfTransparent", {0: (.86, .9, .89)}).outputs[0], 2: g.n("ShaderNodeBsdfGlossy", {"Roughness": .02}).outputs[0]}).outputs[0])
        else: g.out(g.bsdf(Base_Color=(.008, .010, .011), Roughness=.05, Specular_IOR_Level=.8))
    elif name == "car_paint":
        P = g.pos(); c = g.n("ShaderNodeObjectInfo").outputs["Color"]; d = g.ramp(g.noise(P, 5, 6, .7), .45, .8, 0, .25); c = g.mix(d, c, (.10, .09, .075)); dr = g.n("ShaderNodeBump", {"Height": g.ramp(g.n("ShaderNodeTexVoronoi", {"Vector": P, "Scale": 95}).outputs[0], .1, .32, 1, 0), "Strength": .35 * WET, "Distance": .002}).outputs[0]; g.out(g.bsdf(Base_Color=c, Roughness=g.math("ADD", .26, d), Metallic=.35, Coat_Weight=1., Coat_Roughness=.05, Coat_Normal=dr))
    elif name.startswith("reflect_"): g.out(g.bsdf(Base_Color=(.8, .07, .02) if name.endswith("red") else (.85, .85, .8), Roughness=.35, Emission_Color=(1, .10, .03) if name.endswith("red") else (1, .9, .8), Emission_Strength=.03))
    elif name in ("leaf", "needles", "leaf_dry"):
        P = g.pos(); k = g.noise(P, 1.1, 3); a, b = dict(leaf=((.035, .075, .016), (.10, .15, .03)), needles=((.012, .035, .016), (.035, .07, .025)), leaf_dry=((.18, .14, .07), (.3, .24, .12)))[name]; c = g.mix(g.ramp(k, .3, .7), a, b); g.out(g.n("ShaderNodeMixShader", {0: .38, 1: g.bsdf(Base_Color=c, Roughness=.5 - .2 * WET), 2: g.n("ShaderNodeBsdfTranslucent", {0: g.mix(1., c, (1.6, 2., .7), "MULTIPLY")}).outputs[0]}).outputs[0])
    elif name == "skin": P = g.pos(); c = g.mix(g.ramp(g.noise(P, 26, 6), .3, .7), (.38, .20, .13), (.50, .28, .19)); g.out(g.bsdf(Base_Color=c, Roughness=.46, Subsurface_Weight=.12, Subsurface_Radius=(.012, .004, .002), Subsurface_Scale=1., Normal=g.n("ShaderNodeBump", {"Height": g.noise(P, 420, 4), "Strength": .16, "Distance": .002}).outputs[0]))
    elif name == "sea":
        P = g.pos(); v = g.n("ShaderNodeVectorMath", {0: P, 1: (1, 1.7, 1)}, operation="MULTIPLY").outputs[0]; h = g.math("ADD", g.math("MULTIPLY", g.noise(v, .045, 6, .55), 1.), g.math("MULTIPLY", g.noise(v, .5, 5, .6), .13)); g.out(g.bsdf(Base_Color=(.006, .02, .026), Roughness=.07, IOR=1.33, Normal=g.n("ShaderNodeBump", {"Height": h, "Strength": .8, "Distance": 2.2}).outputs[0]))
    elif name == "terrain":
        P = g.pos(); a = g.n("ShaderNodeSeparateColor", {0: g.n("ShaderNodeVertexColor", layer_name="land").outputs[0]}).outputs; nz = g.n("ShaderNodeSeparateXYZ", {0: g.n("ShaderNodeNewGeometry").outputs["Normal"]}).outputs[2]; z = g.n("ShaderNodeSeparateXYZ", {0: P}).outputs[2]; wob = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(P, .03, 8, .65), .5), 1.); f = {}
        for t in ("grass", "forest", "rock", "sand", "snow", "dirt"):
            s = dict(rock=14, snow=8, sand=6).get(t, 5); m1 = g.n("ShaderNodeMapping", {"Vector": P, "Scale": (1 / s,) * 3}).outputs[0]; f[t] = (g.image(t, "c", m1), g.image(t, "n", m1)) if has(t) and t != "rock" else ((.3, .3, .3), None)
        # rock needs to be laid from the side, or cliffs smear
        if has("rock"):
            im = g.n("ShaderNodeTexImage", {"Vector": g.n("ShaderNodeMapping", {"Vector": P, "Scale": (1 / 16,) * 3}).outputs[0]}, image=bpy.data.images.load(f"{ASSETS}/rock_c.jpg"), projection="BOX", projection_blend=.3); f["rock"] = (im.outputs[0], None)
        big = g.ramp(g.noise(P, .012, 6), .3, .7, .7, 1.15); wood = g.ramp(g.math("ADD", a[1], wob), .2, .55); c = g.mix(wood, g.mix(1., f["grass"][0], (.62, .72, .42), "MULTIPLY"), g.mix(1., f["forest"][0], (.65, .68, .5), "MULTIPLY")); sandc = g.mix(1., f["sand"][0], (1.0, .74, .52), "MULTIPLY"); c = g.mix(g.ramp(g.math("ADD", a[0], g.math("MULTIPLY", wob, .6)), .3, .6), c, sandc); beach = g.ramp(g.math("ADD", z, g.math("MULTIPLY", wob, 3)), 1.6, 2.8, 1, 0); c = g.mix(beach, c, f["sand"][0])
        rk = g.mix(a[0], g.mix(1., f["rock"][0], (.62, .64, .68), "MULTIPLY"), g.mix(1., f["rock"][0], (1.05, .62, .40), "MULTIPLY")); steep = g.ramp(g.math("ADD", nz, g.math("MULTIPLY", wob, .35)), .72, .86, 1, 0); c = g.mix(steep, c, rk); sn = g.math("MULTIPLY", g.ramp(g.math("ADD", z, g.math("MULTIPLY", wob, 220)), 235, 330), g.ramp(g.math("ADD", nz, g.math("MULTIPLY", wob, .3)), .58, .74)); sn = g.math("MULTIPLY", sn, g.math("SUBTRACT", 1., a[0])); c = g.mix(sn, c, (.80, .83, .88))
        v = g.n("ShaderNodeVectorMath", {0: c, "Scale": big}, operation="SCALE").outputs[0]; h = g.math("ADD", g.noise(P, .16, 9, .68), g.math("MULTIPLY", g.noise(P, 1.3, 5, .7), .12)); g.out(g.bsdf(Base_Color=v, Roughness=.9 - .25 * WET, Normal=g.n("ShaderNodeBump", {"Height": h, "Strength": .7, "Distance": 2.4}).outputs[0]))
    else:
        c, r, mt = PLAIN.get(name, ((1, 0, 1), .5, 0)); name in PLAIN or print("NO MATERIAL", name); P = g.pos(); d = g.ramp(g.noise(P, 2.3, 7, .7), .42, .78, 0, .5); g.out(g.bsdf(Base_Color=g.mix(d, c, tuple(q * .45 + .012 for q in c)), Roughness=g.math("ADD", r * (1 - .3 * WET), g.math("MULTIPLY", d, .22)), Metallic=mt))
    if name.startswith(('win_', 'sig_', 'head_', 'tail_', 'reflect')): m.cycles.emission_sampling = 'NONE'
    return m
