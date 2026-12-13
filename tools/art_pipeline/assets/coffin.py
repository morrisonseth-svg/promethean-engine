import rig, bpy, math
SPEC = dict(directions=1, yaw_offset=-45, anims={"idle": dict(frames=1, fps=1, loop=True)})
def build():
    root = rig.empty("root")
    wood = rig.mat("coffwood", (0.13, 0.07, 0.04), rough=0.7, noise=0.45)
    brass = rig.mat("brass", (0.55, 0.4, 0.16), rough=0.35, metal=1.0)
    # classic hexagonal toe-pincher outline, extruded
    pts = [(-0.28, -1.0), (0.28, -1.0), (0.42, 0.35), (0.3, 1.0), (-0.3, 1.0), (-0.42, 0.35)]
    def slab(z0, h, inset, m):
        me = bpy.data.meshes.new("c"); bm_v = []
        s = 1 - inset
        v = [(x * s, y * (1 - inset * 0.3), z0) for x, y in pts] + [(x * s, y * (1 - inset * 0.3), z0 + h) for x, y in pts]
        n = len(pts); f = [list(range(n))[::-1], list(range(n, 2 * n))] + [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
        me.from_pydata(v, [], f); o = bpy.data.objects.new("c", me); bpy.context.scene.collection.objects.link(o)
        o.parent = root; o.data.materials.append(m); return o
    slab(0.0, 0.42, 0.0, wood); slab(0.42, 0.08, 0.06, rig.mat("lid", (0.1, 0.055, 0.03), rough=0.6, noise=0.4))
    # brass cross on lid and handles
    rig.part("cube", root, loc=(0, 0.25, 0.51), scale=(0.035, 0.42, 0.012), material=brass)
    rig.part("cube", root, loc=(0, 0.45, 0.51), scale=(0.18, 0.035, 0.012), material=brass)
    for y in (-0.5, 0.2):
        for sx in (-1, 1):
            rig.part("torus", root, loc=(sx * 0.42, y, 0.24), rot=(0, 90, 0), major_radius=0.06, minor_radius=0.012, material=brass)
    return rig.Rig(root, {})
def pose_idle(r, t): pass
