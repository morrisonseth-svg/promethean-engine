"""The Hollow: a gutted cadaver from Victor's dissection table. Emptied ribcage (dark cavity glowing faintly),
grey waxy skin, slack jaw, toe tag. Slow, relentless shamble; claws downward."""
import bpy, rig, _enemy as E
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=8, loop=True), "walk": dict(frames=8, fps=9, loop=True),
                   "attack": dict(frames=8, fps=12, loop=False, hit_frame=5),
                   "run": dict(frames=6, fps=16, loop=True), "explode": dict(frames=6, fps=14, loop=False, hit_frame=5), **E.ANIMS_HD})
def build():
    m = rig.mat
    skin = m("ho_skin", (0.22, 0.23, 0.2), rough=0.4, noise=0.5)
    cav = m("ho_cavity", (0.05, 0.01, 0.01), rough=0.6, emit=((0.35, 0.05, 0.02), 0.15))
    rag = m("ho_rag", (0.08, 0.07, 0.06), rough=0.95, noise=0.6)
    def extras(arm, body, B):
        c, ct = B["chest"]  # open cavity: dark slab set into the belly/chest front with rib bars across
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=(0, c.y - 0.75, (c.z + ct.z) / 2 - 0.3))
        o = bpy.context.active_object; o.scale = (0.55, 0.35, 0.95); o.data.materials.append(cav); E.C._bone_obj(o, arm, "chest")
        bone = m("ho_bone", (0.5, 0.46, 0.38), rough=0.5)
        for i in range(4):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.045, depth=1.0, location=(0, c.y - 1.0, c.z + 0.4 - i * 0.28), rotation=(0, 1.57, 0))
            o = bpy.context.active_object; o.data.materials.append(bone); E.C._bone_obj(o, arm, "chest")
    return E.build(1.9, skin, targets=[("universal-male-young-maxmuscle-minweight.target", 0.4)],
                   rest={"spine": dict(x=8), "chest": dict(x=14), "neck": dict(x=10), "head": dict(x=-5, z=-18)},
                   scales={"head": (1.05, 1.05, 1.05)}, pants=rag, push_pants=0.04, extras=extras)
def pose_idle(r, t):
    b = sin(t); r.r("chest", x=3 * b); r.r("head", z=6 * sin(t, 1, 0.3), x=4 * b)
    for s, sx in (("l", 1), ("r", -1)): r.r("ua_" + s, x=-8 + 3 * b, y=sx * -5); r.r("fa_" + s, x=-10); r.r("th_" + s, x=-6); r.r("sn_" + s, x=10)
def pose_walk(r, t):  # dragging shamble: right leg drags
    s1 = sin(t); r.t("hips", z=-0.03 * abs(s1)); r.r("hips", z=6 * s1, y=5 * s1); r.r("chest", z=-6 * s1, x=6); r.r("head", z=10 * s1)
    r.r("th_l", x=-28 * s1); r.r("sn_l", x=max(0, 40 * sin(t, 1, 0.25)) + 5)
    r.r("th_r", x=12 * s1 + 4); r.r("sn_r", x=10); r.r("ft_r", x=25)
    r.r("ua_l", x=-50 + 10 * s1, y=-5); r.r("fa_l", x=-20); r.r("ua_r", x=-40 - 10 * s1, y=5); r.r("fa_r", x=-25)
def pose_attack(r, t):  # both arms rise and rake down
    w = E._e(t / 0.5) if t < 0.5 else 0; s = E._e((t - 0.5) / 0.2) if t >= 0.5 else 0
    if t > 0.75: s = 1 - E._e((t - 0.75) / 0.25)
    r.r("chest", x=-8 * w + 25 * s); r.r("head", x=-10 * w + 10 * s)
    for sd, sx in (("l", 1), ("r", -1)): r.r("ua_" + sd, x=-150 * w - 60 * s, y=sx * -15 * w); r.r("fa_" + sd, x=-30 * w - 20 * s)
    r.r("th_l", x=-20 * s); r.r("sn_l", x=15 * s); r.t("hips", y=-0.1 * s, z=-0.05 * s)
def pose_run(r, t):  # reckless sprint, arms flailing, head lolling
    s1 = sin(t); r.t("hips", z=-0.06 - 0.06 * abs(sin(t, 1, 0.25))); r.r("spine", x=15); r.r("chest", x=12, z=-12 * s1); r.r("head", z=18 * sin(t, 2), x=-12)
    for sd, sg in (("l", 1), ("r", -1)):
        sw = sg * s1; r.r("th_" + sd, x=-45 * sw - 10); r.r("sn_" + sd, x=max(0, 80 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 10)
        r.r("ua_" + sd, x=45 * sw, y=sg * -25); r.r("fa_" + sd, x=-30 - 30 * max(0, -sw))
def pose_explode(r, t):  # seizes up and swells before bursting (VFX in engine on the last frame)
    k = t * 1.2; j = sin(t, 4)
    r.r("chest", x=-20 * k + 4 * j); r.r("head", x=-35 * k, z=10 * j); r.t("hips", z=0.04 * k)
    for sd, sx in (("l", 1), ("r", -1)): r.r("ua_" + sd, x=-20 * k, y=sx * 70 * k); r.r("fa_" + sd, x=-20 * k)
    r.arm.pose.bones["chest"].scale = (1 + 0.35 * k, 1 + 0.35 * k, 1 + 0.25 * k)
pose_hit = E.pose_hit; pose_death = E.pose_death
