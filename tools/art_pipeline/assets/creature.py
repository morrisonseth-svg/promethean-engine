"""The Creature (novel look): 8 ft, pale yellowish skin, flowing black hair, stitched, dark greatcoat."""
import rig, _humanoid as H
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=8, loop=True),
                   "walk": dict(frames=8, fps=12, loop=True),
                   "attack": dict(frames=10, fps=16, loop=False, hit_frame=5)})
def build():
    m = rig.mat
    return H.build(dict(leg=0.56, torso=0.72, hipw=0.17, shw=0.3, arm=0.47, head=0.135, hand=1.3, bulk=1.25, hunch=0.25,
        scar=True, coat_skirt=True,
        skin=m("skin", (0.42, 0.36, 0.2), rough=0.55), hair_=None,
        hair=m("hair", (0.012, 0.012, 0.015), rough=0.3),
        coat=m("coat", (0.07, 0.065, 0.06), rough=0.9, noise=0.5), sleeve=m("sleeve", (0.07, 0.065, 0.06), rough=0.9, noise=0.5),
        pants=m("pants", (0.1, 0.09, 0.075), rough=0.9, noise=0.4), boot=m("boot", (0.03, 0.025, 0.02), rough=0.5),
        stitch=m("stitch", (0.25, 0.05, 0.04), rough=0.8), eye=m("eye", (0.6, 0.62, 0.55), rough=0.1, emit=((0.7, 0.75, 0.6), 0.6))))

def pose_idle(r, t):
    b = sin(t)
    r.t("hips", z=-0.015 * (b + 1)); r.r("chest", x=-2 * b); r.r("head", x=3 * b, z=4 * sin(t, 1, 0.25))
    for s, sx in (("l", 1), ("r", -1)):
        r.r("ua_" + s, x=-6 + 2 * b, y=sx * 8); r.r("fa_" + s, x=-14 - 3 * b)
        r.r("th_" + s, x=-4, y=sx * -3); r.r("sn_" + s, x=7)

def pose_walk(r, t):
    s1 = sin(t)
    r.t("hips", z=-0.04 * abs(sin(t, 1, 0.25)) - 0.02); r.r("spine", z=8 * s1); r.r("chest", z=-10 * s1, x=4)
    for s, sg in (("l", 1), ("r", -1)):
        sw = sg * s1
        r.r("th_" + s, x=-30 * sw); r.r("sn_" + s, x=max(0, 45 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 5)
        r.r("ua_" + s, x=24 * sw, y=sg * 6); r.r("fa_" + s, x=-20 - 10 * max(0, -sw))

def pose_attack(r, t):
    # right-arm overhand smash: windup 0-0.4, strike 0.4-0.6, recover
    import math
    if t < 0.4: k = t / 0.4; w, s = k, 0
    elif t < 0.6: k = (t - 0.4) / 0.2; w, s = 1 - k, k
    else: k = (t - 0.6) / 0.4; w, s = 0, 1 - k * k
    r.r("spine", z=-25 * w + 30 * s); r.r("chest", x=12 * s - 8 * w, z=-10 * w + 10 * s)
    r.r("ua_r", x=-160 * w - 70 * s, y=-20 * w); r.r("fa_r", x=-60 * w - 10 * s)
    r.r("ua_l", x=-30 * w + 25 * s, y=15); r.r("fa_l", x=-40)
    r.r("th_r", x=-30 * s + 10 * w); r.r("sn_r", x=20 * s)
    r.r("th_l", x=20 * s - 5 * w); r.r("sn_l", x=15 * s + 5)
    r.t("hips", z=-0.08 * s, y=-0.1 * s)
