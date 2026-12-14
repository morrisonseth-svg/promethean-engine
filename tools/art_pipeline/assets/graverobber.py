"""Grave robber (resurrection man): wiry, hooded cowl, sack over the shoulder, spade. Steals parts and flees."""
import bpy, rig, _enemy as E
from rig import sin
from mathutils import Vector
SPEC = dict(anims={"idle": dict(frames=8, fps=8, loop=True), "walk": dict(frames=8, fps=11, loop=True),
                   "attack": dict(frames=10, fps=15, loop=False, hit_frame=6), "steal": dict(frames=8, fps=12, loop=False, hit_frame=4),
                   "flee": dict(frames=6, fps=16, loop=True), **E.ANIMS_HD})
def build():
    m = rig.mat
    skin = m("gr_skin", (0.4, 0.3, 0.22), rough=0.5, noise=0.3); cloak = m("gr_cloak", (0.07, 0.07, 0.06), rough=0.95, noise=0.6)
    sack = m("gr_sack", (0.3, 0.24, 0.15), rough=1, noise=0.7); wood = m("gr_wood", (0.18, 0.1, 0.05), rough=0.8); iron = m("gr_iron", (0.2, 0.19, 0.18), rough=0.4, metal=0.9)
    def extras(arm, body, B):
        C = E.C
        C._shell(body, "coat", cloak, 0.08, {"hips", "spine", "chest", "sh_l", "sh_r", "ua_l", "ua_r", "fa_l", "fa_r"}, 0.45)
        C._shell(body, "hood", cloak, 0.28, {"head", "neck"}, 0.3, solid=0.04, face_open=True)
        C._shell(body, "boots", m("gr_boot", (0.04, 0.03, 0.02), rough=0.5), 0.08, {"sn_l", "sn_r", "ft_l", "ft_r"}, 0.45)
        c, ct = B["chest"]
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0.4, c.y + 1.4, ct.z - 0.6)); o = bpy.context.active_object
        o.scale = (0.9, 0.7, 1.2); o.data.materials.append(sack); bpy.ops.object.shade_smooth(); C._bone_obj(o, arm, "chest")
        hh, ht = B["hand_r"]; d = (ht - hh).normalized()
        bpy.ops.mesh.primitive_cylinder_add(radius=0.08, depth=8.0, vertices=8, location=hh + d * 1.0); o = bpy.context.active_object
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(wood); C._bone_obj(o, arm, "hand_r")
        bpy.ops.mesh.primitive_cube_add(location=hh + d * 5.4, scale=(0.45, 0.05, 0.6)); o = bpy.context.active_object
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(iron); C._bone_obj(o, arm, "hand_r")
    return E.build(1.72, skin, targets=[("caucasian-male-young.target", 1.0)], pants=m("gr_pants", (0.1, 0.09, 0.07), rough=0.9),
                   rest={"chest": dict(x=14), "neck": dict(x=-8), "fa_r": dict(x=-35)}, scales={"spine": (0.9, 1, 0.9)}, extras=extras, fists=("r",))
def pose_idle(r, t):
    b = sin(t); r.r("chest", x=3 * b); r.r("head", z=20 * sin(t, 1, 0.2))  # glancing around
    r.r("ua_r", x=-20, y=-6); r.r("fa_r", x=-45); r.r("ua_l", x=-10, y=8); r.r("fa_l", x=-30)
    for s, sx in (("l", 1), ("r", -1)): r.r("th_" + s, x=-12, y=sx * 6); r.r("sn_" + s, x=18)
def pose_walk(r, t):  # sneaking crouch-walk
    s1 = sin(t); r.t("hips", z=-0.1 - 0.02 * abs(sin(t, 1, 0.25))); r.r("hips", z=6 * s1); r.r("chest", x=10, z=-6 * s1)
    for sd, sg in (("l", 1), ("r", -1)): r.r("th_" + sd, x=-30 * sg * s1 - 15); r.r("sn_" + sd, x=max(0, 40 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 25)
    r.r("ua_l", x=-15 * s1, y=8); r.r("fa_l", x=-35); r.r("ua_r", x=-20, y=-6); r.r("fa_r", x=-45)
def pose_attack(r, t):  # spade swing
    w = E._e(t / 0.5) if t < 0.5 else 0; s = E._e((t - 0.5) / 0.12) if t >= 0.5 else 0
    if t > 0.65: s = 1 - E._e((t - 0.65) / 0.35)
    r.r("hips", z=-20 * w + 25 * s); r.r("chest", x=-6 * w + 20 * s, z=-25 * w + 30 * s)
    r.r("ua_r", x=-120 * w - 70 * s, y=-30 * w + 20 * s); r.r("fa_r", x=-30 * w - 10 * s); r.r("ua_l", x=-50 * (w + s), y=-15); r.r("fa_l", x=-50)
    r.r("th_l", x=-25 * s); r.r("sn_l", x=15 * s); r.t("hips", y=-0.1 * s, z=-0.04 * s)
def pose_steal(r, t):  # crouch, snatch, stuff into sack
    d = E._e(t / 0.4) * (1 - E._e((t - 0.6) / 0.4))
    r.t("hips", z=-0.4 * d); r.r("chest", x=40 * d); r.r("head", x=-20 * d)
    r.r("ua_l", x=-60 * d + 80 * E._e((t - 0.5) / 0.3), y=-10); r.r("fa_l", x=-30 * d)
    for sd in "lr": r.r("th_" + sd, x=-70 * d); r.r("sn_" + sd, x=110 * d); r.r("ft_" + sd, x=-30 * d)
def pose_flee(r, t):
    s1 = sin(t); r.t("hips", z=-0.05 - 0.06 * abs(sin(t, 1, 0.25))); r.r("spine", x=12); r.r("chest", x=12, z=-12 * s1); r.r("head", z=25, x=-10)
    for sd, sg in (("l", 1), ("r", -1)):
        sw = sg * s1; r.r("th_" + sd, x=-45 * sw - 10); r.r("sn_" + sd, x=max(0, 80 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 10)
    r.r("ua_l", x=40 * s1, y=10); r.r("fa_l", x=-50); r.r("ua_r", x=-20, y=-6); r.r("fa_r", x=-45)
pose_hit = E.pose_hit; pose_death = E.pose_death
