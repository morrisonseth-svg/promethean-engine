"""Rig the CC0 MakeHuman base mesh (thirdparty/makehuman/base.obj) with a simple game skeleton.
Bone names match _humanoid.py joints so pose functions are shared. Rotations are given in model axes
(model faces -Y, +X rot swings a hanging limb backward / tips an upright bone forward)."""
import bpy, os, math
from mathutils import Vector, Quaternion, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
OBJ = os.path.join(HERE, "..", "thirdparty", "makehuman", "base.obj")
BONES = [  # name, head joint, tail joint, parent
    ("hips", "pelvis", "spine-3", None), ("spine", "spine-3", "spine-2", "hips"), ("chest", "spine-2", "neck", "spine"),
    ("neck", "neck", "head", "chest"), ("head", "head", "head-2", "neck")]
for s in "lr":
    BONES += [("sh_" + s, s + "-clavicle", s + "-shoulder", "chest"), ("ua_" + s, s + "-shoulder", s + "-elbow", "sh_" + s),
              ("fa_" + s, s + "-elbow", s + "-hand", "ua_" + s), ("hand_" + s, s + "-hand", s + "-hand-2", "fa_" + s),
              ("th_" + s, s + "-upper-leg", s + "-knee", "hips"), ("sn_" + s, s + "-knee", s + "-ankle", "th_" + s),
              ("ft_" + s, s + "-ankle", s + "-foot-1", "sn_" + s)]
    for f in range(1, 6):
        BONES += [("f%d%s_%s" % (f, seg, s), "%s-finger-%d-%d" % (s, f, i), "%s-finger-%d-%d" % (s, f, i + 1),
                   "hand_" + s if seg == "a" else "f%d%s_%s" % (f, chr(ord(seg) - 1), s)) for i, seg in ((1, "a"), (2, "b"), (3, "c"))]
KEEP = ("body", "helper-tights", "helper-skirt", "helper-hair", "helper-l-eye", "helper-r-eye")

def _sel(objs, active):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = active

def morphed_obj(targets):
    """Write a copy of base.obj with MakeHuman .target offsets applied: targets = [(file, weight)]."""
    off = {}
    for f, w in targets:
        for ln in open(os.path.join(HERE, "..", "thirdparty", "makehuman", "targets", f)):
            if ln[:1].isdigit():
                i, x, y, z = ln.split(); i = int(i); o = off.get(i, (0, 0, 0))
                off[i] = (o[0] + w * float(x), o[1] + w * float(y), o[2] + w * float(z))
    out, vi = [], 0
    for ln in open(OBJ):
        if ln.startswith("v "):
            x, y, z = map(float, ln.split()[1:4]); o = off.get(vi, (0, 0, 0)); vi += 1
            ln = "v %f %f %f\n" % (x + o[0], y + o[1], z + o[2])
        out.append(ln)
    path = "/tmp/mh_morphed_%d.obj" % os.getpid(); open(path, "w").writelines(out); return path

def load(targets=()):
    bpy.ops.wm.obj_import(filepath=morphed_obj(targets) if targets else OBJ, use_split_groups=True)
    J, meshes = {}, {}
    for o in list(bpy.data.objects):
        if o.type != "MESH": continue
        if o.name.startswith("joint-"):
            J[o.name[6:]] = sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices)
            bpy.data.objects.remove(o)
        elif o.name.split(".")[0] in KEEP and o.name.split(".")[0] not in meshes:
            meshes[o.name.split(".")[0]] = o
        else:
            bpy.data.objects.remove(o)
    for o in meshes.values():
        _sel([o], o); bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return J, meshes

def build_armature(J):
    ad = bpy.data.armatures.new("rig"); arm = bpy.data.objects.new("rig", ad)
    bpy.context.scene.collection.objects.link(arm); _sel([arm], arm)
    bpy.ops.object.mode_set(mode="EDIT")
    for n, h, t, p in BONES:
        b = ad.edit_bones.new(n); b.head = J[h]; b.tail = J[t]
        if (b.tail - b.head).length < 0.05: b.tail = b.head + Vector((0, 0, 0.3))
        if p: b.parent = ad.edit_bones[p]; b.use_connect = False
        b.roll = 0
    bpy.ops.object.mode_set(mode="OBJECT")
    return arm

def skin(arm, body, others):
    _sel([body, arm], arm); bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    for o in others:  # copy weights from the body
        o.parent = arm
        dt = o.modifiers.new("dt", "DATA_TRANSFER"); dt.object = body; dt.use_vert_data = True
        dt.data_types_verts = {"VGROUP_WEIGHTS"}; dt.vert_mapping = "POLYINTERP_NEAREST"
        _sel([o], o); bpy.ops.object.datalayout_transfer(modifier="dt"); bpy.ops.object.modifier_apply(modifier="dt")
        m = o.modifiers.new("arm", "ARMATURE"); m.object = arm

def model_rot(arm, name, x=0, y=0, z=0, base=None):
    """Set pose rotation of bone `name` as a rotation about model axes (degrees)."""
    pb = arm.pose.bones[name]; R = arm.data.bones[name].matrix_local.to_3x3()
    Q = Euler((math.radians(x), math.radians(y), math.radians(z))).to_matrix()
    pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (R.inverted() @ Q @ R).to_quaternion()

def axis_rot(arm, name, axis, deg):
    """Rotate bone about an armature-space axis (post-multiplied onto its current pose)."""
    pb = arm.pose.bones[name]; R = arm.data.bones[name].matrix_local.to_3x3()
    Q = Quaternion(Vector(axis).normalized(), math.radians(deg)).to_matrix()
    pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = pb.rotation_quaternion @ (R.inverted() @ Q @ R).to_quaternion()

def fist(arm, side, amount=1.0):
    """Curl fingers of hand `side` into a fist (bake into rest, or call per frame)."""
    B = arm.data.bones
    across = B["f5a_" + side].head_local - B["f2a_" + side].head_local
    for f in range(1, 6):
        for seg, ang in (("a", 25 if f == 1 else 0), ("b", 80), ("c", 80)):
            n = "f%d%s_%s" % (f, seg, side); d = B[n].tail_local - B[n].head_local
            ax = d.cross(across) if f > 1 else d.cross(B["hand_" + side].tail_local - B["hand_" + side].head_local)
            axis_rot(arm, n, ax * (1 if side == "l" else -1), ang * amount)

def model_loc(arm, name, v):
    pb = arm.pose.bones[name]; R = arm.data.bones[name].matrix_local.to_3x3()
    pb.location = R.inverted() @ Vector(v)

def bake_rest(arm, meshes):
    """Apply the current pose to the meshes and make it the new rest pose."""
    for o in meshes:
        _sel([o], o)
        for m in list(o.modifiers):
            if m.type == "ARMATURE": bpy.ops.object.modifier_apply(modifier=m.name)
    _sel([arm], arm); bpy.ops.object.mode_set(mode="POSE")
    bpy.ops.pose.select_all(action="SELECT"); bpy.ops.pose.armature_apply(selected=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    for o in meshes:
        m = o.modifiers.new("arm", "ARMATURE"); m.object = arm

class BoneRig:
    """Same interface as rig.Rig (r, t, reset), driving pose bones. Units for t are metres."""
    def __init__(self, root, arm, scale):
        self.root, self.arm, self.k = root, arm, scale
    def reset(self):
        for pb in self.arm.pose.bones:
            pb.rotation_mode = "QUATERNION"; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    def r(self, name, x=0, y=0, z=0): model_rot(self.arm, name, x, y, z)
    def t(self, name, x=0, y=0, z=0): model_loc(self.arm, name, (x / self.k, y / self.k, z / self.k))

def twist(arm, name, deg):
    pb = arm.pose.bones[name]; pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((0, 1, 0), math.radians(deg))
