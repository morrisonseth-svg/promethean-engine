"""High-detail crypt room mock-up for the D2R-level visual target.
blender -b -P mock/crypt_hd.py -- <out.png> [scale(1=1920x1080)] [samples]"""
import bpy, bmesh, math, random, sys, os
from mathutils import Vector, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "pipeline"), os.path.join(HERE, "..", "assets")]
import rig
argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; SC = float(argv[1]) if len(argv) > 1 else 1.0; SAMP = int(argv[2]) if len(argv) > 2 else 128
random.seed(7)

# ---- characters first (their builders reset the scene) ----
os.environ.setdefault("CREATURE_VARIANT", "E")
rig.reset()
import creature, stitchhound
cr = creature.build(); creature.pose_idle(cr, 0.3)
cr.root.location = (0.6, -1.2, 0); cr.root.rotation_euler = (0, 0, math.radians(-30))
hd = stitchhound.build(); stitchhound.pose_idle(hd, 0.5)
hd.root.location = (-2.2, -3.6, 0); hd.root.rotation_euler = (0, 0, math.radians(200))
for o in list(bpy.data.objects):
    if o.type == "LIGHT": bpy.data.objects.remove(o)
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

R = 6.8; WH = 4.6  # room half-size, wall height
# floor: mortar bed + jittered flagstones, some missing/sunken, moss creeping from the walls
cube((0, 0, -0.1), (2 * R, 2 * R, 0.2), mortar, bevel=0)
fl, fl2 = [], []
s = 0.82
for i in range(-8, 9):
    for j in range(-8, 9):
        if random.random() < 0.04: continue
        w = s - random.uniform(0.04, 0.09); h = random.uniform(0.05, 0.11)
        c = (i * s + random.uniform(-0.02, 0.02), j * s + random.uniform(-0.02, 0.02), h / 2 - random.uniform(0, 0.04))
        (fl if random.random() < 0.6 else fl2).append((c, (w, w * random.uniform(0.9, 1), h), random.uniform(-0.03, 0.03), (random.uniform(-0.02, 0.02), random.uniform(-0.02, 0.02))))
batch("floorA", flag, fl); batch("floorB", stone2, fl2)
for k in range(70):  # moss + debris along back walls
    a = random.uniform(-R, R); edge = random.random() < 0.5
    p = (-R + random.uniform(0.1, 1.2), a, 0.06) if edge else (a, R - random.uniform(0.1, 1.2), 0.06)
    ball(p, (random.uniform(0.1, 0.35), random.uniform(0.1, 0.35), 0.04), moss, 1)
for k in range(120):  # rubble pebbles
    ball((random.uniform(-R, R), random.uniform(-R, R), 0.08), [random.uniform(0.03, 0.09)] * 3, random.choice([stone, stone2]), 1)

# walls: block courses with jitter, back walls full height, front walls cut away low
def wall(axis, pos, height, broken=False):
    bx = []; bh = 0.34
    for row in range(int(height / bh)):
        off = 0.35 * (row % 2); t = -R - 0.4 + off
        while t < R + 0.4:
            w = random.uniform(0.55, 0.85); d = random.uniform(0.5, 0.58)
            top = height if not broken else height * (0.45 + 0.55 * abs(math.sin(t * 0.7)))
            if row * bh < top:
                cz = row * bh + bh / 2; jit = random.uniform(-0.03, 0.03)
                c = (pos + jit, t + w / 2, cz) if axis == "x" else (t + w / 2, pos + jit, cz)
                sz = (d, w - 0.03, bh - 0.03) if axis == "x" else (w - 0.03, d, bh - 0.03)
                bx.append((c, sz, random.uniform(-0.02, 0.02), (random.uniform(-0.02, 0.02), 0)))
            t += w
    batch("wall", random.choice([stone, stone2]), bx)
    cube((pos, 0, height / 2 - 0.1) if axis == "x" else (0, pos, height / 2 - 0.1), (0.3, 2 * R, height - 0.2) if axis == "x" else (2 * R, 0.3, height - 0.2), mortar, bevel=0)
wall("x", -R - 0.3, WH); wall("y", R + 0.3, WH); wall("x", R + 0.3, 1.0, True); wall("y", -R - 0.3, 1.0, True)
for (x, y) in ((-R, R), (-R, -R), (R, R)):  # corner pillars with capitals
    h = WH + 0.4 if (x, y) == (-R, R) else 1.4
    cube((x, y, h / 2), (0.9, 0.9, h), stone, bevel=0.05); cube((x, y, 0.15), (1.15, 1.15, 0.3), stone2, bevel=0.04)
    if h > 2: cube((x, y, h - 0.15), (1.15, 1.15, 0.3), stone2, bevel=0.04)

# alcove shelves in the back-left wall: jars of glowing reagents, skulls, books, candles
for k, yc in enumerate((-3.6, 0.2, 4.0)):
    cube((-R + 0.05, yc, 2.2), (0.6, 2.2, 2.6), mortar, bevel=0)
    for z in (1.1, 1.9, 2.7):
        cube((-R + 0.2, yc, z), (0.55, 2.1, 0.07), oak, bevel=0.01)
        t = yc - 0.9
        while t < yc + 0.9:
            kind = random.random()
            if kind < 0.45:
                r = random.uniform(0.07, 0.13); h = random.uniform(0.18, 0.38)
                cyl((-R + 0.25, t, z + h / 2 + 0.04), r, h, glass, v=12); cyl((-R + 0.25, t, z + h * 0.4 + 0.04), r * 0.9, h * 0.75, random.choice(potions), v=12)
                cyl((-R + 0.25, t, z + h + 0.07), r * 0.5, 0.06, oak, v=8); t += 2 * r + 0.05
            elif kind < 0.65:
                ball((-R + 0.25, t + 0.1, z + 0.16), (0.11, 0.13, 0.12), bone); t += 0.27
            else:
                n = random.randint(3, 6)
                for b in range(n): cube((-R + 0.25, t + b * 0.06, z + 0.15), (0.3, 0.05, random.uniform(0.22, 0.3)), random.choice([leather, oak, wood]), rot=(random.uniform(-.1, .1), 0, 0), bevel=0.005)
                t += n * 0.06 + 0.06
    plight((-R + 0.9, yc, 2.4), 25, (0.4, 1.0, 0.6), 0.3)
# hanging anatomical charts on back-right wall
for k, xc in enumerate((-3.5, 2.5)):
    cube((xc, R - 0.05, 2.6), (1.4, 0.02, 1.8), paper, bevel=0); cube((xc, R - 0.07, 3.55), (1.6, 0.06, 0.08), oak, bevel=0.005)
    cyl((xc, R - 0.08, 2.6), 0.35, 0.01, blood, rot=(1.57, 0, 0), v=24)
# barred window high on the back-right wall: moonlight shaft
cube((0, R + 0.25, 3.6), (1.6, 0.5, 1.0), M("void", (0, 0, 0), grime=0, bump=0), bevel=0)
for k in range(5): cyl((-0.6 + 0.3 * k, R - 0.1, 3.6), 0.03, 1.0, iron, v=8)
sp = bpy.data.lights.new("moon", "SPOT"); sp.energy = 4500; sp.color = (0.55, 0.7, 1.0); sp.spot_size = math.radians(22); sp.shadow_soft_size = 0.2
so = bpy.data.objects.new("moon", sp); col.objects.link(so); so.location = (0.5, R + 3.5, 7.0)
so.rotation_euler = (Vector((0.5, -1.8, 0)) - so.location).to_track_quat("-Z", "Y").to_euler()

# centrepiece: Victor's operating slab, sheet-covered body, galvanic coils with a live arc, cables
cube((-1.2, 1.6, 0.45), (1.3, 2.6, 0.9), stone, bevel=0.06); cube((-1.2, 1.6, 0.95), (1.5, 2.8, 0.12), stone2, bevel=0.03)
ball((-1.2, 1.6, 1.15), (0.45, 1.15, 0.18), linen, 3); ball((-1.2, 0.6, 1.2), (0.2, 0.18, 0.15), linen, 2)
for p in [(-1.6, 2.6, 1.02), (-0.9, 0.9, 1.02), (-1.3, 3.0, 0.0)]: cyl(p, random.uniform(0.15, 0.4), 0.005, blood, v=20)
for k in range(4):  # leather restraints
    cube((-1.2, 0.7 + 0.6 * k, 1.12), (1.55, 0.08, 0.05), leather, bevel=0.01)
for cx, cy in ((-3.0, 3.3), (0.6, 3.6)):  # tesla coils
    cyl((cx, cy, 0.3), 0.45, 0.6, oak, v=8, bevel=0.02); cyl((cx, cy, 1.4), 0.22, 1.6, copper, v=24)
    for z in range(14): cyl((cx, cy, 0.7 + z * 0.11), 0.235, 0.03, brass, v=24)
    ball((cx, cy, 2.5), (0.38, 0.38, 0.18), brass, 3); cyl((cx, cy, 2.25), 0.04, 0.4, iron, v=8)
    plight((cx, cy, 2.8), 120, (0.5, 0.75, 1.0), 0.2)
pts = [Vector((-3.0, 3.3, 2.6)), Vector((-2.2, 3.1, 3.2)), Vector((-1.3, 3.6, 2.7)), Vector((-0.3, 3.4, 3.3)), Vector((0.6, 3.6, 2.6))]
cable(pts, 0.018, arc); cable([p + Vector((random.uniform(-.1, .1), 0, random.uniform(-.15, .15))) for p in pts], 0.008, arc)
for k in range(5):
    a = Vector((random.uniform(-3.2, 0.8), random.uniform(2.8, 3.8), 0.2))
    cable([a, a + Vector((0.5, -0.8, -0.18)), Vector((-1.2 + random.uniform(-.6, .6), 2.0, 0.07)), Vector((-1.2, 1.6, 1.0))], 0.035, random.choice([leather, iron]))
# brass galvanic battery: rows of glass cells on a cart
cube((-4.6, -0.8, 0.5), (1.2, 2.0, 0.08), oak, bevel=0.01)
for x in (-0.45, 0.45):
    for y in (-0.8, 0.8): cube((-4.6 + x, -0.8 + y, 0.25), (0.08, 0.08, 0.5), oak, bevel=0.005)
for i in range(2):
    for j in range(4):
        p = (-4.85 + 0.5 * i, -1.55 + 0.5 * j, 0.75); cyl(p, 0.16, 0.42, glass, v=16); cyl((p[0], p[1], 0.62), 0.14, 0.2, potions[j % 5], v=16)
        cyl((p[0], p[1], 1.0), 0.03, 0.2, copper, v=8)
# open sarcophagus, lid askew, bones spilling
cube((3.6, 3.4, 0.5), (1.3, 2.6, 1.0), stone2, bevel=0.06); cube((3.6, 3.4, 0.95), (1.0, 2.3, 0.2), M("dark", (0.01, 0.01, 0.01), grime=0, bump=0), bevel=0)
cube((4.4, 3.0, 0.65), (1.4, 2.7, 0.22), stone, rot=(0.15, 0.35, 0.4), bevel=0.05)
for k in range(5): cube((3.6, 2.3 + k * 0.5, 0.5), (1.32, 0.1, 0.1), stone, bevel=0.02)  # carved bands
for k in range(9):
    cyl((random.uniform(2.6, 3.4), random.uniform(1.4, 2.6), 0.08), 0.04, random.uniform(0.3, 0.55), bone, rot=(1.57, 0, random.uniform(0, 3)), v=8)
ball((2.9, 1.8, 0.15), (0.13, 0.15, 0.13), bone)
# candle clusters with drips and warm lights
def candles(cx, cy, cz=0.0, n=7):
    for k in range(n):
        x, y = cx + random.uniform(-0.3, 0.3), cy + random.uniform(-0.3, 0.3); h = random.uniform(0.1, 0.45)
        cyl((x, y, cz + h / 2), random.uniform(0.035, 0.06), h, wax, v=10)
        ball((x, y, cz + h + 0.05), (0.022, 0.022, 0.05), fire, 1)
        ball((x, y, cz + 0.01), (0.09, 0.09, 0.015), wax, 1)
    plight((cx, cy, cz + 0.8), 60, (1.0, 0.55, 0.22), 0.15)
for p in ((-5.6, 5.6, 0), (4.8, -1.8, 0), (-2.4, -4.6, 0), (2.4, 4.6, 0), (5.5, 5.4, 0)): candles(*p)
candles(-1.2, 2.7, 1.01, 4)
# iron chandelier over the slab
bpy.ops.mesh.primitive_torus_add(location=(-1.2, 1.6, 4.0), major_radius=0.9, minor_radius=0.04); bpy.context.active_object.location.z = 3.4; bpy.context.active_object.data.materials.append(iron); cable([Vector((-1.2, 1.6, 3.4)), Vector((-1.2, 1.6, 6.0))], 0.02, iron)
for k in range(8):
    a = k * math.pi / 4; p = (-1.2 + 0.9 * math.cos(a), 1.6 + 0.9 * math.sin(a), 4.1)
    cyl((p[0], p[1], 3.5), 0.04, 0.18, wax, v=8); ball((p[0], p[1], 3.65), (0.02, 0.02, 0.05), fire, 1)
plight((-1.2, 1.6, 3.3), 260, (1.0, 0.6, 0.28), 0.6)
# clutter: papers, a desk with books and quill, barrels, chains on the wall, skull pile
cube((1.6, 5.4, 0.8), (2.2, 0.9, 0.08), oak, bevel=0.01)
for x in (-1, 1):
    cube((1.6 + x * 1.0, 5.4, 0.4), (0.08, 0.8, 0.8), oak, bevel=0.005)
for k in range(14): cube((random.uniform(-5, 5), random.uniform(-5, 5), 0.13), (0.22, 0.3, 0.003), paper, rot=(0, 0, random.uniform(0, 3)), bevel=0)
for k in range(5): cube((1.0 + 0.25 * k, 5.4 + random.uniform(-.2, .2), 0.86), (0.2, 0.28, 0.003), paper, rot=(0, 0, random.uniform(0, 3)), bevel=0)
for k in range(4): cube((2.4, 5.3, 0.88 + 0.07 * k), (0.4, 0.3, 0.06), random.choice([leather, oak]), rot=(0, 0, random.uniform(-.3, .3)), bevel=0.005)
cyl((2.0, 5.6, 0.9), 0.06, 0.12, glass); ball((1.9, 5.6, 1.05), (0.01, 0.01, 0.2), paper, 1)
for (x, y) in ((5.4, 1.2), (5.6, 0.2), (4.9, 0.6)):
    cyl((x, y, 0.5), 0.38, 1.0, wood, v=20, bevel=0.01)
    for z in (0.15, 0.85): cyl((x, y, z), 0.39, 0.05, iron, v=20)
for k in range(3):  # chains with manacles
    a = Vector((-R + 0.1, -5.5 + k * 0.7, 3.4)); pts = [a + Vector((0.05, 0.12 * i, -0.3 * i - 0.04 * i * i)) for i in range(6)]
    cable(pts, 0.025, iron)
for k in range(12): ball((-5.3 + random.uniform(-.5, .5), -5.3 + random.uniform(-.5, .5), 0.12 + 0.12 * (k // 5)), (0.11, 0.13, 0.12), bone)

# atmosphere: thin volumetric haze inside the room
vb = cube((0, 0, 3), (2 * R + 2, 2 * R + 2, 6), M("haze", (0, 0, 0), grime=0, bump=0), bevel=0)
vm = bpy.data.materials.new("vol"); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Density"].default_value = 0.008; pv.inputs["Anisotropy"].default_value = 0.4
pv.inputs["Color"].default_value = (0.7, 0.75, 0.8, 1); nt.links.new(pv.outputs[0], nt.nodes["Material Output"].inputs["Volume"])
vb.data.materials.clear(); vb.data.materials.append(vm)
amb = bpy.data.lights.new("amb", "SUN"); amb.energy = 0.07; amb.color = (0.5, 0.55, 0.75)
ao = bpy.data.objects.new("amb", amb); col.objects.link(ao); ao.rotation_euler = Euler((math.radians(50), 0, math.radians(-30)))

rl = bpy.data.lights.new('rim', 'AREA'); rl.energy = 300; rl.size = 1.5; rl.color = (0.6, 0.75, 1.0)
ro = bpy.data.objects.new('rim', rl); col.objects.link(ro); ro.location = (-1.0, 1.0, 3.0); ro.rotation_euler = (Vector((0.6, -1.2, 1.2)) - ro.location).to_track_quat('-Z', 'Y').to_euler()
kl = bpy.data.lights.new('key', 'AREA'); kl.energy = 70; kl.size = 2; kl.color = (1.0, 0.75, 0.5)
ko = bpy.data.objects.new('key', kl); col.objects.link(ko); ko.location = (3.0, -3.5, 3.5); ko.rotation_euler = (Vector((0.6, -1.2, 1.0)) - ko.location).to_track_quat('-Z', 'Y').to_euler()
# camera: same 2:1 iso projection as the game, 80 px/m (2x the current sprite density)
cam = sc.camera; cam.data.ortho_scale = 1920 / 92.0; cam.data.shift_x = 0; cam.data.shift_y = 0
e = math.radians(30); d = 40; tgt = Vector((-0.3, 0.6, 0.8))
cam.location = tgt + Vector((d * math.cos(e) * 0.7071, -d * math.cos(e) * 0.7071, d * math.sin(e)))
sc.render.resolution_x = int(1920 * SC); sc.render.resolution_y = int(1080 * SC); sc.render.film_transparent = False
sc.cycles.samples = SAMP; sc.cycles.volume_bounces = 1; sc.cycles.max_bounces = 6; sc.cycles.volume_step_rate = 4
sc.cycles.sample_clamp_indirect = 3; sc.cycles.sample_clamp_direct = 12; sc.cycles.blur_glossy = 1.0
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 0.15
sc.render.filepath = OUT; bpy.ops.render.render(write_still=True)
