"""Stitch-hound: a dog sewn from several animals. Mismatched pelt patches, exposed ribs, galvanic glow at the seams."""
import rig, math
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=8, loop=True),
                   "walk": dict(frames=8, fps=14, loop=True),
                   "attack": dict(frames=8, fps=14, loop=False, hit_frame=4)})
def build():
    m = rig.mat
    fur = m("hd_fur", (0.16, 0.12, 0.08), rough=0.95, noise=0.6); fur2 = m("hd_fur2", (0.32, 0.29, 0.24), rough=0.95, noise=0.5)
    flesh = m("hd_flesh", (0.3, 0.13, 0.11), rough=0.5, sss=0.2); bone = m("hd_bone", (0.22, 0.1, 0.08), rough=0.6)
    glow = m("hd_glow", (0.3, 0.6, 1.0), emit=((0.4, 0.75, 1.0), 3.0))
    root = rig.empty("root"); J = {}
    body = rig.empty("body", root, (0, 0, 0.62)); J["body"] = body
    rig.part("uv_sphere", body, loc=(0, -0.22, 0.02), scale=(0.2, 0.3, 0.22), segments=14, ring_count=8, material=fur)
    rig.part("uv_sphere", body, loc=(0, 0.22, 0.0), scale=(0.16, 0.28, 0.17), segments=14, ring_count=8, material=fur2)
    for i in range(3):  # exposed ribs between patches
        rig.part("torus", body, loc=(0, -0.02 + i * 0.06, 0.0), rot=(90, 0, 0), major_radius=0.165, minor_radius=0.014, material=bone)
    rig.part("torus", body, loc=(0, 0.0, 0.0), rot=(90, 0, 0), major_radius=0.19, minor_radius=0.006, material=glow)
    nk = rig.empty("neck", body, (0, -0.45, 0.12)); J["neck"] = nk
    rig.part("cylinder", nk, loc=(0, -0.08, 0.04), rot=(-60, 0, 0), scale=(0.09, 0.09, 0.13), vertices=10, material=flesh)
    hd = rig.empty("head", nk, (0, -0.17, 0.1)); J["head"] = hd
    rig.part("uv_sphere", hd, scale=(0.12, 0.14, 0.11), segments=12, ring_count=8, material=fur)
    rig.part("cube", hd, loc=(0, -0.17, -0.03), scale=(0.06, 0.1, 0.045), material=fur2)
    jaw = rig.empty("jaw", hd, (0, -0.05, -0.06)); J["jaw"] = jaw
    rig.part("cube", jaw, loc=(0, -0.11, -0.02), scale=(0.055, 0.1, 0.025), material=flesh)
    for sx in (-1, 1):
        rig.part("cone", hd, loc=(sx * 0.07, 0.04, 0.12), rot=(-20, sx * 20, 0), radius1=0.04, depth=0.12, vertices=6, material=fur2)
        rig.part("uv_sphere", hd, loc=(sx * 0.06, -0.11, 0.04), scale=(0.022,) * 3, segments=8, ring_count=6, material=glow)
    for name, x, y, ln in (("fl", 0.12, -0.38, 0.3), ("fr", -0.12, -0.38, 0.3), ("bl", 0.12, 0.36, 0.3), ("br", -0.12, 0.36, 0.3)):
        up = rig.limb("u" + name, body, (x, y, -0.05), ln, 0.065, 0.045, fur if name in ("fl", "br") else fur2); J["u" + name] = up
        lo = rig.limb("l" + name, up, (0, 0, -ln), 0.28, 0.04, 0.03, flesh if name == "bl" else fur); J["l" + name] = lo
        if name[0] == "b": up.rotation_euler.x = math.radians(-25); lo.rotation_euler.x = math.radians(40)
    tail = rig.empty("tail", body, (0, 0.48, 0.08)); J["tail"] = tail
    rig.part("cone", tail, loc=(0, 0.15, 0.05), rot=(-70, 0, 0), radius1=0.035, radius2=0.01, depth=0.35, vertices=8, material=flesh)
    return rig.Rig(root, J)
def pose_idle(r, t):
    b = sin(t); r.r("body", x=2 * b); r.t("body", z=0.01 * b); r.r("head", z=12 * sin(t, 1, 0.3), x=-5 * b)
    r.r("jaw", x=-10 - 8 * (b + 1)); r.r("tail", z=20 * sin(t, 2))
def pose_walk(r, t):
    r.t("body", z=0.03 * abs(sin(t))); r.r("body", x=4 * sin(t, 2)); r.r("head", x=6 * sin(t, 2))
    for leg, ph in (("fl", 0), ("br", 0.05), ("fr", 0.5), ("bl", 0.55)):
        s = sin(t, 1, ph); r.r("u" + leg, x=-30 * s); r.r("l" + leg, x=max(0, 40 * sin(t, 1, ph + 0.25)))
    r.r("tail", z=25 * sin(t, 1)); r.r("jaw", x=-15)
def pose_attack(r, t):  # crouch then lunge-bite
    c = min(1, t / 0.4); l = 0 if t < 0.4 else (1 - abs((t - 0.6) / 0.25)) if t < 0.85 else 0
    l = max(0, l); bite = 1 if 0.5 <= t < 0.7 else 0
    r.t("body", y=-0.3 * l, z=-0.1 * c * (1 - l) + 0.08 * l); r.r("body", x=6 * c * (1 - l) - 10 * l)
    r.r("head", x=15 * c * (1 - l) - 20 * l); r.r("jaw", x=-45 * c * (1 - bite))
    for leg in ("fl", "fr"): r.r("u" + leg, x=-50 * l + 20 * c * (1 - l)); r.r("l" + leg, x=30 * c * (1 - l))
    for leg in ("bl", "br"): r.r("u" + leg, x=25 * l - 10 * c); r.r("l" + leg, x=20 * c * (1 - l))
