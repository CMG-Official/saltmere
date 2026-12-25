"""Cameras, skies, fog and Cycles settings."""
import math, time
import bpy
from mathutils import Vector
import mats
def camera(pos, look, fov=50, dof=None, fstop=2.8, roll=0.):
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); bpy.context.scene.collection.objects.link(o); o.location = pos; q = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y"); o.rotation_euler = q.to_euler(); o.rotation_euler.rotate_axis("Z", roll); c.angle = math.radians(fov); c.clip_end = 20000; c.clip_start = .05
    if dof: c.dof.use_dof = True; c.dof.focus_distance = dof; c.dof.aperture_fstop = fstop
    bpy.context.scene.camera = o; return o
def sky(strength=1., elevation=30., azimuth=0., dust=1., plain=None, sun=1.):
    """Real sky with sun, or a plain glow (plain=(r, g, b)) for night and heavy fog."""
    w = bpy.data.worlds.new("w"); bpy.context.scene.world = w; g = mats.G(w); o = g.n("ShaderNodeOutputWorld")
    if plain: b = g.n("ShaderNodeBackground", {0: plain, 1: strength})
    else:
        t = g.n("ShaderNodeTexSky"); t.sky_type = "MULTIPLE_SCATTERING" if "MULTIPLE_SCATTERING" in [i.identifier for i in t.bl_rna.properties["sky_type"].enum_items] else t.sky_type; t.sun_elevation = math.radians(elevation); t.sun_rotation = math.radians(azimuth); t.sun_intensity = sun
        for a in ("aerosol_density", "dust_density"):
            if hasattr(t, a): setattr(t, a, dust)
        b = g.n("ShaderNodeBackground", {0: t.outputs[0], 1: strength * .12})
    g.t.links.new(b.outputs[0], o.inputs[0]); return w
def light(kind, pos, color, power, size=.3, look=None, angle=60, blend=.4, vol=1.):
    l = bpy.data.lights.new("l", kind); o = bpy.data.objects.new("l", l); bpy.context.scene.collection.objects.link(o); o.location = pos; l.color = color; l.energy = power; l.volume_factor = vol
    if kind == "AREA": l.size = size
    else: l.shadow_soft_size = size
    if kind == "SPOT": l.spot_size = math.radians(angle); l.spot_blend = blend
    if look: o.rotation_euler = (Vector(look) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()
    return o
def fog(box, density, color=(.9, .92, .95), aniso=.45, patchy=.0, scale=.05, falloff=None):
    """A box of mist. falloff: height in metres over which it thins out."""
    x0, y0, z0, x1, y1, z1 = box; me = bpy.data.meshes.new("fog"); me.from_pydata([(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)], [], [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]); o = bpy.data.objects.new("fog", me); bpy.context.scene.collection.objects.link(o); m = bpy.data.materials.new("fog"); g = mats.G(m); me.materials.append(m); d = density
    if patchy: d = g.math("MULTIPLY", density, g.ramp(g.noise(g.pos(), scale, 4, .6), .34, .72, 1 - patchy, 1 + patchy))
    if falloff: z = g.n("ShaderNodeSeparateXYZ", {0: g.pos()}).outputs[2]; d = g.math("MULTIPLY", d, g.math("EXPONENT", g.math("DIVIDE", g.math("SUBTRACT", z0, z), falloff)))
    v = g.n("ShaderNodeVolumeScatter", {"Color": color, "Density": d, "Anisotropy": aniso}); out = g.n("ShaderNodeOutputMaterial"); g.t.links.new(v.outputs[0], out.inputs[1]); return o
def setup(w, h, samples, noise=.03, look="AgX - Medium High Contrast", exposure=0., volume=False, bounces=6, tile=1024, limit=0):
    s = bpy.context.scene; s.render.engine = "CYCLES"; c = s.cycles; c.device = "CPU"; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = noise; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_input_passes = "RGB_ALBEDO_NORMAL"; c.max_bounces = bounces; c.diffuse_bounces = min(3, bounces); c.glossy_bounces = 4; c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.volume_bounces = 1 if volume else 0; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6; c.sample_clamp_direct = 0; c.use_light_tree = True; c.time_limit = limit; c.use_auto_tile = True; c.tile_size = tile
    s.render.use_persistent_data = False; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; s.view_settings.view_transform = "AgX"; s.view_settings.look = look; s.view_settings.exposure = exposure; s.render.image_settings.file_format = "PNG"; s.render.threads_mode = "AUTO"
def go(path): t = time.time(); bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); print("RENDERED", path, round(time.time() - t), "s", flush=True)
