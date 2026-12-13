"""Twitcher: one of Victor's failed creations. Emaciated, hunched, mismatched long left arm, bald stitched skull,
rags. Moves in spasms (held poses broken by jerks)."""
import rig, _humanoid as H, random
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=10, loop=True),
                   "walk": dict(frames=8, fps=12, loop=True),
                   "attack": dict(frames=8, fps=14, loop=False, hit_frame=4)})
def build():
    m = rig.mat
    flesh = m("tw_skin", (0.24, 0.2, 0.14), rough=0.6, noise=0.5)
    rag = m("tw_rag", (0.11, 0.09, 0.07), rough=0.95, noise=0.6)
    return H.build(dict(leg=0.46, torso=0.6, hipw=0.12, shw=0.2, arm=0.44, arm_l=1.35, head=0.11, hand=1.5, bulk=0.75, hunch=1.5,
        scar=True, skin=flesh, coat=rag, sleeve=flesh, pants=rag, boot=rag,
        stitch=m("tw_stitch", (0.2, 0.03, 0.03), rough=0.8), eye=m("tw_eye", (0.9, 0.6, 0.2), emit=((1.0, 0.55, 0.15), 4.0))))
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
    w = min(1, t / 0.45); s = 0 if t < 0.45 else max(0, 1 - (t - 0.5) / 0.5)
    hit = 1 if 0.45 <= t < 0.65 else 0
    r.r("chest", x=10 + 25 * hit - 10 * w * (1 - hit), z=20 * w - 35 * hit)
    r.r("ua_l", x=-120 * w * (1 - hit) - 80 * hit, y=30 * w); r.r("fa_l", x=-40 * (1 - hit))
    r.r("ua_r", x=-40, y=-10); r.r("fa_r", x=-70)
    r.r("head", z=30 * _jerk(t, 8, 9))
    for s in "lr": r.r("th_" + s, x=-25 - 15 * hit); r.r("sn_" + s, x=35)
    r.t("hips", z=-0.1, y=-0.15 * hit)
