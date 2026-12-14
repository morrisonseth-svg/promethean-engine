"""Generic biome tile-set factory. A biome file calls make(globals(), biome, part) with part 'floor' or 'wall'.
Floors: 128x72, pivot (64,36). Walls/props: 128x200, pivot (64,164) = centre of the tile they stand on.
Edges: nw/ne = back walls (full height), sw/se = cut-away front walls (low)."""
import bpy, math, random, rig, _tiles as TL
from mathutils import Vector
T = TL.T; H = 2.8
EDGE = {"nw": lambda a, t: (-T / 2 + t, a), "ne": lambda a, t: (a, T / 2 - t), "sw": lambda a, t: (a, -T / 2 + t), "se": lambda a, t: (T / 2 - t, a)}
def at(side, a, z, inset=0.1): x, y = EDGE[side](a, inset); return (x, y, z)
def along(side, w, d, h): return (d, w, h) if side in ("nw", "se") else (w, d, h)

# ---------- materials ----------
def M(name, col, rough=0.85, noise=0.5, scale=5.0, metal=0.0, emit=None):
    if noise: m = TL.stone(name, col, scale); m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = rough
    else: m = rig.mat(name, col, rough=rough, metal=metal, emit=emit)
    if metal: m.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = metal
    return m
def cyl(c, loc, r, h, mat, rot=(0, 0, 0), v=12):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=v, location=loc, rotation=rot); o = bpy.context.active_object
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return TL.put(o, c)
def ball(c, loc, sc, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, location=loc); o = bpy.context.active_object; o.scale = sc
    o.data.materials.append(mat); bpy.ops.object.shade_smooth(); return TL.put(o, c)
def cone(c, loc, r1, r2, h, mat, rot=(0, 0, 0), v=8):
    bpy.ops.mesh.primitive_cone_add(radius1=r1, radius2=r2, depth=h, vertices=v, location=loc, rotation=rot); o = bpy.context.active_object
    o.data.materials.append(mat); return TL.put(o, c)
def light(c, loc, energy=80, col=(1, 0.6, 0.25)):
    l = bpy.data.lights.new("l", "POINT"); l.energy = energy; l.color = col; o = bpy.data.objects.new("l", l); o.location = loc; c.objects.link(o)

# ---------- floor styles ----------
def grid_floor(c, mats, g=3, gap=0.05, jitter=0.015, h=0.08, base=None):
    s = T / g
    if base: TL.box(c, (0, 0, -0.06), (T, T, 0.1), base, 0)
    for i in range(g):
        for j in range(g):
            TL.box(c, ((i - (g - 1) / 2) * s, (j - (g - 1) / 2) * s, random.uniform(-jitter, jitter)), (s - gap, s - gap, h), random.choice(mats), 0.02,
                   rot=(random.uniform(-.02, .02), random.uniform(-.02, .02), random.uniform(-.03, .03)))
def planks(c, mats, n=7, axis=0):
    s = T / n
    for i in range(n):
        L = T; off = 0
        for seg in range(2 if random.random() < 0.5 else 1):
            l = L if seg == 0 and random.random() < 0.5 else T / 2
            pos = (-T / 2 + off + l / 2)
            loc = ((i - (n - 1) / 2) * s, pos, 0) if axis == 0 else (pos, (i - (n - 1) / 2) * s, 0)
            size = (s - 0.03, l - 0.03, 0.08) if axis == 0 else (l - 0.03, s - 0.03, 0.08)
            TL.box(c, loc, size, random.choice(mats), 0.01); off += l
            if off >= T - 0.01: break
def ground(c, mat, bumps=None, n=0, base_h=0.06):
    TL.box(c, (0, 0, -base_h / 2), (T, T, base_h), mat, 0)
    for k in range(n):
        m, sc = bumps[k % len(bumps)]
        ball(c, (random.uniform(-T / 2.4, T / 2.4), random.uniform(-T / 2.4, T / 2.4), 0), (sc * random.uniform(.6, 1.4), sc * random.uniform(.6, 1.4), sc * 0.35), m)
def water(c, mat, edge=None, bank=None):
    TL.box(c, (0, 0, -0.18), (T, T, 0.04), mat, 0)
    if edge and bank:
        for k in range(10):
            a = random.uniform(-T / 2, T / 2); x, y, _ = at(edge, a, 0, random.uniform(0.1, 0.5))
            ball(c, (x, y, -0.1), (random.uniform(.2, .4),) * 2 + (0.15,), bank)
        x, y, _ = at(edge, 0, 0, 0.2); TL.box(c, (x, y, -0.08), along(edge, T, 0.4, 0.12), bank, 0.05)

# ---------- wall styles ----------
def block_wall(c, side, mats, rows=7, keep_rows=None, bw=T / 3, depth=0.45):
    for r in range(rows if keep_rows is None else keep_rows):
        off = (r % 2) * bw / 2
        for k in range(-1, 4):
            a, b = max(-T / 2 + k * bw + off, -T / 2), min(-T / 2 + (k + 1) * bw + off, T / 2)
            if b - a < 0.05: continue
            TL.box(c, at(side, (a + b) / 2, r * H / rows + H / rows / 2), along(side, b - a - 0.04, depth, H / rows - 0.04), random.choice(mats), 0.03)
def drystone(c, side, mats, height=1.4, n=40):
    for k in range(n):
        a = random.uniform(-T / 2 + 0.15, T / 2 - 0.15); z = random.uniform(0.15, height); s = random.uniform(0.18, 0.32)
        x, y, _ = at(side, a, 0, random.uniform(0.05, 0.3)); ball(c, (x, y, z), (s * 1.4, s, s * 0.7), random.choice(mats))
def timber(c, side, plaster, beam, low=False):
    h = H if not low else 0.8
    TL.box(c, at(side, 0, h / 2), along(side, T, 0.3, h), plaster, 0.01)
    for a in (-T / 2 + 0.1, 0, T / 2 - 0.1): TL.box(c, at(side, a, h / 2, 0.06), along(side, 0.16, 0.36, h), beam, 0.01)
    TL.box(c, at(side, 0, 0.1, 0.06), along(side, T, 0.36, 0.2), beam, 0.01)
    if not low:
        TL.box(c, at(side, 0, h - 0.1, 0.06), along(side, T, 0.36, 0.2), beam, 0.01); TL.box(c, at(side, 0, 1.4, 0.06), along(side, T, 0.36, 0.14), beam, 0.01)
        for a, sgn in ((-T / 4, 1), (T / 4, -1)):
            x, y, z = at(side, a, 0.75, 0.06); o = TL.box(c, (x, y, z), along(side, 0.12, 0.36, 1.35), beam, 0.01)
            o.rotation_euler = (sgn * 0.6, 0, 0) if side in ("nw", "se") else (0, sgn * 0.6, 0)
def trees(c, side, bark, leaf, n=4, low=False):
    for k in range(n):
        a = -T / 2 + (k + 0.5) * T / n + random.uniform(-.15, .15); x, y, _ = at(side, a, 0, random.uniform(0.1, 0.5))
        if low:
            ball(c, (x, y, 0.3), (random.uniform(.35, .5),) * 2 + (0.35,), leaf); continue
        r = random.uniform(0.16, 0.28); cyl(c, (x, y, H * 0.6), r, H * 1.2, bark, rot=(random.uniform(-.06, .06), random.uniform(-.06, .06), 0), v=10)
        cone(c, (x, y, 0.1), r * 1.8, r, 0.35, bark, v=10)
        for b in range(2):
            ball(c, (x + random.uniform(-.4, .4), y + random.uniform(-.4, .4), H * random.uniform(0.95, 1.25)), (random.uniform(.6, .9),) * 2 + (0.45,), leaf)
def planks_wall(c, side, wood, post, low=False):
    h = H if not low else 0.7; n = 6
    for k in range(n):
        a = -T / 2 + (k + 0.5) * T / n; TL.box(c, at(side, a, h / 2 + random.uniform(-.05, .05)), along(side, T / n - 0.03, 0.12, h), random.choice(wood), 0.01)
    for a in (-T / 2 + 0.1, T / 2 - 0.1): TL.box(c, at(side, a, h / 2, 0.16), along(side, 0.2, 0.2, h + 0.1), post, 0.01)

def door(c, side, frame, dark, wallfn):
    wallfn(c, side)
    for o in list(c.objects):  # cut a doorway in the middle
        p = o.location; a = p.y if side in ("nw", "se") else p.x
        if abs(a) < 0.55 and p.z < 2.2: bpy.data.objects.remove(o)
    for k in (-1, 1): TL.box(c, at(side, k * 0.62, 1.15, 0.12), along(side, 0.18, 0.5, 2.3), frame, 0.02)
    TL.box(c, at(side, 0, 2.3, 0.12), along(side, 1.45, 0.5, 0.18), frame, 0.02)
    TL.box(c, at(side, 0, 1.1, 0.02), along(side, 1.05, 0.1, 2.2), dark, 0)

def make(g, biome, part, floor_names, prop_names, defs):
    """defs() -> dict(floors={name: fn(c)}, props={name: fn(c)}, wall=fn(c, side), low=fn(c, side), door=(frame_mat, dark_mat))."""
    names = list(floor_names) if part == "floor" else ["wall_nw", "wall_ne", "low_sw", "low_se", "corner_n", "door_nw", "door_ne"] + list(prop_names)
    g["SPEC"] = dict(directions=1, frame_wh=(128, 72) if part == "floor" else (128, 200), pivot=(64, 36) if part == "floor" else (64, 164),
                     anims={n: dict(frames=1, fps=1, loop=False) for n in names})
    def build():
        D = defs()
        for n in names:
            c = TL.group(n); random.seed(sum(map(ord, biome + n)))
            if part == "floor": D["floors"][n](c)
            elif n.startswith("wall_"): D["wall"](c, n[-2:])
            elif n.startswith("low_"): D["low"](c, n[-2:])
            elif n == "corner_n": D["wall"](c, "nw"); D["wall"](c, "ne")
            elif n.startswith("door_"): door(c, n[-2:], D["door"][0], D["door"][1], D["wall"])
            else: D["props"][n](c)
        return rig.Rig(rig.empty("root"), {})
    g["build"] = build
    for n in names: g["pose_" + n] = (lambda n: (lambda r, t: TL.show(n)))(n)
