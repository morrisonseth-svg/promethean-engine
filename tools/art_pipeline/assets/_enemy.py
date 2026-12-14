"""Shared MakeHuman-based enemy body + generic hit/death poses for humanoid enemies."""
import bpy, math, rig, mhrig, creature as C
from rig import sin

def build(height, skin, targets=(), rest=None, scales=None, pants=None, push_pants=0.05, remove_tights=False, extras=None, fists=()):
    J, ms = mhrig.load(list(targets)); arm = mhrig.build_armature(J)
    body = ms["body"]; body.data.materials.clear(); body.data.materials.append(skin)
    for k in ("helper-skirt", "helper-hair"): bpy.data.objects.remove(ms.pop(k))
    if targets or remove_tights: bpy.data.objects.remove(ms.pop("helper-tights"))
    others = [ms[k] for k in ("helper-tights", "helper-l-eye", "helper-r-eye") if k in ms]
    mhrig.skin(arm, body, others)
    mhrig.model_rot(arm, "ua_l", y=40, x=10); mhrig.model_rot(arm, "ua_r", y=-40, x=10)
    for n, rr in (rest or {}).items(): mhrig.model_rot(arm, n, **rr)
    for n, sc in (scales or {}).items(): arm.pose.bones[n].scale = sc
    for sd in fists: mhrig.fist(arm, sd)
    bpy.context.view_layer.update(); mhrig.bake_rest(arm, [body] + others); C._smooth_shoulders(body)
    if pants:
        if "helper-tights" in ms:
            t = ms["helper-tights"]; t.data.materials.clear(); t.data.materials.append(pants)
            t.modifiers.new("push", "DISPLACE").strength = push_pants
        else:
            C._shell(body, "pants", pants, push_pants, {"hips", "th_l", "th_r", "sn_l", "sn_r"}, 0.4)
    eye = rig.mat("en_eye", (0.9, 0.6, 0.2), emit=((1.0, 0.55, 0.15), 6.0))
    for e in ("helper-l-eye", "helper-r-eye"): ms[e].data.materials.clear(); ms[e].data.materials.append(eye)
    B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in arm.data.bones}
    if extras: extras(arm, body, B)
    root = rig.empty("root"); arm.parent = root
    k = height / (B["head"][1].z - J["ground"].z + 0.3)
    arm.scale = (k, k, k); arm.location = (0, 0, -J["ground"].z * k)
    return mhrig.BoneRig(root, arm, k)

def ring(arm, mat, loc, r, bone, rot=(0, 0, 0), minor=0.04):
    bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=r, minor_radius=minor, rotation=rot)
    o = bpy.context.active_object; o.data.materials.append(mat); C._bone_obj(o, arm, bone); return o

def _e(a): a = min(1, max(0, a)); return a * a * (3 - 2 * a)

def pose_hit(r, t):
    k = [0.0, 1.0, 0.6, 0.2][min(3, int(t * 4))]
    r.r("chest", x=-18 * k, z=8 * k); r.r("head", x=-25 * k, z=-12 * k); r.t("hips", y=0.07 * k)
    r.r("ua_l", x=15 * k, y=20 * k); r.r("ua_r", x=15 * k, y=-20 * k); r.r("th_l", x=-8 * k); r.r("sn_l", x=12 * k)

def pose_death(r, t):
    """Collapse: knees fold, then topple back and sideways into a heap (stays inside the frame)."""
    a = _e(t / 0.4); b = _e((t - 0.35) / 0.55)
    r.r("hips", x=-60 * b, y=25 * b); r.t("hips", z=-0.5 * a - 0.3 * b, y=0.2 * b)
    r.r("chest", x=-15 * b, z=20 * a); r.r("head", x=-30 * b, z=30 * a)
    for sd, sx in (("l", 1), ("r", -1)):
        r.r("th_" + sd, x=-50 * a + 30 * b, y=sx * 15 * a); r.r("sn_" + sd, x=90 * a - 40 * b)
        r.r("ua_" + sd, x=30 * a - 60 * b, y=sx * (25 * a + 40 * b)); r.r("fa_" + sd, x=-30 * a)

ANIMS_HD = {"hit": dict(frames=4, fps=14, loop=False), "death": dict(frames=10, fps=12, loop=False)}
