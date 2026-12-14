"""Room kit: procedural PBR materials, geometry helpers and the Room builder used by room templates.
Imported by pipeline/room_render.py AFTER the scene reset (materials are created at import)."""
import bpy, bmesh, math, random
from mathutils import Vector, Euler
sc = bpy.context.scene; col = sc.collection
# ---- materials ----
def M(name, c1, c2=None, rough=0.75, bump=0.4, scale=4.0, metal=0.0, emit=None, grime=0.5, edge=0.0, vor=False, alpha=None, trans=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; L = nt.links.new
    b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = scale; nz.inputs["Detail"].default_value = 8; nz.inputs["Roughness"].default_value = 0.6
    L(tc.outputs["Object"], nz.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].color = (*(c2 or [x * 0.45 for x in c1]), 1); ramp.color_ramp.elements[1].color = (*c1, 1)
    L(nz.outputs["Fac"], ramp.inputs["Fac"]); col_out = ramp.outputs["Color"]
    if grime:  # cavity grime via AO, edge wear via pointiness
        ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.25
        mx = N.new("ShaderNodeMix"); mx.data_type = "RGBA"; mx.blend_type = "MULTIPLY"
        L(col_out, mx.inputs[6]); L(ao.outputs["AO"], mx.inputs[7]); mx.inputs[0].default_value = grime; col_out = mx.outputs[2]
    if edge:
        g = N.new("ShaderNodeNewGeometry"); r2 = N.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position = 0.52; r2.color_ramp.elements[1].position = 0.6
        L(g.outputs["Pointiness"], r2.inputs["Fac"]); mx2 = N.new("ShaderNodeMix"); mx2.data_type = "RGBA"; mx2.blend_type = "SCREEN"
        L(r2.outputs["Color"], mx2.inputs[0]); L(col_out, mx2.inputs[6]); mx2.inputs[7].default_value = (edge, edge * 0.9, edge * 0.75, 1); col_out = mx2.outputs[2]
    L(col_out, b.inputs["Base Color"])
    if bump:
        src = nz.outputs["Fac"]
        if vor:
            v = N.new("ShaderNodeTexVoronoi"); v.inputs["Scale"].default_value = scale * 3; L(tc.outputs["Object"], v.inputs["Vector"])
            mth = N.new("ShaderNodeMath"); mth.operation = "ADD"; L(nz.outputs["Fac"], mth.inputs[0]); L(v.outputs["Distance"], mth.inputs[1]); src = mth.outputs[0]
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = bump; bp.inputs["Distance"].default_value = 0.03
        L(src, bp.inputs["Height"]); L(bp.outputs["Normal"], b.inputs["Normal"])
    if emit: b.inputs["Emission Color"].default_value = (*emit[0], 1); b.inputs["Emission Strength"].default_value = emit[1]
    if trans: b.inputs["Transmission Weight"].default_value = trans; b.inputs["IOR"].default_value = 1.45
    return m
stone = M("stone", (0.2, 0.175, 0.15), (0.06, 0.055, 0.05), bump=1.0, scale=3, vor=True, edge=0.18)
stone2 = M("stone2", (0.16, 0.155, 0.165), (0.05, 0.05, 0.055), bump=1.0, scale=3, vor=True, edge=0.15)
flag = M("flag", (0.15, 0.135, 0.12), (0.045, 0.04, 0.035), bump=0.9, scale=2.5, vor=True, edge=0.12)
mortar = M("mortar", (0.06, 0.055, 0.05), bump=0.8, scale=12, grime=0.8)
moss = M("moss", (0.09, 0.13, 0.04), (0.03, 0.05, 0.02), bump=1.0, scale=20)
wood = M("wood", (0.22, 0.12, 0.06), (0.08, 0.04, 0.02), bump=0.3, scale=14, edge=0.1)
oak = M("oak", (0.12, 0.07, 0.04), (0.05, 0.03, 0.02), bump=0.3, scale=18, edge=0.08)
brass = M("brass", (0.75, 0.52, 0.22), (0.3, 0.18, 0.06), rough=0.3, metal=1, bump=0.15, scale=8, grime=0.7)
copper = M("copper", (0.75, 0.35, 0.18), (0.2, 0.35, 0.28), rough=0.35, metal=1, bump=0.1, scale=6, grime=0.6)
iron = M("iron", (0.12, 0.11, 0.1), (0.05, 0.035, 0.025), rough=0.5, metal=0.9, bump=0.3, scale=10, edge=0.2)
bone = M("bone", (0.62, 0.56, 0.44), (0.3, 0.25, 0.17), rough=0.6, bump=0.3, scale=9)
linen = M("linen", (0.42, 0.38, 0.32), (0.3, 0.26, 0.2), rough=0.95, bump=0.2, scale=6)
blood = M("blood", (0.12, 0.01, 0.01), rough=0.15, bump=0.05, grime=0)
wax = M("wax", (0.75, 0.68, 0.5), rough=0.4, bump=0.1, grime=0.2)
paper = M("paper", (0.4, 0.33, 0.22), (0.35, 0.28, 0.18), rough=0.9, bump=0.1, scale=5)
leather = M("leather", (0.25, 0.08, 0.05), (0.1, 0.04, 0.03), rough=0.6, bump=0.3, scale=10, edge=0.15)
fire = M("fire", (1, 0.6, 0.2), emit=((1.0, 0.55, 0.18), 30), grime=0, bump=0)
arc = M("arc", (0.6, 0.8, 1), emit=((0.5, 0.75, 1.0), 60), grime=0, bump=0)
potions = [M("pot%d" % i, c, rough=0.05, bump=0, grime=0, emit=(c, s), trans=0.6) for i, (c, s) in
           enumerate([((0.2, 1.0, 0.45), 6), ((0.25, 0.7, 1.0), 6), ((1.0, 0.3, 0.7), 5), ((1.0, 0.75, 0.2), 6), ((0.6, 0.35, 1.0), 5)])]
glass = M("glass", (0.6, 0.7, 0.65), rough=0.02, bump=0, grime=0, trans=1.0)

# ---- geometry helpers ----
def obj(name, me, mat, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0, smooth=False):
    o = bpy.data.objects.new(name, me); col.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.data.materials.append(mat)
    if bevel: bv = o.modifiers.new("b", "BEVEL"); bv.width = bevel; bv.segments = 2
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o
def cube(loc, size, mat, rot=(0, 0, 0), bevel=0.02):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    me = bpy.data.meshes.new("c"); bm.to_mesh(me); bm.free(); return obj("box", me, mat, loc, rot, bevel)
def cyl(loc, r, h, mat, rot=(0, 0, 0), v=16, r2=None, bevel=0.0):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=v, radius1=r, radius2=r if r2 is None else r2, depth=h)
    me = bpy.data.meshes.new("cy"); bm.to_mesh(me); bm.free(); return obj("cyl", me, mat, loc, rot, bevel, smooth=True)
def ball(loc, s, mat, sub=2):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=1.0); bmesh.ops.scale(bm, vec=Vector(s), verts=bm.verts)
    me = bpy.data.meshes.new("b"); bm.to_mesh(me); bm.free(); return obj("ball", me, mat, loc, smooth=True)
def plight(loc, e, c=(1, 0.6, 0.3), r=0.05):
    l = bpy.data.lights.new("pl", "POINT"); l.energy = e; l.color = c; l.shadow_soft_size = r
    o = bpy.data.objects.new("pl", l); col.objects.link(o); o.location = loc; return o
def cable(pts, r, mat):
    cu = bpy.data.curves.new("cab", "CURVE"); cu.dimensions = "3D"; cu.bevel_depth = r; cu.bevel_resolution = 3
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts) - 1)
    for p, c in zip(sp.bezier_points, pts): p.co = c; p.handle_left_type = p.handle_right_type = "AUTO"
    o = bpy.data.objects.new("cab", cu); col.objects.link(o); o.data.materials.append(mat); return o
def batch(name, mat, boxes, bevel=0.015):
    """Many jittered boxes in one mesh: boxes = [(center, size, rotZ, tilt)]."""
    bm = bmesh.new()
    for c, s, rz, tl in boxes:
        g = bmesh.ops.create_cube(bm, size=1.0)["verts"]; bmesh.ops.scale(bm, vec=Vector(s), verts=g)
        bmesh.ops.rotate(bm, verts=g, cent=(0, 0, 0), matrix=Euler((tl[0], tl[1], rz)).to_matrix()); bmesh.ops.translate(bm, vec=Vector(c), verts=g)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name, me, mat, bevel=bevel)

void = M("void", (0, 0, 0), grime=0, bump=0)
dark = M("dark", (0.01, 0.01, 0.01), grime=0, bump=0)
def torus(loc, R_, r, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=R_, minor_radius=r, rotation=rot); o = bpy.context.active_object; o.data.materials.append(mat); return o

class Room:
    """Collects what room_render.py needs: size, walls, pieces (y-sorted props), foreground, doors, lights, tags."""
    def __init__(self, sx, sy, wall_h=4.6, tags=(), seed=1):
        self.sx, self.sy, self.wh = sx, sy, wall_h; self.hx, self.hy = sx / 2, sy / 2
        self.tags = list(tags); self.pieces = {}; self.fore = []; self.doors = []; self.lights = []; self.blockers = []
        self.prop_slots = []; self.hazards = []; self.ambient = (0.08, 0.08, 0.11); random.seed(seed)
    def _new(self, before): return [o for o in bpy.data.objects if o.name not in before]
    def piece(self, name, fn, closed_for=None):
        """Free-standing prop: rendered separately, y-sorted with actors, collides by footprint."""
        before = {o.name for o in bpy.data.objects}; fn(); objs = self._new(before)
        self.pieces[name] = dict(objs=objs, closed_for=closed_for); return objs
    def foreground(self, fn):
        before = {o.name for o in bpy.data.objects}; fn(); self.fore += self._new(before)
    def light(self, loc, energy, color=(1, 0.6, 0.3), radius=0.1, flicker=True, size_m=6.0):
        o = plight(loc, energy, color, radius); self.lights.append(dict(obj=o, color=color, energy=energy, flicker=flicker, radius_m=size_m)); return o
    def door(self, side, t=0.5, width=2.0):
        """Door slot on a wall side: nw (x=-hx), ne (y=+hy), sw (y=-hy), se (x=+hx); t = 0..1 along the wall."""
        self.doors.append(dict(side=side, t=t, width=width))

    # --- standard shell: flagstone floor, block walls (back full, front low and broken), corner pillars, door arches ---
    def shell(self, floor_mats, wall_mats, flag_size=0.82, missing=0.04, moss_n=60, rubble_n=100, wall_fn=None):
        hx, hy = self.hx, self.hy
        cube((0, 0, -0.1), (self.sx, self.sy, 0.2), mortar, bevel=0)
        groups = [[] for _ in floor_mats]; s = flag_size
        for i in range(-int(hx / s) - 1, int(hx / s) + 2):
            for j in range(-int(hy / s) - 1, int(hy / s) + 2):
                cx, cy = i * s, j * s
                if abs(cx) > hx - s / 2 + 0.05 or abs(cy) > hy - s / 2 + 0.05 or random.random() < missing: continue
                w = s - random.uniform(0.04, 0.09); h = random.uniform(0.05, 0.11)
                random.choice(groups).append(((cx + random.uniform(-.02, .02), cy + random.uniform(-.02, .02), h / 2 - random.uniform(0, 0.04)),
                                              (w, w * random.uniform(0.9, 1), h), random.uniform(-.03, .03), (random.uniform(-.02, .02), random.uniform(-.02, .02))))
        for g, m in zip(groups, floor_mats):
            if g: batch("floor", m, g)
        for k in range(moss_n):
            a = random.uniform(-1, 1); p = (-hx + random.uniform(0.1, 1.2), a * hy, 0.06) if k % 2 else (a * hx, hy - random.uniform(0.1, 1.2), 0.06)
            ball(p, (random.uniform(0.1, 0.35), random.uniform(0.1, 0.35), 0.04), moss, 1)
        for k in range(rubble_n): ball((random.uniform(-hx, hx), random.uniform(-hy, hy), 0.08), [random.uniform(0.03, 0.09)] * 3, random.choice(wall_mats), 1)
        (wall_fn or self.block_wall)("nw", self.wh, wall_mats); (wall_fn or self.block_wall)("ne", self.wh, wall_mats)
        self.foreground(lambda: ((wall_fn or self.block_wall)("sw", 1.0, wall_mats, broken=True), (wall_fn or self.block_wall)("se", 1.0, wall_mats, broken=True),
                                 [self.pillar(x, y, 1.4, wall_mats) for x, y in ((hx, -hy), (-hx, -hy), (hx, hy))]))
        self.pillar(-hx, hy, self.wh + 0.4, wall_mats)
        for d in self.doors: self.door_arch(d, wall_mats)
    def _wall_frame(self, side):
        hx, hy = self.hx, self.hy
        return {"nw": ("x", -hx - 0.3, hy), "ne": ("y", hy + 0.3, hx), "sw": ("y", -hy - 0.3, hx), "se": ("x", hx + 0.3, hy)}[side]
    def _gaps(self, side):
        axis, pos, half = self._wall_frame(side)
        return [(-half + d["t"] * 2 * half - d["width"] / 2, -half + d["t"] * 2 * half + d["width"] / 2) for d in self.doors if d["side"] == side]
    def block_wall(self, side, height, mats, broken=False):
        axis, pos, half = self._wall_frame(side); gaps = self._gaps(side); bx = []; bh = 0.34
        for row in range(int(height / bh)):
            t = -half - 0.4 + 0.35 * (row % 2)
            while t < half + 0.4:
                w = random.uniform(0.55, 0.85); d = random.uniform(0.5, 0.58); mid = t + w / 2
                top = height if not broken else height * (0.45 + 0.55 * abs(math.sin(t * 0.7)))
                in_gap = any(a - 0.1 < mid < b + 0.1 for a, b in gaps) and row * bh < 2.8
                if row * bh < top and not in_gap:
                    cz = row * bh + bh / 2; j = random.uniform(-0.03, 0.03)
                    c = (pos + j, mid, cz) if axis == "x" else (mid, pos + j, cz)
                    sz = (d, w - 0.03, bh - 0.03) if axis == "x" else (w - 0.03, d, bh - 0.03)
                    bx.append((c, sz, random.uniform(-.02, .02), (random.uniform(-.02, .02), 0)))
                t += w
        batch("wall", random.choice(mats), bx)
        for a, b in [(-half - 0.3, half + 0.3)] if not gaps else self._spans(-half - 0.3, half + 0.3, gaps):
            c, L = (a + b) / 2, b - a
            cube((pos, c, height / 2 - 0.1) if axis == "x" else (c, pos, height / 2 - 0.1), (0.3, L, height - 0.2) if axis == "x" else (L, 0.3, height - 0.2), mortar, bevel=0)
    def _spans(self, a, b, gaps):
        out = []; cur = a
        for g0, g1 in sorted(gaps): out.append((cur, g0)); cur = g1
        out.append((cur, b)); return [(x, y) for x, y in out if y - x > 0.05]
    def wpos(self, side, t, inset=0.0, z=0.0):
        axis, pos, half = self._wall_frame(side); u = -half + t * 2 * half
        p = pos - 0.3 * (1 if pos > 0 else -1) + (-inset if pos > 0 else inset)
        return Vector((p, u, z)) if axis == "x" else Vector((u, p, z))
    def door_arch(self, d, mats):
        side = d["side"]; axis, pos, half = self._wall_frame(side); back = side in ("nw", "ne")
        if not back: return  # front doors are plain gaps in the low wall
        c = self.wpos(side, d["t"]); w = d["width"]
        for s in (-1, 1):
            o = c + (Vector((0, s * (w / 2 + 0.25), 1.5)) if axis == "x" else Vector((s * (w / 2 + 0.25), 0, 1.5)))
            cube(o, (0.7, 0.5, 3.0) if axis == "x" else (0.5, 0.7, 3.0), mats[0], bevel=0.05)
        cube(c + Vector((0, 0, 3.15)), (0.8, w + 1.0, 0.45) if axis == "x" else (w + 1.0, 0.8, 0.45), mats[-1], bevel=0.05)
        cube(c + Vector((-0.5 if axis == "x" else 0, 0.5 if axis == "y" else 0, 1.4)), (0.6, w, 2.8) if axis == "x" else (w, 0.6, 2.8), dark, bevel=0)
    def pillar(self, x, y, h, mats):
        cube((x, y, h / 2), (0.9, 0.9, h), mats[0], bevel=0.05); cube((x, y, 0.15), (1.15, 1.15, 0.3), mats[-1], bevel=0.04)
        if h > 2: cube((x, y, h - 0.15), (1.15, 1.15, 0.3), mats[-1], bevel=0.04)
    def closed_doors(self, mats):
        """A 'closed' piece per door slot: iron portcullis on back walls, rubble heap on front walls."""
        for i, d in enumerate(self.doors):
            c = self.wpos(d["side"], d["t"]); axis = self._wall_frame(d["side"])[0]; w = d["width"]
            def fn(c=c, axis=axis, w=w, back=d["side"] in ("nw", "ne")):
                if back:
                    for k in range(7):
                        u = -w / 2 + w * k / 6
                        cyl(c + (Vector((0.05, u, 1.4)) if axis == "x" else Vector((u, -0.05, 1.4))), 0.04, 2.8, iron, v=8)
                    for z in (0.6, 1.6, 2.5): cube(c + Vector((0.05 if axis == "x" else 0, 0 if axis == "x" else -0.05, z)), (0.06, w, 0.06) if axis == "x" else (w, 0.06, 0.06), iron, bevel=0)
                else:
                    for k in range(26):
                        u = random.uniform(-w / 2, w / 2)
                        ball(c + (Vector((random.uniform(-.5, .2), u, random.uniform(0, .6))) if axis == "x" else Vector((u, random.uniform(-.2, .5), random.uniform(0, .6)))),
                             [random.uniform(.15, .35)] * 3, random.choice(mats), 1)
            self.piece("door%d_closed" % i, fn, closed_for=i)

# ---- crypt / laboratory dressing kit (Act 1) ----
def shelf_alcove(R, side, t, z0=1.1, rows=3, width=2.2, glow=(0.4, 1.0, 0.6)):
    c = R.wpos(side, t); axis = R._wall_frame(side)[0]; inward = Vector((1, 0, 0)) if side == "nw" else Vector((0, -1, 0))
    along = Vector((0, 1, 0)) if axis == "x" else Vector((1, 0, 0))
    def at(u, d, z): return c + along * u + inward * d + Vector((0, 0, z))
    cube(at(0, -0.05, z0 + 1.1), (0.6, width, 2.6) if axis == "x" else (width, 0.6, 2.6), mortar, bevel=0)
    for r_ in range(rows):
        z = z0 + 0.8 * r_
        cube(at(0, 0.15, z), (0.55, width - 0.1, 0.07) if axis == "x" else (width - 0.1, 0.55, 0.07), oak, bevel=0.01)
        u = -width / 2 + 0.15
        while u < width / 2 - 0.15:
            k = random.random()
            if k < 0.45:
                r = random.uniform(0.07, 0.13); h = random.uniform(0.18, 0.38)
                cyl(at(u, 0.2, z + h / 2 + 0.04), r, h, glass, v=12); cyl(at(u, 0.2, z + h * 0.4 + 0.04), r * 0.9, h * 0.75, random.choice(potions), v=12)
                cyl(at(u, 0.2, z + h + 0.07), r * 0.5, 0.06, oak, v=8); u += 2 * r + 0.05
            elif k < 0.65: ball(at(u + 0.1, 0.2, z + 0.16), (0.11, 0.13, 0.12), bone); u += 0.27
            else:
                n = random.randint(3, 6)
                for b in range(n):
                    sz = (0.3, 0.05, random.uniform(0.22, 0.3)) if axis == "x" else (0.05, 0.3, random.uniform(0.22, 0.3))
                    cube(at(u + b * 0.06, 0.2, z + 0.15), sz, random.choice([leather, oak, wood]), rot=(random.uniform(-.1, .1), 0, 0), bevel=0.005)
                u += n * 0.06 + 0.06
    R.light(at(0, 0.9, z0 + 1.3), 25, glow, 0.3, flicker=False)
def candles(R, cx, cy, cz=0.0, n=7, energy=60):
    for k in range(n):
        x, y = cx + random.uniform(-0.3, 0.3), cy + random.uniform(-0.3, 0.3); h = random.uniform(0.1, 0.45)
        cyl((x, y, cz + h / 2), random.uniform(0.035, 0.06), h, wax, v=10); ball((x, y, cz + h + 0.05), (0.022, 0.022, 0.05), fire, 1)
        ball((x, y, cz + 0.01), (0.09, 0.09, 0.015), wax, 1)
    R.light((cx, cy, cz + 0.8), energy, (1.0, 0.55, 0.22), 0.15)
def slab(R, x, y, rot=0.0):
    def fn():
        cube((x, y, 0.45), (1.3, 2.6, 0.9), stone, bevel=0.06); cube((x, y, 0.95), (1.5, 2.8, 0.12), stone2, bevel=0.03)
        ball((x, y, 1.15), (0.45, 1.15, 0.18), linen, 3); ball((x, y - 1.0, 1.2), (0.2, 0.18, 0.15), linen, 2)
        for k in range(4): cube((x, y - 0.9 + 0.6 * k, 1.12), (1.55, 0.08, 0.05), leather, bevel=0.01)
    R.piece("slab", fn)
    for p in [(x - 0.4, y + 1.0, 1.02), (x + 0.3, y - 0.7, 1.02), (x - 0.1, y + 1.4, 0.0)]: cyl(p, random.uniform(0.15, 0.4), 0.005, blood, v=20)
def coil(R, name, cx, cy):
    def fn():
        cyl((cx, cy, 0.3), 0.45, 0.6, oak, v=8, bevel=0.02); cyl((cx, cy, 1.4), 0.22, 1.6, copper, v=24)
        for z in range(14): cyl((cx, cy, 0.7 + z * 0.11), 0.235, 0.03, brass, v=24)
        ball((cx, cy, 2.5), (0.38, 0.38, 0.18), brass, 3); cyl((cx, cy, 2.25), 0.04, 0.4, iron, v=8)
    R.piece(name, fn); R.light((cx, cy, 2.8), 120, (0.5, 0.75, 1.0), 0.2, flicker=True)
def arc_between(a, b, z=2.6):
    pts = [Vector((a[0] + (b[0] - a[0]) * k / 4 + random.uniform(-.2, .2), a[1] + (b[1] - a[1]) * k / 4 + random.uniform(-.2, .2), z + (0.6 * math.sin(k * 1.6) if 0 < k < 4 else 0))) for k in range(5)]
    cable(pts, 0.018, arc); cable([p + Vector((0, 0, random.uniform(-.15, .15))) for p in pts], 0.008, arc)
def floor_cables(src, dst, n=4):
    for k in range(n):
        a = Vector((src[0] + random.uniform(-.4, .4), src[1] + random.uniform(-.4, .4), 0.2))
        cable([a, a.lerp(Vector((dst[0], dst[1], 0.07)), 0.4) + Vector((random.uniform(-.5, .5), random.uniform(-.5, .5), -0.13)), Vector((dst[0] + random.uniform(-.4, .4), dst[1] + random.uniform(-.4, .4), 0.07))], 0.035, random.choice([leather, iron]))
def battery(R, x, y):
    def fn():
        cube((x, y, 0.5), (1.2, 2.0, 0.08), oak, bevel=0.01)
        for dx in (-0.45, 0.45):
            for dy in (-0.8, 0.8): cube((x + dx, y + dy, 0.25), (0.08, 0.08, 0.5), oak, bevel=0.005)
        for i in range(2):
            for j in range(4):
                p = (x - 0.25 + 0.5 * i, y - 0.75 + 0.5 * j, 0.75); cyl(p, 0.16, 0.42, glass, v=16); cyl((p[0], p[1], 0.62), 0.14, 0.2, potions[(i + j) % 5], v=16)
                cyl((p[0], p[1], 1.0), 0.03, 0.2, copper, v=8)
    R.piece("battery", fn); R.light((x, y, 1.4), 30, (0.4, 0.8, 1.0), 0.3, flicker=False)
def sarcophagus(R, name, x, y, rot=0.0, open_=True):
    def fn():
        objs = [cube((x, y, 0.5), (1.3, 2.6, 1.0), stone2, bevel=0.06)]
        for k in range(5): cube((x, y - 1.1 + k * 0.5, 0.5), (1.32, 0.1, 0.1), stone, bevel=0.02)
        if open_:
            cube((x, y, 0.95), (1.0, 2.3, 0.2), dark, bevel=0); cube((x + 0.8, y - 0.4, 0.65), (1.4, 2.7, 0.22), stone, rot=(0.15, 0.35, 0.4), bevel=0.05)
        else:
            cube((x, y, 1.1), (1.45, 2.75, 0.22), stone, bevel=0.05); ball((x, y + 0.6, 1.3), (0.25, 0.3, 0.12), stone2, 2)
    R.piece(name, fn)
def bones(n, x, y, spread=0.6):
    for k in range(n): cyl((x + random.uniform(-spread, spread), y + random.uniform(-spread, spread), 0.08), 0.04, random.uniform(0.3, 0.55), bone, rot=(1.57, 0, random.uniform(0, 3)), v=8)
    ball((x, y, 0.15), (0.13, 0.15, 0.13), bone)
def barrels(R, name, x, y):
    def fn():
        for dx, dy in ((0, 0), (0.75, -0.2), (0.3, 0.6)):
            cyl((x + dx, y + dy, 0.5), 0.38, 1.0, wood, v=20, bevel=0.01)
            for z in (0.15, 0.85): cyl((x + dx, y + dy, z), 0.39, 0.05, iron, v=20)
    R.piece(name, fn)
def desk(R, name, x, y):
    def fn():
        cube((x, y, 0.8), (2.2, 0.9, 0.08), oak, bevel=0.01)
        for s in (-1, 1): cube((x + s * 1.0, y, 0.4), (0.08, 0.8, 0.8), oak, bevel=0.005)
        for k in range(5): cube((x - 0.6 + 0.25 * k, y + random.uniform(-.2, .2), 0.86), (0.2, 0.28, 0.003), paper, rot=(0, 0, random.uniform(0, 3)), bevel=0)
        for k in range(4): cube((x + 0.8, y - 0.1, 0.88 + 0.07 * k), (0.4, 0.3, 0.06), random.choice([leather, oak]), rot=(0, 0, random.uniform(-.3, .3)), bevel=0.005)
        cyl((x + 0.4, y + 0.2, 0.9), 0.06, 0.12, glass); candles(R, x - 0.7, y, 0.84, 3, 30)
    R.piece(name, fn)
def chandelier(R, x, y, z=3.4):
    torus((x, y, z), 0.9, 0.04, iron); cable([Vector((x, y, z)), Vector((x, y, z + 3))], 0.02, iron)
    for k in range(8):
        a = k * math.pi / 4; p = (x + 0.9 * math.cos(a), y + 0.9 * math.sin(a))
        cyl((p[0], p[1], z + 0.1), 0.04, 0.18, wax, v=8); ball((p[0], p[1], z + 0.25), (0.02, 0.02, 0.05), fire, 1)
    R.light((x, y, z - 0.1), 260, (1.0, 0.6, 0.28), 0.6)
def chains(R, side, t, n=3):
    for k in range(n):
        a = R.wpos(side, t + 0.04 * k, inset=0.1, z=3.4); d = Vector((0, 0.12, 0)) if side == "nw" else Vector((0.12, 0, 0))
        cable([a + d * i + Vector((0, 0, -0.3 * i - 0.04 * i * i)) for i in range(6)], 0.025, iron)
def chart(R, side, t, z=2.6):
    c = R.wpos(side, t, inset=0.05, z=z); axis = R._wall_frame(side)[0]
    cube(c, (0.02, 1.4, 1.8) if axis == "x" else (1.4, 0.02, 1.8), paper, bevel=0)
    cube(c + Vector((0, 0, 0.95)), (0.06, 1.6, 0.08) if axis == "x" else (1.6, 0.06, 0.08), oak, bevel=0.005)
    for k in range(6):  # sketched anatomy marks
        cube(c + (Vector((0.012, random.uniform(-.5, .5), random.uniform(-.7, .7))) if axis == "x" else Vector((random.uniform(-.5, .5), -0.012, random.uniform(-.7, .7)))),
             (0.005, random.uniform(.1, .4), 0.015) if axis == "x" else (random.uniform(.1, .4), 0.005, 0.015), blood, rot=(random.uniform(-.6, .6), 0, 0) if axis == "x" else (0, random.uniform(-.6, .6), 0), bevel=0)
def window_shaft(R, side, t, energy=4500):
    c = R.wpos(side, t, z=3.6); axis = R._wall_frame(side)[0]
    cube(c + (Vector((-0.25, 0, 0)) if axis == "x" else Vector((0, 0.25, 0))), (0.5, 1.6, 1.0) if axis == "x" else (1.6, 0.5, 1.0), void, bevel=0)
    for k in range(5): cyl(c + (Vector((0.1, -0.6 + 0.3 * k, 0)) if axis == "x" else Vector((-0.6 + 0.3 * k, -0.1, 0))), 0.03, 1.0, iron, v=8)
    sp = bpy.data.lights.new("moon", "SPOT"); sp.energy = energy; sp.color = (0.55, 0.7, 1.0); sp.spot_size = math.radians(22); sp.shadow_soft_size = 0.2
    so = bpy.data.objects.new("moon", sp); col.objects.link(so); out = Vector((-3.5, 0, 3.4)) if axis == "x" else Vector((0, 3.5, 3.4))
    so.location = c + out; tgt = c + Vector((4.5, 0, -3.6)) if axis == "x" else c + Vector((0, -4.5, -3.6))
    so.rotation_euler = (tgt - so.location).to_track_quat("-Z", "Y").to_euler()
def scatter_paper(R, n=14):
    for k in range(n): cube((random.uniform(-R.hx + 1, R.hx - 1), random.uniform(-R.hy + 1, R.hy - 1), 0.13), (0.22, 0.3, 0.003), paper, rot=(0, 0, random.uniform(0, 3)), bevel=0)
def free_pillar(R, name, x, y, h=None, mats=None):
    h = h or R.wh; mats = mats or [stone, stone2]
    def fn():
        cube((x, y, h / 2), (0.8, 0.8, h), mats[0], bevel=0.05); cube((x, y, 0.15), (1.1, 1.1, 0.3), mats[1], bevel=0.04)
        cube((x, y, h - 0.4), (1.1, 1.1, 0.3), mats[1], bevel=0.04)
        for k in range(random.randint(0, 3)): ball((x + random.uniform(-.4, .4), y - 0.42, random.uniform(0.3, h - 0.5)), (0.12, 0.05, 0.2), moss, 1)
    R.piece(name, fn)
def skull_pile(R, name, x, y, n=18):
    def fn():
        for k in range(n):
            lvl = k // 7; ball((x + random.uniform(-.45, .45) * (1 - lvl * .3), y + random.uniform(-.45, .45) * (1 - lvl * .3), 0.12 + 0.2 * lvl), (0.11, 0.13, 0.12), bone)
        bones(5, x, y, 0.5)
    R.piece(name, fn)
def bone_wall(R, side, t0, t1, z0=0.3, z1=3.2):
    """Ossuary decor: skulls and long bones stacked in the wall face."""
    axis = R._wall_frame(side)[0]
    for k in range(int((t1 - t0) * 2 * (R.hy if axis == "x" else R.hx) / 0.26)):
        t = t0 + (t1 - t0) * k / max(1, int((t1 - t0) * 2 * (R.hy if axis == "x" else R.hx) / 0.26))
        for z in [z0 + 0.3 * i for i in range(int((z1 - z0) / 0.3))]:
            p = R.wpos(side, t, inset=0.08, z=z)
            if (int(z * 10) // 3) % 3 == 0: ball(p, (0.12, 0.12, 0.13), bone, 1)
            else: cyl(p, 0.045, 0.26, bone, rot=(0, 1.57, 0) if axis == "y" else (1.57, 0, 0), v=6)
def grave_pit(R, x, y, w=1.2, l=2.4):
    cube((x, y, 0.02), (w, l, 0.06), dark, bevel=0)
    for k in range(14): ball((x + w / 2 + 0.3 + random.uniform(-.2, .3), y + random.uniform(-l / 2, l / 2), 0.1), (0.3, 0.3, 0.18), M("earth", (0.08, 0.06, 0.04), bump=0.8, scale=8), 1)
    R.hazards.append(dict(kind="pit", rect_world=[x - w / 2, y - l / 2, x + w / 2, y + l / 2]))
def spade_and_lantern(R, name, x, y):
    def fn():
        cyl((x, y, 0.7), 0.03, 1.4, wood, rot=(0.25, 0, 0.3), v=8); cube((x + 0.1, y - 0.2, 0.08), (0.25, 0.02, 0.3), iron, rot=(0.25, 0, 0.3), bevel=0)
        cube((x + 0.6, y, 0.2), (0.22, 0.22, 0.32), iron, bevel=0.01); ball((x + 0.6, y, 0.2), (0.06, 0.06, 0.09), fire, 1)
    R.piece(name, fn); R.light((x + 0.6, y, 0.6), 40, (1.0, 0.6, 0.25), 0.1)
def corpse_sack(R, name, x, y):
    def fn(): ball((x, y, 0.25), (0.45, 0.9, 0.28), linen, 2); cube((x, y - 0.7, 0.25), (0.5, 0.06, 0.06), leather, bevel=0)
    R.piece(name, fn)
def cage(R, name, x, y, h=2.6):
    def fn():
        for k in range(16):
            a = k * math.pi / 8; cyl((x + 0.7 * math.cos(a), y + 0.7 * math.sin(a), h / 2), 0.025, h, iron, v=6)
        torus((x, y, h), 0.7, 0.04, iron); torus((x, y, 0.1), 0.7, 0.05, iron); torus((x, y, h * 0.5), 0.7, 0.03, iron)
        bones(4, x, y, 0.3)
    R.piece(name, fn)
def great_machine(R, x, y):
    """Victor's boss-arena centrepiece: a copper dynamo with a brass sphere, ringed by coils."""
    def fn():
        cyl((x, y, 0.35), 2.0, 0.7, stone, v=32, bevel=0.04); cyl((x, y, 0.8), 1.6, 0.25, brass, v=32)
        cyl((x, y, 2.0), 0.6, 2.4, copper, v=32)
        for z in range(18): cyl((x, y, 0.95 + z * 0.13), 0.64, 0.04, brass, v=32)
        ball((x, y, 3.6), (0.9, 0.9, 0.9), brass, 3); torus((x, y, 3.6), 1.2, 0.05, copper, rot=(1.2, 0, 0)); torus((x, y, 3.6), 1.2, 0.05, copper, rot=(0, 1.2, 0))
        ball((x, y, 3.6), (0.4, 0.4, 0.4), arc, 2)
    R.piece("machine", fn); R.light((x, y, 4.2), 400, (0.5, 0.75, 1.0), 0.5, size_m=10)
puddle = M("puddle", (0.02, 0.025, 0.03), rough=0.03, bump=0.05, grime=0)
pottery = M("pottery", (0.35, 0.18, 0.1), (0.15, 0.07, 0.04), rough=0.6, bump=0.2, scale=8, edge=0.15)
web = M("web", (0.7, 0.7, 0.72), rough=0.9, bump=0, grime=0)
def sconce(R, side, t, z=2.4):
    p = R.wpos(side, t, inset=0.15, z=z); cube(p, (0.12, 0.12, 0.3), iron, bevel=0.01); cyl(p + Vector((0, 0, 0.2)), 0.08, 0.15, iron, r2=0.12, v=8)
    ball(p + Vector((0, 0, 0.36)), (0.08, 0.08, 0.16), fire, 1); R.light(p + Vector((0, 0, 0.5)) + (Vector((0.4, 0, 0)) if side == "nw" else Vector((0, -0.4, 0))), 90, (1.0, 0.55, 0.2), 0.15)
def clutter(R, n=40):
    """Storytelling debris along the walls: puddles, broken pottery, book stacks, stubs, rags, corner cobwebs."""
    hx, hy = R.hx, R.hy
    def edge_pt():
        a = random.uniform(-1, 1); k = random.random()
        if k < 0.4: return (-hx + random.uniform(0.3, 1.5), a * hy * 0.9)
        if k < 0.8: return (a * hx * 0.9, hy - random.uniform(0.3, 1.5))
        return (random.uniform(-hx, hx) * 0.85, random.uniform(-hy, hy) * 0.85)
    for k in range(n):
        x, y = edge_pt(); c = random.random()
        if c < 0.15: cube((x, y, 0.115), (random.uniform(.6, 1.6), random.uniform(.4, 1.0), 0.005), puddle, rot=(0, 0, random.uniform(0, 3)), bevel=0)
        elif c < 0.35:
            for s in range(random.randint(3, 6)): cube((x + random.uniform(-.3, .3), y + random.uniform(-.3, .3), 0.14), (random.uniform(.06, .16), random.uniform(.06, .14), 0.025), pottery, rot=(random.uniform(-.4, .4), random.uniform(-.4, .4), random.uniform(0, 3)), bevel=0.005)
            if random.random() < 0.5: cyl((x, y, 0.3), 0.16, 0.36, pottery, r2=0.1, v=14)
        elif c < 0.5:
            for b in range(random.randint(2, 5)): cube((x, y, 0.15 + b * 0.06), (0.32, 0.24, 0.055), random.choice([leather, oak, wood]), rot=(0, 0, random.uniform(-.4, .4)), bevel=0.005)
        elif c < 0.62: cyl((x, y, 0.16), 0.045, random.uniform(0.04, 0.1), wax, v=8); ball((x, y, 0.13), (0.08, 0.08, 0.01), wax, 1)
        elif c < 0.75: ball((x, y, 0.15), (random.uniform(.2, .4), random.uniform(.15, .3), 0.05), linen, 2)
        elif c < 0.88: bones(random.randint(2, 4), x, y, 0.3)
        else: cube((x, y, 0.2), (0.4, 0.4, 0.4), random.choice([wood, oak]), rot=(0, 0, random.uniform(0, 1.5)), bevel=0.02)
    for (cx, cy) in ((-hx, hy), (-hx, -hy + 0.5), (hx - 0.5, hy)):  # cobweb sheets in the back corners
        for k in range(3):
            o = cube((cx + 0.3 + k * 0.15, cy - 0.3 - k * 0.15, R.wh - 0.4 - k * 0.3), (0.9, 0.003, 0.7), web, rot=(0, random.uniform(-.3, .3), math.radians(45)), bevel=0)
            o.active_material.blend_method = "BLEND"
    web_bsdf = web.node_tree.nodes["Principled BSDF"]; web_bsdf.inputs["Alpha"].default_value = 0.25
