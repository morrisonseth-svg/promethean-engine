"""The Mismatched: an early stitch-job of clashing parts. One huge brute arm (dark, hairy), one small withered arm,
a too-small head on a thick neck, two skin tones meeting at glowing seams. Lurching, lopsided; swings the big arm."""
import bpy, rig, _enemy as E
from mathutils import Vector
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=8, loop=True), "walk": dict(frames=8, fps=10, loop=True),
                   "attack": dict(frames=12, fps=14, loop=False, hit_frame=9), **E.ANIMS_HD})
def build():
    m = rig.mat
    skin = m("mm_skin", (0.3, 0.25, 0.17), rough=0.5, noise=0.45)
    dark = m("mm_dark", (0.12, 0.08, 0.06), rough=0.6, noise=0.5)
    glow = m("mm_glow", (0.3, 0.6, 1.0), emit=((0.45, 0.75, 1.0), 4.0))
    rag = m("mm_rag", (0.1, 0.08, 0.06), rough=0.95, noise=0.6)
    def extras(arm, body, B):
        E.C._shell(body, "brute_arm", dark, 0.06, {"ua_r", "fa_r", "hand_r"} | {b for b in B if b.endswith("_r") and b[0] == "f" and b[1].isdigit()}, 0.5)
        h, t = B["ua_r"]; E.ring(arm, glow, h.lerp(t, 0.03), 0.75, "ua_r", (0, -1.3, 0))
        n, nt = B["neck"]; E.ring(arm, glow, n.lerp(nt, 0.4), 0.75, "neck")
        c, ct = B["spine"]; E.ring(arm, glow, c.lerp(ct, 0.6), 1.45, "spine", minor=0.03).scale = (1, 0.8, 1)
        # third arm, sewn onto the upper back and reaching over the left shoulder
        from mathutils import Matrix
        fl = {b for b in B if b.endswith("_l") and b[0] == "f" and b[1].isdigit()}
        a3 = E.C._shell(body, "arm3", m("mm_skin3", (0.24, 0.27, 0.2), rough=0.5, noise=0.5), 0.0, {"ua_l", "fa_l", "hand_l"} | fl, 0.5)
        a3.modifiers.clear(); sh = B["ua_l"][0].copy()
        a3.data.transform(Matrix.Translation(-sh)); a3.location = sh + Vector((-0.5, 0.9, 0.5))
        a3.rotation_euler = (-1.0, 0.6, 0.3); a3.scale = (1.1, 1.1, 1.1); E.C._bone_obj(a3, arm, "chest")
        E.ring(arm, glow, sh + Vector((-0.5, 0.9, 0.5)), 0.55, "chest", (0.6, 0.4, 0))
    return E.build(2.05, skin, targets=[("caucasian-male-young.target", 1.0), ("universal-male-young-maxmuscle-averageweight.target", 0.6)],
                   rest={"chest": dict(x=10, y=-8), "head": dict(z=10)},
                   scales={"head": (0.75, 0.75, 0.75), "neck": (1.4, 0.8, 1.4), "ua_r": (1.6, 1.15, 1.6), "fa_r": (1.3, 1.2, 1.3),
                           "hand_r": (1.4, 1.3, 1.4), "ua_l": (0.7, 0.9, 0.7), "fa_l": (0.8, 0.85, 0.8), "sh_r": (1, 1.3, 1)},
                   pants=rag, push_pants=0.05, extras=extras)
def pose_idle(r, t):
    b = sin(t); r.r("chest", x=3 * b, y=-4); r.r("head", z=8 * sin(t, 1, 0.3))
    r.r("ua_r", x=-5 + 3 * b, y=-6); r.r("fa_r", x=-15); r.r("ua_l", x=-20, y=12); r.r("fa_l", x=-70)
    for s, sx in (("l", 1), ("r", -1)): r.r("th_" + s, x=-8, y=sx * 6); r.r("sn_" + s, x=12)
def pose_walk(r, t):  # lopsided lurch, big arm swinging
    s1 = sin(t); r.t("hips", z=-0.05 * abs(sin(t, 1, 0.25))); r.r("hips", y=8 * s1, z=8 * s1); r.r("chest", z=-10 * s1, y=-6)
    for s, sg in (("l", 1), ("r", -1)):
        r.r("th_" + s, x=-26 * sg * s1); r.r("sn_" + s, x=max(0, 40 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 6)
    r.r("ua_r", x=-30 * s1, y=-8); r.r("fa_r", x=-20); r.r("ua_l", x=-20, y=12); r.r("fa_l", x=-70)
def pose_attack(r, t):  # slow two-arm overhead slam: 0.6 s wind-up (frames 0-8), impact frame 9
    w = E._e(t / 0.7) if t < 0.7 else 0; s = E._e((t - 0.7) / 0.08) if t >= 0.7 else 0
    if t > 0.8: s = 1 - E._e((t - 0.8) / 0.2) * 0.8
    r.r("chest", x=-14 * w + 35 * s, y=-6); r.r("head", x=-10 * w + 10 * s); r.r("spine", x=-6 * w + 10 * s)
    r.r("ua_r", x=-170 * w - 60 * s, y=-15 * w); r.r("fa_r", x=-40 * w - 10 * s)
    r.r("ua_l", x=-160 * w - 55 * s, y=15 * w); r.r("fa_l", x=-50 * w - 20 * s)
    for sd in "lr": r.r("th_" + sd, x=-25 * s - 5 * w); r.r("sn_" + sd, x=30 * s + 5 * w)
    r.t("hips", z=-0.14 * s + 0.03 * w, y=-0.06 * s)
pose_hit = E.pose_hit; pose_death = E.pose_death
