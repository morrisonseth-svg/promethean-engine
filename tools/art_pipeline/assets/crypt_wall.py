"""Ingolstadt crypt walls on a tile's back edges. Pivot = centre of the tile the wall stands on.
wall_nw/wall_ne: plain block walls on the back-left / back-right edge. niche_*: burial niche with skull and bones.
torch_*: wall with a burning sconce. corner_n: both back edges. pillar: free-standing column (centre)."""
import bpy, math, random, rig, _tiles as TL
NAMES = ["wall_nw", "wall_ne", "niche_nw", "niche_ne", "torch_nw", "torch_ne", "corner_n", "pillar", "low_sw", "low_se"]
SPEC = dict(directions=1, frame_wh=(128, 200), pivot=(64, 164), anims={n: dict(frames=1, fps=1, loop=False) for n in NAMES})
H = 2.8
def wall(c, side, seed, niche=False, torch=False, rows=7):
    T = TL.T; random.seed(seed)
    bw = T / 3
    for r in range(rows):
        off = (r % 2) * bw / 2
        for k in range(-1, 4):
            a = -T / 2 + k * bw + off; b = a + bw
            a, b = max(a, -T / 2), min(b, T / 2)
            if b - a < 0.05: continue
            mid = (a + b) / 2; z = r * H / rows + H / rows / 2
            if niche and 2 <= r <= 3 and abs(mid) < bw * 0.8: continue
            v = random.uniform(0.8, 1.1); mat = TL.stone("ws%d_%d_%d" % (seed, r, k), (0.13 * v, 0.12 * v, 0.105 * v), random.uniform(3, 6))
            size = (0.45, b - a - 0.04, H / rows - 0.04)
            loc = {"nw": (-T / 2 + 0.1, mid, z), "ne": (mid, T / 2 - 0.1, z), "sw": (mid, -T / 2 + 0.1, z), "se": (T / 2 - 0.1, mid, z)}[side]
            if side in ("ne", "sw"): size = (size[1], size[0], size[2])
            TL.box(c, loc, size, mat, 0.03)
    if niche:  # dark recess with a skull and bones
        dark = rig.mat("niche", (0.01, 0.01, 0.01), rough=1); bone = rig.mat("bone", (0.5, 0.46, 0.38), rough=0.6)
        p = (-T / 2 - 0.05, 0, 0.95) if side == "nw" else (0, T / 2 + 0.05, 0.95)
        TL.box(c, p, (0.3, 1.0, 0.8) if side == "nw" else (1.0, 0.3, 0.8), dark, 0)
        sk = (p[0] + 0.25, p[1], 0.72) if side == "nw" else (p[0], p[1] - 0.25, 0.72)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.12, location=sk); TL.put(bpy.context.active_object, c).data.materials.append(bone)
        for i in range(3):
            bpy.ops.mesh.primitive_cylinder_add(radius=0.025, depth=0.5, location=(sk[0] + 0.03 * i, sk[1] + 0.25 - 0.1 * i, 0.62), rotation=(0, 1.57, 0.4 * i))
            TL.put(bpy.context.active_object, c).data.materials.append(bone)
    if torch:
        iron = rig.mat("sconce", (0.08, 0.075, 0.07), rough=0.5, metal=0.9)
        fire = rig.mat("fire", (1, 0.5, 0.1), emit=((1.0, 0.55, 0.15), 30.0))
        p = (-T / 2 + 0.4, 0, 1.9) if side == "nw" else (0, T / 2 - 0.4, 1.9)
        bpy.ops.mesh.primitive_cone_add(radius1=0.06, radius2=0.13, depth=0.3, location=p); TL.put(bpy.context.active_object, c).data.materials.append(iron)
        bpy.ops.mesh.primitive_cone_add(radius1=0.11, radius2=0.0, depth=0.35, location=(p[0], p[1], p[2] + 0.3)); TL.put(bpy.context.active_object, c).data.materials.append(fire)
        l = bpy.data.lights.new("tl", "POINT"); l.energy = 120; l.color = (1, 0.6, 0.25)
        lo = bpy.data.objects.new("tl", l); lo.location = (p[0] + (0.4 if side == "nw" else 0), p[1] - (0.4 if side == "ne" else 0), p[2] + 0.4); c.objects.link(lo)
def build():
    for i, n in enumerate(NAMES):
        c = TL.group(n)
        if n == "pillar":
            mat = TL.stone("pil", (0.14, 0.13, 0.115))
            TL.box(c, (0, 0, 0.15), (0.9, 0.9, 0.3), mat); TL.box(c, (0, 0, H / 2), (0.6, 0.6, H), mat); TL.box(c, (0, 0, H - 0.1), (0.85, 0.85, 0.25), mat)
        elif n.startswith("low_"):  # cut-away front wall (Diablo-style), 2 courses high so actors stay visible
            wall(c, n[-2:], 70 + i, rows=7)
            for o in list(c.objects):
                if o.location.z > 2 * H / 7: bpy.data.objects.remove(o)
        elif n == "corner_n":
            wall(c, "nw", 50); wall(c, "ne", 51)
        else:
            wall(c, n[-2:], 10 + i, niche=n.startswith("niche"), torch=n.startswith("torch"))
    return rig.Rig(rig.empty("root"), {})
for _n in NAMES: globals()["pose_" + _n] = (lambda n: (lambda r, t: TL.show(n)))(_n)
