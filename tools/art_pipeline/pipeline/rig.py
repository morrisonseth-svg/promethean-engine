"""Shared Blender helpers: scene, isometric camera, lights, materials, primitive rigs.
Every asset module defines SPEC (dict) and build() -> Rig. See README.md."""
import bpy, math
from mathutils import Vector, Euler

CFG = dict(frame=128, ppm=40.0, pivot=(64, 112), elev=30.0, supersample=2, samples=48)
DIRS = ["S", "SW", "W", "NW", "N", "NE", "E", "SE"]
def dir_yaw(i):  # model faces -Y at yaw 0; S (toward screen bottom) = 45 deg
    return math.radians(45 - 45 * i)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"
    sc.cycles.samples = CFG["samples"]; sc.cycles.use_denoising = False
    sc.render.film_transparent = True
    fw, fh = CFG.get("frame_wh", (CFG["frame"], CFG["frame"]))
    sc.render.resolution_x = fw * CFG["supersample"]; sc.render.resolution_y = fh * CFG["supersample"]
    sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGBA"
    sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.022, 0.03, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    _camera(sc); _lights()
    return sc

def _camera(sc):
    cd = bpy.data.cameras.new("cam"); cd.type = "ORTHO"
    fw, fh = CFG.get("frame_wh", (CFG["frame"], CFG["frame"])); f = max(fw, fh)
    cd.ortho_scale = f / CFG["ppm"]
    px, py = CFG["pivot"]
    cd.shift_x = (fw / 2 - px) / f; cd.shift_y = (py - fh / 2) / f
    cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
    e = math.radians(CFG["elev"]); d = 30
    cam.location = (d * math.cos(e) * 0.7071, -d * math.cos(e) * 0.7071, d * math.sin(e))
    cam.rotation_euler = Euler((math.radians(90 - CFG["elev"]), 0, math.radians(45)))

def _lights():
    # Fixed in screen space: warm torch key from upper-left, cold rim from behind, dim fill.
    def sun(name, rot, energy, col):
        l = bpy.data.lights.new(name, "SUN"); l.energy = energy; l.color = col; l.angle = math.radians(8)
        o = bpy.data.objects.new(name, l); bpy.context.scene.collection.objects.link(o)
        o.rotation_euler = Euler([math.radians(a) for a in rot])
    sun("key", (50, 0, -20), 3.3, (1.0, 0.78, 0.55))
    sun("rim", (-60, 0, 200), 4.0, (0.55, 0.7, 1.0))
    sun("fill", (70, 0, 120), 0.5, (0.6, 0.6, 0.7))

_mats = {}
def mat(name, color, rough=0.8, metal=0.0, emit=None, noise=0.0, sss=0.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if noise:
        nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 6
        r = nt.nodes.new("ShaderNodeValToRGB")
        r.color_ramp.elements[0].color = (*[c * (1 - noise) for c in color], 1)
        r.color_ramp.elements[1].color = (*color, 1)
        nt.links.new(nz.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (*color, 1)
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.4, 0.15, 0.1)
    if emit:
        b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    _mats[name] = m; return m

def _link(o): bpy.context.scene.collection.objects.link(o); return o

def empty(name, parent=None, loc=(0, 0, 0)):
    e = _link(bpy.data.objects.new(name, None)); e.parent = parent; e.location = loc; return e

def _prim(kind, **kw):
    getattr(bpy.ops.mesh, "primitive_%s_add" % kind)(**kw)
    o = bpy.context.active_object; bpy.ops.object.shade_smooth(); return o

def part(kind, parent, loc=(0, 0, 0), scale=(1, 1, 1), rot=(0, 0, 0), material=None, **kw):
    """Mesh primitive parented to a joint. kind: uv_sphere, cylinder, cube, cone, torus."""
    o = _prim(kind, **kw); o.parent = parent; o.location = loc; o.scale = scale
    o.rotation_euler = Euler([math.radians(a) for a in rot])
    if material: o.data.materials.append(material)
    return o

def limb(name, parent, loc, length, r0, r1, material, joint_mat=None):
    """Joint empty at loc; tapered capsule hanging down -Z along its length. Returns joint."""
    j = empty(name, parent, loc)
    c = part("cone", j, loc=(0, 0, -length / 2), radius1=r1, radius2=r0, depth=length, vertices=12, material=material)
    part("uv_sphere", j, scale=(r0, r0, r0), segments=12, ring_count=8, material=joint_mat or material)
    part("uv_sphere", j, loc=(0, 0, -length), scale=(r1, r1, r1), segments=12, ring_count=8, material=joint_mat or material)
    return j

def rot(obj, x=0, y=0, z=0):
    obj.rotation_euler = Euler((math.radians(x), math.radians(y), math.radians(z)))

class Rig:
    def __init__(self, root, joints, rest=None):
        self.root, self.j = root, joints
        self.rest = {k: (v.location.copy(), v.rotation_euler.copy()) for k, v in joints.items()}
    def reset(self):
        for k, (l, r) in self.rest.items(): self.j[k].location = l.copy(); self.j[k].rotation_euler = r.copy()
    def r(self, name, x=0, y=0, z=0):  # rotate relative to rest, degrees
        base = self.rest[name][1]
        self.j[name].rotation_euler = Euler((base.x + math.radians(x), base.y + math.radians(y), base.z + math.radians(z)))
    def t(self, name, x=0, y=0, z=0):
        base = self.rest[name][0]; self.j[name].location = base + Vector((x, y, z))

def sin(t, k=1.0, ph=0.0): return math.sin(2 * math.pi * (k * t + ph))
