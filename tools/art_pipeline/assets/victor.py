"""Victor Frankenstein, Act 1 boss (Ingolstadt): crazed young scientist. Wild unkempt brown hair, shirt sleeves rolled,
blood-stained leather apron, dark waistcoat, and a galvanic rod crackling blue in his right hand."""
import bpy, rig, _enemy as E
from rig import sin
SPEC = dict(anims={"idle": dict(frames=8, fps=10, loop=True), "walk": dict(frames=8, fps=12, loop=True),
                   "slash": dict(frames=12, fps=16, loop=False, hit_frame=8),        # 0.45 s wind-up
                   "rod_beam": dict(frames=10, fps=12, loop=False, hit_frame=9),     # 0.8 s wind-up
                   "rod_beam_loop": dict(frames=6, fps=12, loop=True),               # channel, loop 1.2 s
                   "summon": dict(frames=8, fps=12, loop=False, hit_frame=7),        # 0.6 s
                   "limp": dict(frames=8, fps=9, loop=True), **E.ANIMS_HD})
def build():
    m = rig.mat
    skin = m("vi_skin", (0.42, 0.33, 0.26), rough=0.5, noise=0.2)
    shirt = m("vi_shirt", (0.45, 0.43, 0.38), rough=0.9, noise=0.4)
    vest = m("vi_vest", (0.05, 0.06, 0.08), rough=0.7, noise=0.3)
    apron = m("vi_apron", (0.09, 0.045, 0.025), rough=0.55, noise=0.7)
    pants = m("vi_pants", (0.06, 0.055, 0.05), rough=0.85)
    hair = m("vi_hair", (0.09, 0.05, 0.03), rough=0.6)
    brass = m("vi_brass", (0.5, 0.36, 0.14), rough=0.35, metal=1)
    arc = m("vi_arc", (0.4, 0.7, 1.0), emit=((0.5, 0.8, 1.0), 25.0))
    def extras(arm, body, B):
        C = E.C
        C._shell(body, "shirt", shirt, 0.05, {"hips", "spine", "chest", "sh_l", "sh_r", "ua_l", "ua_r", "neck"}, 0.5)
        C._shell(body, "vest", vest, 0.09, {"spine", "chest"}, 0.6, solid=0.03)
        a = C._shell(body, "apron", apron, 0.14, {"hips", "spine", "th_l", "th_r"}, 0.3, solid=0.02)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(a.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -0.25 or v.co.z < B["sn_l"][0].z - 0.3], context="VERTS"); bm.to_mesh(a.data); bm.free()
        C._shell(body, "boots", m("vi_boot", (0.03, 0.025, 0.02), rough=0.4), 0.08, {"sn_l", "sn_r", "ft_l", "ft_r"}, 0.45)
        C._hair(arm, hair, body, length=(0.35, 0.7), wild=0.8, under=False)
        h, t = B["hand_r"]  # galvanic rod gripped in the right hand
        d = (t - h).normalized()
        bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=5.0, vertices=8, location=h + d * 0.3)
        o = bpy.context.active_object; o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(brass)
        C._bone_obj(o, arm, "hand_r")
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.22, location=h + d * 3.1); o = bpy.context.active_object
        o.data.materials.append(arc); C._bone_obj(o, arm, "hand_r")
        h, t = B["hand_l"]; d = (t - h).normalized()  # bone saw / amputation knife in the left hand
        steel = m("vi_steel", (0.6, 0.6, 0.62), rough=0.2, metal=1)
        bpy.ops.mesh.primitive_cube_add(location=h + d * 1.4, scale=(0.03, 0.14, 0.9)); o = bpy.context.active_object
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); o.data.materials.append(steel); C._bone_obj(o, arm, "hand_l")
    return E.build(1.85, skin, targets=[("caucasian-male-young.target", 1.0), ("universal-male-young-averagemuscle-minweight.target", 0.0)],
                   rest={"fa_r": dict(x=-30)}, scales={"head": (0.95, 0.95, 0.95)}, pants=pants, push_pants=0.05, extras=extras, fists=("r", "l"))
def pose_idle(r, t):  # agitated: head twitches, rod hand tremors
    b = sin(t); r.r("chest", x=6 + 2 * b); r.r("head", x=-6, z=15 * sin(t, 2) * 0.5 + 6 * sin(t, 3))
    r.r("ua_r", x=-25, y=-8); r.r("fa_r", x=-45 + 6 * sin(t, 4)); r.r("ua_l", x=-10 + 4 * b, y=10); r.r("fa_l", x=-50 - 8 * b)
    r.r("th_l", x=-12, y=4); r.r("sn_l", x=16); r.r("th_r", x=4, y=-6); r.r("sn_r", x=8)
def pose_walk(r, t):
    s1 = sin(t); r.t("hips", z=-0.03 * abs(sin(t, 1, 0.25))); r.r("hips", z=6 * s1); r.r("chest", z=-8 * s1, x=10)
    for sd, sg in (("l", 1), ("r", -1)):
        r.r("th_" + sd, x=-28 * sg * s1); r.r("sn_" + sd, x=max(0, 45 * sin(t, 1, 0.25 if sg > 0 else 0.75)) + 4)
    r.r("ua_l", x=-25 * s1, y=8); r.r("fa_l", x=-35); r.r("ua_r", x=-25, y=-8); r.r("fa_r", x=-50)
def _ph(t, a, b): return E._e((t - a) / (b - a)) if t > a else 0
def pose_slash(r, t):  # knife hand cocks back across the body, then a fast backhand slash (frame 8)
    w = _ph(t, 0, 0.6) * (1 - _ph(t, 0.62, 0.7)); s = _ph(t, 0.6, 0.7) * (1 - _ph(t, 0.75, 1.0))
    r.r("hips", z=-15 * w + 20 * s); r.r("chest", x=8 + 8 * s, z=-25 * w + 30 * s)
    r.r("ua_l", x=-60 * w - 70 * s, y=-30 * w + 45 * s, z=-30 * w); r.r("fa_l", x=-100 * w - 10 * s)
    r.r("ua_r", x=-25, y=-8); r.r("fa_r", x=-50); r.r("th_r", x=-22 * s); r.r("sn_r", x=15 * s); r.t("hips", y=-0.12 * s, z=-0.04 * s)
def pose_rod_beam(r, t):  # plants feet, raises the rod overhead as it charges, then levels it at the target
    up = _ph(t, 0, 0.6); lv = _ph(t, 0.7, 1.0)
    r.r("chest", x=-14 * up * (1 - lv) + 8 * lv); r.r("head", x=-20 * up * (1 - lv))
    r.r("ua_r", x=-165 * up * (1 - lv) - 85 * lv, y=-8); r.r("fa_r", x=-10 * up * (1 - lv) - 5 * lv)
    r.r("ua_l", x=-30, y=35 * up); r.r("fa_l", x=-40)
    r.r("th_l", x=-22 * up); r.r("sn_l", x=18 * up); r.r("th_r", x=10 * up); r.t("hips", z=-0.06 * up)
def pose_rod_beam_loop(r, t):  # holding the beam: rod levelled, body shuddering with recoil
    j = sin(t, 3) * 0.5 + sin(t, 5) * 0.5
    r.r("chest", x=8 - 3 * j, z=2 * j); r.r("head", x=-4 * j, z=3 * j)
    r.r("ua_r", x=-85 + 3 * j, y=-8); r.r("fa_r", x=-5 + 2 * j); r.r("ua_l", x=-60, y=-20); r.r("fa_l", x=-70)
    r.r("th_l", x=-22); r.r("sn_l", x=18); r.r("th_r", x=10); r.t("hips", z=-0.06, y=0.02 * j)
def pose_summon(r, t):  # throws both arms up, head back, calling the lightning / unlocking cages
    u = _ph(t, 0, 0.85)
    r.r("chest", x=-18 * u); r.r("head", x=-30 * u); r.r("spine", x=-6 * u)
    for sd, sx in (("l", 1), ("r", -1)): r.r("ua_" + sd, x=-150 * u, y=sx * 35 * u); r.r("fa_" + sd, x=-15 * u)
    r.r("th_l", x=-10 * u); r.r("sn_l", x=10 * u); r.t("hips", z=-0.03 * u)
def pose_limp(r, t):  # wounded: drags the right leg, clutching his side, rod used as a crutch-ish
    s1 = sin(t)
    r.r("hips", z=8 * s1, y=6 + 4 * s1); r.r("chest", x=18, z=-8 * s1, y=-8); r.r("head", x=10, z=6 * s1); r.t("hips", z=-0.06 - 0.04 * abs(s1))
    r.r("th_l", x=-30 * s1); r.r("sn_l", x=max(0, 40 * sin(t, 1, 0.25)) + 8)
    r.r("th_r", x=12 * s1 + 6); r.r("sn_r", x=8); r.r("ft_r", x=20)
    r.r("ua_l", x=-30, y=-25); r.r("fa_l", x=-100); r.r("ua_r", x=-20 + 10 * s1, y=-10); r.r("fa_r", x=-40)
pose_hit = E.pose_hit; pose_death = E.pose_death
