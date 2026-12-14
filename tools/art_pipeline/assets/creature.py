"""The Creature, novel look: ~8 ft, gaunt but huge-framed, sallow yellow skin over visible muscle, long black hair,
black lips, watery eyes, stitch seams. Dark wool greatcoat, breeches, boots. Built on the CC0 MakeHuman base mesh."""
import bpy, math, rig, mhrig
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=8, loop=True),
                   "walk": dict(frames=8, fps=12, loop=True),
                   "attack": dict(frames=10, fps=18, loop=False, hit_frame=4),
                   "lunge": dict(frames=6, fps=16, loop=True),
                   "grab": dict(frames=8, fps=14, loop=False, hit_frame=3),
                   "throw": dict(frames=8, fps=14, loop=False, hit_frame=5),
                   "discharge": dict(frames=8, fps=14, loop=False, hit_frame=4),
                   "hit": dict(frames=4, fps=14, loop=False),
                   "death": dict(frames=10, fps=12, loop=False)})
HEIGHT = 2.4

def _shell(src, name, mat, push, keep_groups=None, min_w=0.5, solid=0.0, open_front=None, face_open=False):
    """Duplicate `src`, optionally keep only verts dominated by given bones, push out along normals."""
    o = src.copy(); o.data = src.data.copy(); o.name = name; bpy.context.scene.collection.objects.link(o)
    o.modifiers.clear(); o.data.materials.clear(); o.data.materials.append(mat)
    if keep_groups:
        idx = {g.index for g in o.vertex_groups if g.name in keep_groups}
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); dl = bm.verts.layers.deform.active
        kill = [v for v in bm.verts if sum(w for gi, w in v[dl].items() if gi in idx) < min_w]
        if open_front is not None:  # cut a front opening (coat/vest) below the collar
            kill += [v for v in bm.verts if v.co.y < -0.6 and abs(v.co.x) < open_front and v not in kill and v.co.z < src.data.vertices[0].co.z * 0 + 5.2]
        if face_open:
            kill += [v for v in bm.verts if v.co.y < -0.35 and v.co.z < 8.0 and v.co.z > 6.4 and abs(v.co.x) < 0.75 and v not in kill]
        kill = list(set(kill))
        bmesh.ops.delete(bm, geom=kill, context="VERTS"); bm.to_mesh(o.data); bm.free()
    d = o.modifiers.new("push", "DISPLACE"); d.strength = push; d.mid_level = 0
    if solid: s = o.modifiers.new("sol", "SOLIDIFY"); s.thickness = solid
    o.modifiers.new("arm", "ARMATURE").object = src.modifiers["Armature"].object if "Armature" in src.modifiers else src.parent
    # armature must come last in the stack? no: deform first, then push. Reorder:
    bpy.context.view_layer.objects.active = o
    while o.modifiers[0].name != "arm": bpy.ops.object.modifier_move_up(modifier="arm")
    return o

import os
from mathutils import Vector
VARIANT = os.environ.get("CREATURE_VARIANT", "E")

def build():
    """A = bare-chested brawler, B = torn shirt + waistcoat, hair tied back, C = hooded short mantle."""
    v = VARIANT; m = rig.mat
    skin = _corpse_skin() if v == "E" else m("cr_skin", (0.26, 0.21, 0.11), rough=0.5, noise=0.45)
    hair = m("cr_hair", (0.012, 0.011, 0.013), rough=0.5)
    breech = m("cr_breech", (0.075, 0.06, 0.045), rough=0.9, noise=0.5)
    linen = m("cr_linen", (0.4, 0.38, 0.33), rough=0.95, noise=0.6)
    wool = m("cr_wool", (0.1, 0.035, 0.025) if v == "B" else (0.06, 0.045, 0.035), rough=0.95, noise=0.55)
    boot = m("cr_boot", (0.035, 0.026, 0.02), rough=0.45)
    eye = m("cr_eye", (0.65, 0.68, 0.6), rough=0.05, emit=((0.75, 0.8, 0.7), 0.4))
    stitch = m("cr_stitch", (0.16, 0.03, 0.025), rough=0.8)
    J, ms = mhrig.load([("caucasian-male-young.target", 1.0), ("universal-male-young-maxmuscle-averageweight.target", 1.0)] if v == "E" else [("universal-male-young-maxmuscle-averageweight.target", 1.0)])
    arm = mhrig.build_armature(J)
    body = ms["body"]; body.data.materials.clear(); body.data.materials.append(skin)
    for k in ("helper-skirt", "helper-hair"): bpy.data.objects.remove(ms.pop(k))
    others = [ms[k] for k in ("helper-tights", "helper-l-eye", "helper-r-eye")]
    mhrig.skin(arm, body, others)
    A = lambda n, **k: mhrig.model_rot(arm, n, **k)
    A("ua_l", y=39 if v == "E" else 42, x=12); A("ua_r", y=-39 if v == "E" else -42, x=12); A("fa_l", y=4, x=-4); A("fa_r", y=-4, x=-4)
    mhrig.twist(arm, "fa_l", 70); mhrig.twist(arm, "fa_r", -70)
    pb = arm.pose.bones
    # 8 ft, long-limbed, big hands, head slightly small for the frame: proportions via bone scale, uniform per bone
    if v == "E":  # classical ideal: upright, ~8 heads tall, broad shoulders, narrow waist, long legs
        pb["spine"].scale = (0.94, 1.1, 0.96); pb["chest"].scale = (1.16, 1.12, 1.16)
        pb["neck"].scale = (1.05, 0.85, 1.05); pb["head"].scale = (0.86, 0.86, 0.86)
        mhrig.model_loc(arm, "sh_l", (0.22, 0, 0.05)); mhrig.model_loc(arm, "sh_r", (-0.22, 0, 0.05))
        for sd in "lr":
            pb["ua_" + sd].scale = (1.05, 1.0, 1.05); pb["th_" + sd].scale = (1.1, 1.0, 1.1); pb["sn_" + sd].scale = (1.0, 1.0, 1.0)
    elif v == "D":
        A("spine", x=10); A("chest", x=26); A("neck", x=-8); A("head", x=-22)
        pb["spine"].scale = (1.12, 1.15, 1.0); pb["chest"].scale = (1.4, 1.3, 1.25)
        pb["neck"].scale = (1.25, 0.6, 1.25); pb["head"].scale = (0.6, 0.6, 0.6)
        for sd in "lr":
            pb["ua_" + sd].scale = (1.15, 1.05, 1.15); pb["fa_" + sd].scale = (1.25, 1.12, 1.25); pb["hand_" + sd].scale = (0.82, 0.85, 0.82)
            pb["th_" + sd].scale = (1.15, 0.85, 1.15); pb["sn_" + sd].scale = (1.05, 0.95, 1.05)
    else:
        pb["chest"].scale = (1.14, 1.1, 1.14); pb["head"].scale = (0.86, 0.86, 0.86); pb["neck"].scale = (1.2, 1.0, 1.2)
        for sd in "lr": pb["hand_" + sd].scale = (1.2, 1.2, 1.2)
    bpy.context.view_layer.update()
    mhrig.fist(arm, "l", 0.4 if v == "E" else 1.0); mhrig.fist(arm, "r", 0.4 if v == "E" else 1.0)
    mhrig.bake_rest(arm, [body] + others)
    _smooth_shoulders(body)
    bpy.data.objects.remove(ms.pop("helper-tights"))  # helpers don't follow the muscle morph; use a body shell
    _shell(body, "breeches", breech, 0.045, {"hips", "th_l", "th_r", "sn_l", "sn_r"}, 0.4)
    for e in ("helper-l-eye", "helper-r-eye"): ms[e].data.materials.clear(); ms[e].data.materials.append(eye)
    B = {b.name: (b.head_local.copy(), b.tail_local.copy()) for b in arm.data.bones}
    hands = {"hand_l", "hand_r"} | {b for b in B if b[0] == "f" and b[1].isdigit()}
    if v != "E": _shell(body, "wraps", m("cr_wrap", (0.13, 0.1, 0.07), rough=0.95, noise=0.7), 0.02, hands, 0.5)              # rag-wrapped fists (brawler)
    _shell(body, "boots", boot, 0.1, {"sn_l", "sn_r", "ft_l", "ft_r"}, 0.45)
    if v == "B":
        _shell(body, "shirt", linen, 0.07, {"hips", "spine", "chest", "sh_l", "sh_r"}, 0.5)
        _shell(body, "vest", wool, 0.12, {"spine", "chest"}, 0.6, solid=0.04, open_front=0.45)
    if v == "C":
        _shell(body, "mantle", wool, 0.16, {"chest", "sh_l", "sh_r", "neck"}, 0.35, solid=0.05, open_front=0.5)
        _shell(body, "hood", wool, 0.34, {"head", "neck"}, 0.3, solid=0.05, open_front=0.0, face_open=True)
    if v != "C":
        _hair(arm, hair, body, tied=(v == "B"))
    if v in "DE":
        glow = m("cr_galv", (0.3, 0.6, 1.0), emit=((0.45, 0.75, 1.0), 6.0))
        _stitches(arm, glow, B, bare=True, shoulders=(v != "E"))
        iron = m("cr_iron", (0.12, 0.11, 0.1), rough=0.5, metal=0.9)
        for sd in "lr":
            h, t = B["fa_" + sd]
            for f, r in ((0.72, 0.55), (0.86, 0.5)):
                bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=0.28, vertices=12, location=h.lerp(t, f))
                o = bpy.context.active_object; o.rotation_euler = (t - h).to_track_quat("Z", "Y").to_euler()
                o.data.materials.append(iron); _bone_obj(o, arm, "fa_" + sd)
            for k in range(3):  # broken chain links
                bpy.ops.mesh.primitive_torus_add(major_radius=0.13, minor_radius=0.04, location=t + Vector((0, 0.12 * k, -0.25 - 0.22 * k)), rotation=(0, 1.57 * (k % 2), 0))
                o = bpy.context.active_object; o.data.materials.append(iron); _bone_obj(o, arm, "fa_" + sd)
    else:
        _stitches(arm, stitch, B, bare=(v != "B"))
    root = rig.empty("root"); arm.parent = root
    k = HEIGHT / (B["head"][1].z - J["ground"].z + 0.3)
    arm.scale = (k, k, k); arm.location = (0, 0, -J["ground"].z * k)
    return mhrig.BoneRig(root, arm, k)

def _corpse_skin():
    """Pale marble corpse skin with faint grey-violet lividity patches and greenish mottling."""
    mt = bpy.data.materials.new("cr_corpse"); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.42
    nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 1.4; nz.inputs["Detail"].default_value = 8
    r = nt.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = 0.4; e[0].color = (0.13, 0.1, 0.13, 1); e[1].position = 0.58; e[1].color = (0.33, 0.32, 0.27, 1)
    e.new(0.49).color = (0.2, 0.22, 0.15, 1)
    nt.links.new(nz.outputs["Fac"], r.inputs["Fac"]); nt.links.new(r.outputs["Color"], b.inputs["Base Color"])
    return mt

def _smooth_shoulders(body, it=6):
    """Relax the deltoid pinch left by dropping the arms out of MakeHuman's A-pose."""
    import bmesh
    ids = {body.vertex_groups[n].index for n in ("sh_l", "sh_r", "ua_l", "ua_r") if n in body.vertex_groups}
    bm = bmesh.new(); bm.from_mesh(body.data); dl = bm.verts.layers.deform.active
    vs = [v for v in bm.verts if any(gi in ids for gi in v[dl].keys()) and v.co.z > 4.2]
    for _ in range(it): bmesh.ops.smooth_vert(bm, verts=vs, factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(body.data); bm.free()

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

def _hair(arm, hair, body, tied=False, length=(1.5, 2.0), wild=0.0, under=True):
    """Long lank black hair as ~70 tapered strands from the scalp (novel: 'hair of a lustrous black, and flowing')."""
    import random
    from mathutils import Vector
    random.seed(7)
    gi = body.vertex_groups["head"].index
    hv = [v for v in body.data.vertices if any(g.group == gi and g.weight > 0.6 for g in v.groups)]
    zs = [v.co.z for v in hv]; zlo, zhi = min(zs), max(zs); H = zhi - zlo
    cy = sum(v.co.y for v in hv) / len(hv)
    scalp = [v for v in hv if v.co.z > zlo + 0.62 * H and v.co.y > cy - 0.35 * H * (1 if v.co.z > zlo + 0.85 * H else 0.2)]
    # thin scalp layer
    o = body.copy(); o.data = body.data.copy(); bpy.context.scene.collection.objects.link(o)
    import bmesh
    keep = {v.index for v in scalp}
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index not in keep], context="VERTS"); bm.to_mesh(o.data); bm.free()
    o.modifiers.clear(); o.data.materials.clear(); o.data.materials.append(hair)
    o.modifiers.new("arm", "ARMATURE").object = arm; d = o.modifiers.new("push", "DISPLACE"); d.strength = 0.07
    o.modifiers.new("sol", "SOLIDIFY").thickness = 0.04
    # solid underlayer so gaps between strands read as hair mass, not stripes
    if under:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, location=(0, cy + 0.32 * H, zlo + 0.25 * H))
        u = bpy.context.active_object; u.scale = (0.42 * H, 0.2 * H, 0.62 * H); u.rotation_euler = (0.2, 0, 0)
        u.data.materials.append(hair); bpy.ops.object.shade_smooth(); _bone_obj(u, arm, "head")
    roots = [v for v in scalp if v.co.y > cy - 0.05 * H] or scalp
    for v in random.sample(roots, min(120, len(roots))):
        p0 = v.co + v.normal * 0.06; out = Vector((v.normal.x, max(v.normal.y, 0.15), 0)).normalized() * 0.6
        L = H * (random.uniform(*length) if not tied else 0.5)
        if tied:  # swept back to a tail at the nape
            pts = [p0, p0 + Vector((0, 0.25 * H, 0.02 * H)), Vector((0, cy + 0.5 * H, zlo + 0.45 * H)), Vector((0, cy + 0.62 * H, zlo - 0.25 * H))]
        else:
            pts = [p0, p0 + out * 0.18 * H + Vector((0, 0, 0.03 * H)), p0 + out * 0.3 * H - Vector((0, 0, 0.35 * L)), p0 + out * (0.36 + wild * random.uniform(0.3, 1.2)) * H - Vector((0, 0, L)) + Vector((random.uniform(-1, 1), random.uniform(-1, 1), 0.6)) * wild * 0.4 * H]
        cu = bpy.data.curves.new("strand", "CURVE"); cu.dimensions = "3D"; cu.extrude = 0.16; cu.bevel_depth = 0.035; cu.bevel_resolution = 1; cu.twist_mode = "MINIMUM"
        sp = cu.splines.new("NURBS"); sp.points.add(len(pts) - 1); sp.use_endpoint_u = True; sp.order_u = 3
        for i, q in enumerate(pts): sp.points[i].co = (q.x, q.y, q.z, 1); sp.points[i].radius = 1.0 - 0.75 * i / (len(pts) - 1)
        so = bpy.data.objects.new("strand", cu); bpy.context.scene.collection.objects.link(so); cu.materials.append(hair)
        _bone_obj(so, arm, "head")

def _stitches(arm, mat, J, bare=True, shoulders=True):
    def ring(loc, r, bone, rot=(0, 0, 0), sc=(1, 1, 1)):
        bpy.ops.mesh.primitive_torus_add(location=loc, major_radius=r, minor_radius=0.05, rotation=rot)
        o = bpy.context.active_object; o.scale = sc; o.data.materials.append(mat); _bone_obj(o, arm, bone)
    n, nt = J["neck"]; ring(n.lerp(nt, 0.45), 0.6, "neck")
    for sd in "lr":
        h, t = J["fa_" + sd]; ring(h.lerp(t, 0.15), 0.42, "fa_" + sd)
    if bare:  # shoulder grafts + sternum seam read on the bare chest
        for sd, sx in ((("l", 1), ("r", -1)) if shoulders else ()):
            h, t = J["ua_" + sd]; ring(h.lerp(t, 0.02), 0.6, "ua_" + sd, (0, sx * 1.3, 0))
        c, ct = J["chest"]
        bpy.ops.mesh.primitive_cylinder_add(radius=0.035, depth=2.6, location=(0, c.y - 1.02, (c.z + ct.z) / 2))
        o = bpy.context.active_object; o.rotation_euler = (0.12, 0, 0); o.data.materials.append(mat); _bone_obj(o, arm, "chest")

def pose_idle(r, t):
    """Upright contrapposto, like a statue: weight on the right leg, hips and shoulders counter-tilted, head up, slow breath."""
    b = sin(t)
    r.r("hips", y=-2, z=-6); r.r("spine", y=1); r.r("chest", x=-2 + 1.5 * b, y=2, z=8); r.r("neck", x=-4); r.r("head", x=-3, z=-12 + 2 * b)
    r.r("th_r", y=-3); r.r("sn_r", x=2); r.r("th_l", x=-10, y=8, z=-10); r.r("sn_l", x=18); r.r("ft_l", x=-6)
    r.r("ua_r", x=-1 + b, y=-2); r.r("fa_r", x=-5)
    r.r("ua_l", x=3 + b, y=2); r.r("fa_l", x=-9)
    r.t("hips", x=0.03, z=-0.01 * (b + 1))

def pose_walk(r, t):
    """Upright, long purposeful stride; chest proud, counter-swinging arms."""
    s1 = sin(t)
    r.t("hips", z=-0.035 * abs(sin(t, 1, 0.25)) - 0.01); r.r("hips", z=7 * s1); r.r("chest", z=-11 * s1, x=-2); r.r("head", z=4 * s1)
    for s, sg in (("l", 1), ("r", -1)):
        sw = sg * s1
        r.r("th_" + s, x=-30 * sw); r.r("sn_" + s, x=max(0, 48 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 4); r.r("ft_" + s, x=-8 * sw)
        r.r("ua_" + s, x=20 * sw, y=sg * 2); r.r("fa_" + s, x=-10 - 8 * max(0, -sw))

def pose_attack(r, t):
    """Fast right cross: load (frames 0-2), snap through (3-4, impact on 4), recover (5-9)."""
    if t < 0.25: k = t / 0.25; w, s = k * k * (3 - 2 * k), 0
    elif t < 0.4: k = (t - 0.25) / 0.15; w, s = 1 - k, k
    else: k = (t - 0.4) / 0.6; w, s = 0, (1 - k) ** 2
    r.r("hips", z=18 * w - 28 * s); r.r("spine", z=8 * w - 12 * s); r.r("chest", x=4 + 10 * s, z=14 * w - 22 * s)
    r.r("ua_r", x=-55 * w - 88 * s, y=-10 * w + 8 * s, z=-25 * w); r.r("fa_r", x=-120 * w - 15 * s)        # rear hand fires
    r.r("ua_l", x=-50 + 20 * s, y=-10); r.r("fa_l", x=-110 + 10 * s)                                     # lead hand guards
    r.r("th_l", x=-24 - 14 * s); r.r("sn_l", x=20 + 6 * s); r.r("th_r", x=10 + 14 * s); r.r("sn_r", x=14)
    r.r("ft_r", x=-12 * s); r.t("hips", y=-0.18 * s, z=-0.06 - 0.03 * s); r.r("head", x=6 * s)

def _ease(a): a = min(1, max(0, a)); return a * a * (3 - 2 * a)

def pose_lunge(r, t):
    """Shoulder-first charge: deep forward lean, driving legs, lead shoulder and fist forward (loops while dashing)."""
    s1 = sin(t)
    r.r("hips", z=-12); r.r("spine", x=18); r.r("chest", x=16, z=-14); r.r("head", x=-26); r.t("hips", z=-0.14 - 0.04 * abs(s1))
    for sd, sg in (("l", 1), ("r", -1)):
        sw = sg * s1
        r.r("th_" + sd, x=-38 * sw - 12); r.r("sn_" + sd, x=max(0, 60 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 15)
    r.r("ua_l", x=-60, y=-15); r.r("fa_l", x=-40); r.r("ua_r", x=30, y=10); r.r("fa_r", x=-70)

def pose_grab(r, t):
    """Lunge-reach with both hands, clamp on (frame 3), haul the victim up to chest height."""
    reach = _ease(t / 0.35) if t < 0.35 else 1 - 0.6 * _ease((t - 0.35) / 0.65)
    lift = _ease((t - 0.35) / 0.65)
    r.r("chest", x=10 + 20 * reach - 12 * lift); r.r("hips", x=8 * reach); r.r("head", x=-8 * reach)
    r.r("th_l", x=-30 * reach); r.r("sn_l", x=25 * reach); r.r("th_r", x=10 * reach); r.r("sn_r", x=15)
    r.t("hips", z=-0.08 * reach, y=-0.12 * reach)
    for sd, sx in (("l", 1), ("r", -1)):
        r.r("ua_" + sd, x=-75 * reach - 15 * lift, y=sx * -12); r.r("fa_" + sd, x=-15 - 60 * lift)

def pose_throw(r, t):
    """Two-handed heave: hoist over the right shoulder, twist, hurl forward (release on frame 5)."""
    w = _ease(t / 0.5) if t < 0.5 else 0; s = _ease((t - 0.5) / 0.2) if t >= 0.5 else 0
    if t > 0.7: s = 1 - 0.7 * _ease((t - 0.7) / 0.3)
    r.r("hips", z=20 * w - 25 * s); r.r("chest", x=-12 * w + 28 * s, z=20 * w - 25 * s); r.r("head", x=6 * s)
    for sd in "lr":
        r.r("ua_" + sd, x=-160 * w - 70 * s, y=(-20 if sd == "l" else 10) * w); r.r("fa_" + sd, x=-60 * w - 10 * s)
    r.r("th_l", x=-28 * s); r.r("sn_l", x=20 * s); r.r("th_r", x=8 * w + 12 * s); r.r("sn_r", x=10 + 10 * w)
    r.t("hips", z=-0.05 * w - 0.08 * s, y=-0.12 * s)

def pose_hit(r, t):
    """Flinch: snapped back at the chest and head, arms jolted, then settle."""
    k = [0.0, 1.0, 0.6, 0.2][min(3, int(t * 4))]
    r.r("chest", x=-16 * k, z=6 * k); r.r("head", x=-24 * k, z=-10 * k); r.r("hips", x=-5 * k); r.t("hips", y=0.06 * k, z=-0.03 * k)
    r.r("ua_l", x=10 * k, y=20 * k); r.r("fa_l", x=-30 * k); r.r("ua_r", x=15 * k, y=-25 * k); r.r("fa_r", x=-20 * k)
    r.r("th_l", x=-8 * k); r.r("sn_l", x=12 * k)

def pose_death(r, t):
    """Knees give out, he drops to kneel, then pitches forward face-down. Last frame holds as the corpse."""
    a = _ease(t / 0.4); b = _ease((t - 0.4) / 0.5)
    r.r("hips", x=68 * b, z=8 * a); r.t("hips", z=-0.55 * a - 0.35 * b, y=0.3 * a + 0.1 * b)
    r.r("chest", x=-10 * a + 15 * b); r.r("head", x=20 * a - 45 * b, z=15 * a)
    for sd, sx in (("l", 1), ("r", -1)):
        r.r("th_" + sd, x=-15 * a - 75 * b, y=sx * 8 * a); r.r("sn_" + sd, x=100 * a + 30 * b); r.r("ft_" + sd, x=30 * a)
        r.r("ua_" + sd, x=20 * a - 95 * b, y=sx * (-10 * a - 35 * b)); r.r("fa_" + sd, x=-20 * a - 20 * b)

def pose_discharge(r, t):
    """Galvanic burst: crouch and gather, then explode upright, arms flung wide, head back (release on frame 4)."""
    g = _ease(t / 0.4) * (1 - _ease((t - 0.4) / 0.12)); b = _ease((t - 0.4) / 0.12) * (1 - 0.7 * _ease((t - 0.65) / 0.35))
    r.t("hips", z=-0.2 * g + 0.03 * b); r.r("chest", x=25 * g - 15 * b); r.r("head", x=15 * g - 30 * b)
    for sd, sx in (("l", 1), ("r", -1)):
        r.r("ua_" + sd, x=-30 * g - 20 * b, y=sx * (-20 * g + 85 * b)); r.r("fa_" + sd, x=-90 * g - 10 * b)
        r.r("th_" + sd, x=-40 * g, y=sx * (6 * g + 12 * b)); r.r("sn_" + sd, x=60 * g)
