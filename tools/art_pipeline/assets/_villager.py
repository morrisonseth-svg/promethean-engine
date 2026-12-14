"""Ingolstadt townsfolk mob member. weapon = 'torch' or 'pitchfork'."""
import bpy, math, rig, _enemy as E
from rig import sin
from mathutils import Vector
SPEC = dict(anims={"idle": dict(frames=8, fps=8, loop=True), "walk": dict(frames=8, fps=11, loop=True),
                   "attack": dict(frames=11, fps=16, loop=False, hit_frame=8), **E.ANIMS_HD})   # 0.45 s wind-up
def make(weapon, seed):
    m = rig.mat; import random; random.seed(seed)
    skin = m("vl_skin%d" % seed, (0.5, 0.36, 0.26), rough=0.5, noise=0.2)
    shirt = m("vl_shirt%d" % seed, random.choice([(0.38, 0.35, 0.28), (0.3, 0.32, 0.36)]), rough=0.9, noise=0.4)
    vest = m("vl_vest%d" % seed, random.choice([(0.18, 0.1, 0.05), (0.12, 0.14, 0.08)]), rough=0.9, noise=0.4)
    pants = m("vl_pants%d" % seed, (0.13, 0.11, 0.08), rough=0.9, noise=0.4)
    wood = m("vl_wood", (0.18, 0.1, 0.05), rough=0.8, noise=0.4); iron = m("vl_iron", (0.15, 0.14, 0.13), rough=0.4, metal=0.9)
    fire = m("vl_fire", (1, 0.5, 0.1), emit=((1.0, 0.5, 0.12), 30.0))
    def extras(arm, body, B):
        C = E.C
        C._shell(body, "shirt", shirt, 0.05, {"hips", "spine", "chest", "sh_l", "sh_r", "ua_l", "ua_r", "neck"}, 0.5)
        C._shell(body, "vest", vest, 0.1, {"spine", "chest"}, 0.6, solid=0.03)
        C._shell(body, "boots", m("vl_boot", (0.05, 0.035, 0.02), rough=0.5), 0.08, {"sn_l", "sn_r", "ft_l", "ft_r"}, 0.45)
        C._hair(arm, m("vl_hair%d" % seed, (0.12, 0.08, 0.05), rough=0.6), body, length=(0.3, 0.5), wild=0.3, under=False)
        h, t = B["head"]; top = t + Vector((0, 0.05, -0.15))  # felt cap
        bpy.ops.mesh.primitive_cylinder_add(radius=0.95, depth=0.4, location=top); o = bpy.context.active_object; o.data.materials.append(vest); C._bone_obj(o, arm, "head")
        hh, ht = B["hand_r"]; d = (ht - hh).normalized()
        if weapon == "torch":
            bpy.ops.mesh.primitive_cylinder_add(radius=0.12, depth=4.5, vertices=8, location=hh + Vector((0, -0.2, 1.4)))
            o = bpy.context.active_object; o.data.materials.append(wood); C._bone_obj(o, arm, "hand_r")
            bpy.ops.mesh.primitive_cone_add(radius1=0.5, depth=1.8, location=hh + Vector((0, -0.2, 4.2))); o = bpy.context.active_object
            o.data.materials.append(fire); C._bone_obj(o, arm, "hand_r")
        else:
            bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=13.0, vertices=8, location=hh + d * 1.5)
            o = bpy.context.active_object; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(wood); C._bone_obj(o, arm, "hand_r")
            bpy.ops.mesh.primitive_cube_add(location=hh + d * 7.8, scale=(0.5, 0.08, 0.08)); o = bpy.context.active_object
            o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(iron); C._bone_obj(o, arm, "hand_r")
            for k in (-1, 0, 1):
                bpy.ops.mesh.primitive_cone_add(radius1=0.09, depth=1.8, location=hh + d * 8.6 + Vector((0.35 * k, 0, 0)))
                o = bpy.context.active_object; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(iron); C._bone_obj(o, arm, "hand_r")
    return E.build(1.75 + 0.05 * (seed % 3), skin, targets=[("caucasian-male-young.target", 1.0)], pants=pants, extras=extras,
                   rest={"fa_r": dict(x=-40)}, fists=("r",))
def pose_idle(r, t):
    b = sin(t); r.r("chest", x=4 + 2 * b); r.r("head", z=8 * sin(t, 1, 0.3))
    r.r("ua_r", x=-30, y=-6); r.r("fa_r", x=-50); r.r("ua_l", x=-5 + 3 * b, y=6); r.r("fa_l", x=-15)
    for s, sx in (("l", 1), ("r", -1)): r.r("th_" + s, x=-5, y=sx * 4); r.r("sn_" + s, x=8)
def pose_walk(r, t):
    s1 = sin(t); r.t("hips", z=-0.03 * abs(sin(t, 1, 0.25))); r.r("hips", z=6 * s1); r.r("chest", z=-8 * s1, x=6)
    for sd, sg in (("l", 1), ("r", -1)): r.r("th_" + sd, x=-28 * sg * s1); r.r("sn_" + sd, x=max(0, 45 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 4)
    r.r("ua_l", x=-22 * s1, y=6); r.r("fa_l", x=-20); r.r("ua_r", x=-30, y=-6); r.r("fa_r", x=-50)
def _att(r, t, poke):
    w = E._e(t / 0.65) if t < 0.65 else 0; s = E._e((t - 0.65) / 0.1) if t >= 0.65 else 0
    if t > 0.8: s = 1 - E._e((t - 0.8) / 0.2)
    if poke:  # pitchfork thrust
        r.r("ua_r", x=-30 + 40 * w - 70 * s, y=-6); r.r("fa_r", x=-50 - 30 * w + 40 * s); r.r("ua_l", x=-50 * (w + s), y=-20); r.r("fa_l", x=-60)
        r.r("chest", x=6 - 8 * w + 18 * s); r.t("hips", y=0.08 * w - 0.2 * s)
    else:     # overhead torch swing
        r.r("ua_r", x=-30 - 130 * w + 60 * s, y=-15 * w); r.r("fa_r", x=-50 + 20 * w - 10 * s); r.r("chest", x=6 - 10 * w + 22 * s, z=-15 * w + 15 * s)
        r.t("hips", y=-0.12 * s)
    r.r("th_l", x=-25 * s); r.r("sn_l", x=15 * s); r.t("hips", z=-0.05 * s)
pose_hit = E.pose_hit; pose_death = E.pose_death
