"""Stitch-hound: a dog sewn from several animals. Mismatched pelt patches, exposed ribs, galvanic glow at the seams."""
import rig, math, sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "pipeline"))
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=8, loop=True),
                   "walk": dict(frames=8, fps=14, loop=True),
                   "attack": dict(frames=8, fps=14, loop=False, hit_frame=4),
                   "hit": dict(frames=4, fps=14, loop=False), "death": dict(frames=8, fps=12, loop=False)})
def build():
    """Organic body from a Skin-modifier skeleton (no external mesh needed), rigged with auto weights."""
    import bpy, bmesh, mhrig
    from mathutils import Vector
    m = rig.mat
    fur = m("hd_fur", (0.12, 0.09, 0.06), rough=0.95, noise=0.6); fur2 = m("hd_fur2", (0.3, 0.27, 0.22), rough=0.95, noise=0.55)
    flesh = m("hd_flesh", (0.32, 0.13, 0.11), rough=0.5, noise=0.4)
    glow = m("hd_glow", (0.3, 0.6, 1.0), emit=((0.45, 0.75, 1.0), 3.0))
    eye = m("hd_eye", (0.3, 0.6, 1.0), emit=((0.5, 0.8, 1.0), 10.0))
    P = {"tt": (0, .95, .55, .03), "tb": (0, .55, .68, .07), "pv": (0, .38, .7, .15), "md": (0, .05, .7, .14), "ch": (0, -.28, .72, .2),
         "nk": (0, -.47, .8, .13), "hd": (0, -.62, .86, .14), "sn": (0, -.96, .78, .07)}
    for sx, sd in ((1, "l"), (-1, "r")):
        P.update({"fs" + sd: (sx * .12, -.3, .62, .08), "fe" + sd: (sx * .12, -.28, .38, .06), "fw" + sd: (sx * .12, -.32, .1, .045),
                  "fp" + sd: (sx * .12, -.37, .03, .05), "bh" + sd: (sx * .13, .4, .62, .12), "bk" + sd: (sx * .13, .26, .4, .085),
                  "bo" + sd: (sx * .13, .46, .18, .055), "bp" + sd: (sx * .13, .41, .03, .05)})
    E = [("tt", "tb"), ("tb", "pv"), ("pv", "md"), ("md", "ch"), ("ch", "nk"), ("nk", "hd"), ("hd", "sn")]
    for sd in "lr":
        E += [("ch", "fs" + sd), ("fs" + sd, "fe" + sd), ("fe" + sd, "fw" + sd), ("fw" + sd, "fp" + sd),
              ("pv", "bh" + sd), ("bh" + sd, "bk" + sd), ("bk" + sd, "bo" + sd), ("bo" + sd, "bp" + sd)]
    keys = list(P); me = bpy.data.meshes.new("hound")
    me.from_pydata([P[k][:3] for k in keys], [(keys.index(a), keys.index(b)) for a, b in E], [])
    o = bpy.data.objects.new("hound", me); bpy.context.scene.collection.objects.link(o)
    sk = o.modifiers.new("skin", "SKIN"); sk.use_smooth_shade = True
    for i, k in enumerate(keys): me.skin_vertices[0].data[i].radius = (P[k][3], P[k][3] * (1.15 if k in ("ch", "md", "pv") else 1))
    me.skin_vertices[0].data[keys.index("tt")].use_root = True
    o.modifiers.new("sub", "SUBSURF").levels = 2
    bpy.context.view_layer.objects.active = o
    for mn in ("skin", "sub"): bpy.ops.object.modifier_apply(modifier=mn)
    # patchwork materials: rear half pale pelt, front dark, back-left leg bare flesh
    for mt in (fur, fur2, flesh): o.data.materials.append(mt)
    for f in o.data.polygons:
        c = f.center; f.material_index = 2 if (c.x > 0.06 and c.y > 0.2 and c.z < 0.5) else (1 if c.y > 0.1 else 0)
    bpy.ops.object.shade_smooth()
    # skeleton
    ad = bpy.data.armatures.new("hrig"); arm = bpy.data.objects.new("hrig", ad); bpy.context.scene.collection.objects.link(arm)
    bpy.ops.object.select_all(action="DESELECT"); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    V = lambda k: Vector(P[k][:3])
    def bone(n, h, t, p=None):
        b = ad.edit_bones.new(n); b.head = h; b.tail = t; b.parent = ad.edit_bones[p] if p else None; b.roll = 0
    bone("body", V("pv"), V("ch")); bone("neck", V("ch") + Vector((0, 0, .05)), V("nk"), "body"); bone("head", V("nk"), V("sn"), "neck")
    bone("jaw", V("hd") + Vector((0, 0, -.08)), V("sn") + Vector((0, 0, -.08)), "head"); bone("tail", V("tb"), V("tt"), "body")
    for sd in "lr":
        bone("uf" + sd, V("fs" + sd), V("fe" + sd), "body"); bone("lf" + sd, V("fe" + sd), V("fp" + sd), "uf" + sd)
        bone("ub" + sd, V("bh" + sd), V("bk" + sd), "body"); bone("lb" + sd, V("bk" + sd), V("bp" + sd), "ub" + sd)
    bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.select_all(action="DESELECT"); o.select_set(True); arm.select_set(True); bpy.context.view_layer.objects.active = arm
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    def att(obj, b):
        mw = obj.matrix_world.copy(); obj.parent = arm; obj.parent_type = "BONE"; obj.parent_bone = b
        bpy.context.view_layer.update(); obj.matrix_world = mw
    # lower jaw with teeth line, ears, eyes, galvanic seams
    bpy.ops.mesh.primitive_cube_add(location=(0, -.78, .73), scale=(.055, .12, .025)); j = bpy.context.active_object
    j.modifiers.new("s", "SUBSURF").levels = 1; j.data.materials.append(flesh); att(j, "jaw")
    for sx in (-1, 1):
        bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=.045, depth=.1, location=(sx * .09, -.56, .95), rotation=(-1.2, sx * .9, 0))
        e = bpy.context.active_object; e.data.materials.append(fur2 if sx > 0 else fur); att(e, "head")
        bpy.ops.mesh.primitive_uv_sphere_add(radius=.02, location=(sx * .065, -.76, .9)); e = bpy.context.active_object
        e.data.materials.append(eye); att(e, "head")
    for loc, r, b, rot in (((0, -.47, .8), .14, "neck", (1.2, 0, 0)), ((0, .12, .7), .155, "body", (1.57, 0, 0)), ((.13, .38, .52), .08, "ubl", (0, 0, 0))):
        bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=r, minor_radius=.008, rotation=rot)
        e = bpy.context.active_object; e.data.materials.append(glow); att(e, b)
    root = rig.empty("root"); arm.parent = root
    return mhrig.BoneRig(root, arm, 1.0)

def pose_idle(r, t):
    b = sin(t); r.r("body", x=2 * b); r.t("body", z=0.01 * b); r.r("head", z=12 * sin(t, 1, 0.3), x=-5 * b)
    r.r("jaw", x=-10 - 8 * (b + 1)); r.r("tail", z=20 * sin(t, 2))
def pose_walk(r, t):
    r.t("body", z=0.03 * abs(sin(t))); r.r("body", x=4 * sin(t, 2)); r.r("head", x=6 * sin(t, 2))
    for leg, ph in (("fl", 0), ("br", 0.05), ("fr", 0.5), ("bl", 0.55)):
        s = sin(t, 1, ph); r.r("u" + leg, x=(-30 if leg[0] == "f" else -22) * s); r.r("l" + leg, x=max(0, 40 * sin(t, 1, ph + 0.25)))
    r.r("tail", z=25 * sin(t, 1)); r.r("jaw", x=-15)
def pose_attack(r, t):  # crouch then lunge-bite
    c = min(1, t / 0.4); l = 0 if t < 0.4 else (1 - abs((t - 0.6) / 0.25)) if t < 0.85 else 0
    l = max(0, l); bite = 1 if 0.5 <= t < 0.7 else 0
    r.t("body", y=-0.3 * l, z=-0.1 * c * (1 - l) + 0.08 * l); r.r("body", x=6 * c * (1 - l) - 10 * l)
    r.r("head", x=15 * c * (1 - l) - 20 * l); r.r("jaw", x=-45 * c * (1 - bite))
    for leg in ("fl", "fr"): r.r("u" + leg, x=-50 * l + 20 * c * (1 - l)); r.r("l" + leg, x=30 * c * (1 - l))
    for leg in ("bl", "br"): r.r("u" + leg, x=25 * l - 10 * c); r.r("l" + leg, x=20 * c * (1 - l))

def pose_hit(r, t):
    k = [0.0, 1.0, 0.6, 0.2][min(3, int(t * 4))]; r.r("body", x=-10 * k, z=8 * k); r.r("head", x=-20 * k, z=-15 * k); r.t("body", y=0.06 * k)
def pose_death(r, t):  # legs buckle, rolls onto its side
    a = min(1, t / 0.4); b = min(1, max(0, (t - 0.3) / 0.5))
    r.t("body", z=-0.3 * a - 0.15 * b); r.r("body", y=80 * b); r.r("head", x=20 * b, y=20 * b); r.r("jaw", x=-30 * b); r.r("tail", z=-20 * b)
    for leg in ("fl", "fr", "bl", "br"): r.r("u" + leg, x=(-40 if leg[0] == "f" else 40) * a); r.r("l" + leg, x=(60 if leg[0] == "f" else -40) * a)
