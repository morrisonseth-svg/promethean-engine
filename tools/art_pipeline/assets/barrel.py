import rig
SPEC = dict(directions=1, anims={"idle": dict(frames=1, fps=1, loop=True)})
def build():
    root = rig.empty("root")
    wood = rig.mat("oak", (0.22, 0.12, 0.06), rough=0.85, noise=0.5)
    iron = rig.mat("iron", (0.18, 0.17, 0.16), rough=0.45, metal=0.9)
    rig.part("cylinder", root, loc=(0, 0, 0.5), scale=(0.38, 0.38, 0.5), vertices=16, material=wood)
    rig.part("uv_sphere", root, loc=(0, 0, 0.5), scale=(0.43, 0.43, 0.42), segments=16, ring_count=10, material=wood)
    for z in (0.12, 0.38, 0.62, 0.88):
        rr = 0.41 if z in (0.38, 0.62) else 0.385
        rig.part("torus", root, loc=(0, 0, z), major_radius=rr, minor_radius=0.025, major_segments=24, material=iron)
    rig.part("cylinder", root, loc=(0, 0, 1.0), scale=(0.36, 0.36, 0.01), vertices=16, material=rig.mat("top", (0.15, 0.08, 0.04), noise=0.4))
    return rig.Rig(root, {})
def pose_idle(r, t): pass
