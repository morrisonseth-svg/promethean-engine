"""The Creature, novel look: ~8 ft, gaunt but huge-framed, sallow yellow skin over visible muscle, long black hair,
black lips, watery eyes, stitch seams. Dark wool greatcoat, breeches, boots. Built on the CC0 MakeHuman base mesh."""
import bpy, math, rig, mhrig
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=8, loop=True),
                   "walk": dict(frames=8, fps=12, loop=True),
                   "attack": dict(frames=10, fps=16, loop=False, hit_frame=5)})
HEIGHT = 2.4

def _shell(src, name, mat, push, keep_groups=None, min_w=0.5, solid=0.0):
    """Duplicate `src`, optionally keep only verts dominated by given bones, push out along normals."""
    o = src.copy(); o.data = src.data.copy(); o.name = name; bpy.context.scene.collection.objects.link(o)
    o.modifiers.clear(); o.data.materials.clear(); o.data.materials.append(mat)
    if keep_groups:
        idx = {g.index for g in o.vertex_groups if g.name in keep_groups}
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); dl = bm.verts.layers.deform.active
        kill = [v for v in bm.verts if sum(w for gi, w in v[dl].items() if gi in idx) < min_w]
        bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(o.data); bm.free()
    d = o.modifiers.new("push", "DISPLACE"); d.strength = push; d.mid_level = 0
    if solid: s = o.modifiers.new("sol", "SOLIDIFY"); s.thickness = solid
    o.modifiers.new("arm", "ARMATURE").object = src.modifiers["Armature"].object if "Armature" in src.modifiers else src.parent
    # armature must come last in the stack? no: deform first, then push. Reorder:
    bpy.context.view_layer.objects.active = o
    while o.modifiers[0].name != "arm": bpy.ops.object.modifier_move_up(modifier="arm")
    return o

def build():
    m = rig.mat
    skin = m("cr_skin", (0.36, 0.3, 0.17), rough=0.5, noise=0.35)
    hair = m("cr_hair", (0.012, 0.011, 0.013), rough=0.55, noise=0.6)
    coat = m("cr_coat", (0.07, 0.05, 0.035), rough=0.95, noise=0.55)
    breech = m("cr_breech", (0.09, 0.075, 0.06), rough=0.9, noise=0.5)
    boot = m("cr_boot", (0.035, 0.026, 0.02), rough=0.45)
    eye = m("cr_eye", (0.65, 0.68, 0.6), rough=0.05, emit=((0.75, 0.8, 0.7), 0.4))
    stitch = m("cr_stitch", (0.22, 0.04, 0.03), rough=0.8)
    J, ms = mhrig.load()
    arm = mhrig.build_armature(J)
    body = ms["body"]; body.data.materials.clear(); body.data.materials.append(skin)
    others = [ms[k] for k in ("helper-tights", "helper-skirt", "helper-l-eye", "helper-r-eye") if k in ms]
    mhrig.skin(arm, body, others)
    # Re-proportion + drop arms from A-pose, then bake as rest
    A = lambda n, **k: mhrig.model_rot(arm, n, **k)
    A("ua_l", y=40, x=18); A("ua_r", y=-40, x=18); A("fa_l", y=6, x=-8); A("fa_r", y=-6, x=-8)
    mhrig.twist(arm, "fa_l", 75); mhrig.twist(arm, "fa_r", -75)
    pb = arm.pose.bones
    pb["spine"].scale = (1.16, 1.12, 1.16); pb["chest"].scale = (1.06, 1.04, 1.06); pb["head"].scale = (0.86, 0.86, 0.86)
    pb["neck"].scale = (1.15, 1.0, 1.15)
    for s in "lr":
        pb["ua_" + s].scale = (1.0, 1.06, 1.0); pb["fa_" + s].scale = (1.0, 1.08, 1.0); pb["hand_" + s].scale = (0.85, 1.12, 0.85)
        pb["th_" + s].scale = (1.12, 1.04, 1.12); pb["sh_" + s].scale = (1.0, 1.25, 1.0); pb["ua_" + s].scale = (1.12, 1.06, 1.12)
    bpy.context.view_layer.update()
    mhrig.bake_rest(arm, [body] + others)
    # clothing shells
    ms["helper-tights"].data.materials.clear(); ms["helper-tights"].data.materials.append(breech)
    ms["helper-tights"].modifiers.new("push", "DISPLACE").strength = 0.04
    ms["helper-skirt"].data.materials.clear(); ms["helper-skirt"].data.materials.append(coat)
    sk = ms["helper-skirt"]; sk.modifiers.new("push", "DISPLACE").strength = 0.12
    sk.modifiers.new("sol", "SOLIDIFY").thickness = 0.06
    bpy.data.objects.remove(ms.pop("helper-hair"))
    for e in ("helper-l-eye", "helper-r-eye"):
        ms[e].data.materials.clear(); ms[e].data.materials.append(eye)
    _shell(body, "coat", coat, 0.12, {"hips", "spine", "chest", "sh_l", "sh_r", "ua_l", "ua_r", "fa_l", "fa_r"}, 0.45, solid=0.05)
    _shell(body, "boots", boot, 0.14, {"sn_l", "sn_r", "ft_l", "ft_r"}, 0.3)
    B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in arm.data.bones}
    _trim_skirt(sk, B)
    _hair_mane(arm, hair, body)
    _stitches(arm, stitch, B)
    root = rig.empty("root"); arm.parent = root
    k = HEIGHT / (J["head-2"].z - J["ground"].z + 0.3)
    arm.scale = (k, k, k); arm.location = (0, 0, -J["ground"].z * k)
    return mhrig.BoneRig(root, arm, k)

def _trim_skirt(o, B):
    """Cut the long skirt helper to knee length and open the front like a greatcoat."""
    import bmesh
    knee = B["sn_l"][0].z - 0.4
    bm = bmesh.new(); bm.from_mesh(o.data)
    kill = [v for v in bm.verts if v.co.z < knee or (v.co.y < -0.3 and abs(v.co.x) < 0.35 and v.co.z < B["hips"][0].z - 0.6)]
    bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(o.data); bm.free()

def _bone_obj(o, arm, bone):
    mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = "BONE"; o.parent_bone = bone
    bpy.context.view_layer.update(); o.matrix_world = mw

def _hair_mane(arm, hair, body):
    """Long lank black hair: a skull cap plus heavy locks falling past the shoulders (novel: 'lustrous black, flowing')."""
    from mathutils import Vector
    gi = body.vertex_groups["head"].index
    pts = [v.co for v in body.data.vertices if any(g.group == gi and g.weight > 0.6 for g in v.groups)]
    lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
    c = (lo + hi) / 2; sz = hi - lo
    def blob(loc, scale, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=loc)
        o = bpy.context.active_object; o.scale = scale; o.rotation_euler = [math.radians(a) for a in rot]
        o.data.materials.append(hair); bpy.ops.object.shade_smooth(); _bone_obj(o, arm, "head"); return o
    blob((0, c.y + 0.1 * sz.y, c.z + 0.12 * sz.z), (0.56 * sz.x, 0.58 * sz.y, 0.46 * sz.z))              # cap
    for i, (x, ln, rz) in enumerate([(-0.3, 0.9, 8), (-0.12, 1.05, -4), (0.08, 1.0, 5), (0.26, 0.85, -7), (0.0, 0.8, 0)]):
        blob((x * sz.x, c.y + (0.4 + 0.04 * (i % 2)) * sz.y, c.z - (0.15 + 0.45 * ln) * sz.z),
             (0.17 * sz.x, 0.16 * sz.y, 0.6 * ln * sz.z), (14 + 3 * i, rz, rz))   # lank locks
    for sx in (-1, 1):
        blob((sx * 0.47 * sz.x, c.y + 0.2 * sz.y, c.z - 0.45 * sz.z), (0.12 * sz.x, 0.34 * sz.y, 0.85 * sz.z), (0, sx * -5, 0))

def _stitches(arm, mat, J):
    def ring(loc, r, bone, rot=(0, 0, 0)):
        bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=r, minor_radius=0.035, rotation=rot)
        o = bpy.context.active_object; o.data.materials.append(mat); _bone_obj(o, arm, bone)
    n, nt = J["neck"]; ring(n.lerp(nt, 0.4), 0.55, "neck")

def pose_idle(r, t):
    b = sin(t)
    r.t("hips", z=-0.012 * (b + 1)); r.r("chest", x=6 + 2 * b); r.r("neck", x=8); r.r("head", x=4 + 2 * b, z=4 * sin(t, 1, 0.25))
    for s, sx in (("l", 1), ("r", -1)):
        r.r("ua_" + s, x=-3 + 2 * b, y=sx * 2); r.r("fa_" + s, x=-8 - 3 * b)
        r.r("th_" + s, x=-4, y=sx * 3); r.r("sn_" + s, x=7)

def pose_walk(r, t):
    s1 = sin(t)
    r.t("hips", z=-0.04 * abs(sin(t, 1, 0.25)) - 0.02); r.r("hips", z=8 * s1); r.r("chest", z=-14 * s1, x=8); r.r("neck", x=6)
    for s, sg in (("l", 1), ("r", -1)):
        sw = sg * s1
        r.r("th_" + s, x=-26 * sw); r.r("sn_" + s, x=max(0, 40 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 5)
        r.r("ft_" + s, x=-10 * sw)
        r.r("ua_" + s, x=20 * sw, y=sg * 3); r.r("fa_" + s, x=-10 - 12 * max(0, -sw))

def pose_attack(r, t):
    """Two-fisted overhead hammer smash. Windup frames 0-3, impact on 5, recover 6-9."""
    if t < 0.4: k = t / 0.4; w, s = k * k * (3 - 2 * k), 0
    elif t < 0.55: k = (t - 0.4) / 0.15; w, s = 1 - k, k
    else: k = (t - 0.55) / 0.45; w, s = 0, (1 - k) ** 2
    r.r("chest", x=6 - 14 * w + 30 * s); r.r("spine", x=-6 * w + 12 * s); r.r("neck", x=8 - 6 * w)
    for sd, sx in (("l", 1), ("r", -1)):
        r.r("ua_" + sd, x=-140 * w - 45 * s, y=sx * (-12 * w - 10 * s)); r.r("fa_" + sd, x=-30 * w - 15 * s)
    r.r("th_l", x=-20 * s); r.r("sn_l", x=28 * s); r.r("th_r", x=10 * s); r.r("sn_r", x=22 * s)
    r.t("hips", z=0.03 * w - 0.12 * s, y=-0.06 * s)
