"""Ingolstadt crypt floor tiles, 128x64 diamond (one tile = 2.26 m). Variants: plain, worn, cracked, drain grate, blood."""
import bpy, random, rig, _tiles as TL
NAMES = ["floor_a", "floor_b", "floor_cracked", "floor_grate", "floor_blood"]
SPEC = dict(directions=1, frame_wh=(128, 72), pivot=(64, 36), anims={n: dict(frames=1, fps=1, loop=False) for n in NAMES})
def build():
    T = TL.T; mortar = rig.mat("mortar", (0.02, 0.018, 0.016), rough=1)
    iron = rig.mat("grate", (0.08, 0.075, 0.07), rough=0.5, metal=0.9)
    blood = rig.mat("blood", (0.12, 0.01, 0.008), rough=0.15)
    for vi, n in enumerate(NAMES):
        c = TL.group(n); random.seed(vi + 3)
        TL.box(c, (0, 0, -0.06), (T, T, 0.1), mortar, 0)
        g = 3; s = T / g
        for i in range(g):
            for j in range(g):
                if n == "floor_grate" and i == 1 and j == 1: continue
                v = random.uniform(0.85, 1.1)
                col = (0.13 * v, 0.12 * v, 0.105 * v) if n != "floor_b" else (0.11 * v, 0.11 * v, 0.11 * v)
                h = random.uniform(-0.015, 0.015)
                TL.box(c, ((i - 1) * s, (j - 1) * s, h), (s - 0.05, s - 0.05, 0.08), TL.stone("st%d%d%d" % (vi, i, j), col, random.uniform(3, 6)), 0.025,
                       rot=(random.uniform(-.02, .02), random.uniform(-.02, .02), random.uniform(-.03, .03)))
        if n == "floor_cracked":
            for k in range(5):
                TL.box(c, (random.uniform(-0.6, 0.6), random.uniform(-0.6, 0.6), 0.045), (0.02, random.uniform(0.3, 0.7), 0.01), mortar, 0, rot=(0, 0, random.uniform(0, 3.1)))
        if n == "floor_grate":
            TL.box(c, (0, 0, -0.02), (s - 0.05, s - 0.05, 0.02), mortar, 0)
            for k in range(6): TL.box(c, (0, (k - 2.5) * s / 6.5, 0.02), (s - 0.1, 0.035, 0.04), iron, 0.005)
        if n == "floor_blood":
            bpy.ops.mesh.primitive_cylinder_add(radius=0.45, depth=0.01, vertices=24, location=(0.2, -0.1, 0.045))
            o = bpy.context.active_object; o.scale = (1.3, 0.8, 1); o.data.materials.append(blood); TL.put(o, c)
            for k in range(6):
                bpy.ops.mesh.primitive_cylinder_add(radius=random.uniform(.04, .12), depth=0.01, vertices=12, location=(random.uniform(-.7, .8), random.uniform(-.7, .6), 0.045))
                TL.put(bpy.context.active_object, c).data.materials.append(blood)
    return rig.Rig(rig.empty("root"), {})
for _n in NAMES: globals()["pose_" + _n] = (lambda n: (lambda r, t: TL.show(n)))(_n)
