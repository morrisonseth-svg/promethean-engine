"""Twitcher: one of Victor's failed creations. Emaciated, hunched, mismatched long left arm, bald stitched skull,
rags. Moves in spasms (held poses broken by jerks)."""
import rig, _humanoid as H, random
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=10, loop=True),
                   "walk": dict(frames=8, fps=12, loop=True),
                   "attack": dict(frames=8, fps=14, loop=False, hit_frame=4),
                   "lurch": dict(frames=6, fps=16, loop=False),
                   "hit": dict(frames=4, fps=14, loop=False), "death": dict(frames=10, fps=12, loop=False)})
def build():
    """Built on the CC0 MakeHuman base: starved, hunched, bald, one over-long grafted left arm, rag breeches."""
    import bpy, mhrig, creature as C
    m = rig.mat
    flesh = m("tw_skin", (0.2, 0.18, 0.12), rough=0.55, noise=0.6)
    graft = m("tw_graft", (0.28, 0.16, 0.12), rough=0.5, noise=0.5)
    rag = m("tw_rag", (0.09, 0.075, 0.055), rough=0.95, noise=0.6)
    stitch = m("tw_stitch", (0.2, 0.03, 0.03), rough=0.8)
    eye = m("tw_eye", (0.9, 0.6, 0.2), emit=((1.0, 0.55, 0.15), 6.0))
    J, ms = mhrig.load(); arm = mhrig.build_armature(J)
    body = ms["body"]; body.data.materials.clear(); body.data.materials.append(flesh)
    for k in ("helper-skirt", "helper-hair"): bpy.data.objects.remove(ms.pop(k))
    others = [ms[k] for k in ("helper-tights", "helper-l-eye", "helper-r-eye")]
    mhrig.skin(arm, body, others)
    A = lambda n, **k: mhrig.model_rot(arm, n, **k)
    A("ua_l", y=30, x=10); A("ua_r", y=-40, x=10); A("fa_r", x=-50)
    A("spine", x=12); A("chest", x=28); A("neck", x=-10); A("head", x=-25, z=12)
    pb = arm.pose.bones
    pb["spine"].scale = (0.82, 0.85, 1.0); pb["chest"].scale = (0.95, 0.95, 1.0); pb["head"].scale = (1.15, 1.15, 1.15)
    pb["ua_l"].scale = (1.15, 1.3, 1.15); pb["fa_l"].scale = (1.1, 1.3, 1.1); pb["hand_l"].scale = (1.5, 1.6, 1.5)
    for sd in "lr": pb["th_" + sd].scale = (0.8, 1.0, 0.8)
    bpy.context.view_layer.update(); mhrig.bake_rest(arm, [body] + others)
    t = ms["helper-tights"]; t.data.materials.clear(); t.data.materials.append(rag); t.modifiers.new("push", "DISPLACE").strength = 0.06
    for e in ("helper-l-eye", "helper-r-eye"): ms[e].data.materials.clear(); ms[e].data.materials.append(eye)
    C._shell(body, "graft", graft, 0.04, {"ua_l", "fa_l", "hand_l"}, 0.5)  # mismatched, swollen grafted arm
    B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in arm.data.bones}
    C._stitches(arm, stitch, B)
    sh = B["ua_l"][0]
    bpy.ops.mesh.primitive_torus_add(location=sh, major_radius=0.6, minor_radius=0.05, rotation=(0, 1.2, 0))
    o = bpy.context.active_object; o.data.materials.append(stitch); C._bone_obj(o, arm, "ua_l")
    h, ht = B["head"]
    bpy.ops.mesh.primitive_torus_add(location=h.lerp(ht, 0.75), major_radius=0.75, minor_radius=0.04, rotation=(1.3, 0, 0))
    o = bpy.context.active_object; o.data.materials.append(stitch); C._bone_obj(o, arm, "head")
    root = rig.empty("root"); arm.parent = root
    k = 1.75 / (J["head-2"].z - J["ground"].z + 0.3)
    arm.scale = (k, k, k); arm.location = (0, 0, -J["ground"].z * k)
    return mhrig.BoneRig(root, arm, k)

def _jerk(t, n=4, seed=1):  # step noise: holds then snaps
    random.seed(seed * 100 + int(t * n)); return random.uniform(-1, 1)
def pose_idle(r, t):
    r.r("head", z=25 * _jerk(t, 4, 1), y=15 * _jerk(t, 4, 2)); r.r("chest", x=5 * sin(t), z=6 * _jerk(t, 2, 3))
    r.r("ua_l", x=-15, y=10 + 8 * _jerk(t, 4, 4)); r.r("fa_l", x=-25)
    r.r("ua_r", x=-30, y=-10); r.r("fa_r", x=-70 + 20 * _jerk(t, 4, 5))
    for s in "lr": r.r("th_" + s, x=-25); r.r("sn_" + s, x=35)
    r.t("hips", z=-0.08)
def pose_walk(r, t):
    s1 = sin(t); r.t("hips", z=-0.1 - 0.05 * abs(s1)); r.r("hips", y=8 * s1)
    r.r("head", z=20 * _jerk(t, 8, 7)); r.r("chest", x=10)
    for s, sg in (("l", 1), ("r", -1)):
        r.r("th_" + s, x=-25 - 25 * sg * s1); r.r("sn_" + s, x=35 + max(0, 30 * sg * s1))
    r.r("ua_l", x=-20 + 25 * s1, y=12); r.r("fa_l", x=-20); r.r("ua_r", x=-40, y=-8); r.r("fa_r", x=-60)
def pose_attack(r, t):
    w = min(1, t / 0.45) if t < 0.65 else max(0, 1 - (t - 0.65) / 0.3)
    hit = 1 if 0.45 <= t < 0.65 else 0
    r.r("chest", x=10 + 25 * hit - 10 * w * (1 - hit), z=20 * w - 35 * hit)
    r.r("ua_l", x=-120 * w * (1 - hit) - 80 * hit, y=30 * w); r.r("fa_l", x=-40 * (1 - hit))
    r.r("ua_r", x=-40, y=-10); r.r("fa_r", x=-70)
    r.r("head", z=30 * _jerk(t, 8, 9))
    for s in "lr": r.r("th_" + s, x=-25 - 15 * hit); r.r("sn_" + s, x=35)
    r.t("hips", z=-0.1, y=-0.15 * hit)

from _enemy import pose_hit, pose_death

def pose_lurch(r, t):  # spasmodic forward lunge-burst
    k = min(1, t / 0.35) if t < 0.6 else max(0, 1 - (t - 0.6) / 0.4)
    r.r("chest", x=25 * k, z=15 * _jerk(t, 6, 11)); r.r("head", x=-25 * k, z=30 * _jerk(t, 6, 12))
    r.r("ua_l", x=-90 * k, y=10); r.r("fa_l", x=-20); r.r("ua_r", x=40 * k, y=-15); r.r("fa_r", x=-70)
    r.r("th_l", x=-50 * k); r.r("sn_l", x=30 * k); r.r("th_r", x=25 * k); r.r("sn_r", x=40 * k); r.t("hips", z=-0.12 * k, y=-0.2 * k)
