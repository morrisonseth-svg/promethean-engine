"""Render one asset to per-frame PNGs.
blender -b -P art/pipeline/sprite_render.py -- <asset_id> <out_dir> [--quick] [--anim NAME]
Writes <out_dir>/<asset_id>/<anim>/<DIR>_<frame>.png plus spec.json; pack_sheets.py builds sheets."""
import bpy, sys, os, json, importlib, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "assets")]
import rig

argv = sys.argv[sys.argv.index("--") + 1:]
asset_id, out = argv[0], argv[1]
quick = "--quick" in argv
only = argv[argv.index("--anim") + 1] if "--anim" in argv else None
if quick: rig.CFG["samples"] = 8
if "--ss" in argv: rig.CFG["supersample"] = int(argv[argv.index("--ss") + 1])
only_dirs = argv[argv.index("--dirs") + 1].split(",") if "--dirs" in argv else None
normals = "--normals" in argv
if "--hd" in argv: rig.CFG.update(frame=256, ppm=80.0, pivot=(128, 224))
max_frames = int(argv[argv.index("--frames") + 1]) if "--frames" in argv else None

mod = importlib.import_module(asset_id)
if "frame_wh" in mod.SPEC: rig.CFG["frame_wh"] = tuple(mod.SPEC["frame_wh"])
if "pivot" in mod.SPEC: rig.CFG["pivot"] = tuple(mod.SPEC["pivot"])
sc = rig.reset()
def _normal_mat():  # camera-space normal map (OpenGL / Godot convention), for 2D dynamic lights
    m = bpy.data.materials.new("nrm"); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.remove(N["Principled BSDF"])
    g = N.new("ShaderNodeNewGeometry"); vt = N.new("ShaderNodeVectorTransform"); vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "CAMERA"
    mp = N.new("ShaderNodeVectorMath"); mp.operation = "MULTIPLY_ADD"; mp.inputs[1].default_value = (0.5, 0.5, -0.5); mp.inputs[2].default_value = (0.5, 0.5, 0.5)
    em = N.new("ShaderNodeEmission"); nt.links.new(g.outputs["Normal"], vt.inputs[0]); nt.links.new(vt.outputs[0], mp.inputs[0])
    nt.links.new(mp.outputs[0], em.inputs[0]); nt.links.new(em.outputs[0], N["Material Output"].inputs[0]); return m
def render(path):
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    if not normals: return
    vl = sc.view_layers[0]; vt, lk, sm = sc.view_settings.view_transform, sc.view_settings.look, sc.cycles.samples
    vl.material_override = NRM; sc.view_settings.view_transform = "Raw"; sc.view_settings.look = "None"; sc.cycles.samples = 4
    sc.render.filepath = path[:-4] + "_n.png"; bpy.ops.render.render(write_still=True)
    vl.material_override = None; sc.view_settings.view_transform = vt; sc.view_settings.look = lk; sc.cycles.samples = sm
NRM = _normal_mat() if normals else None
r = mod.build()
spec = mod.SPEC
dirs = rig.DIRS if spec.get("directions", 8) == 8 else ["S"]
os.makedirs(os.path.join(out, asset_id), exist_ok=True)
for name, a in spec["anims"].items():
    if only and name != only: continue
    d = os.path.join(out, asset_id, name); os.makedirs(d, exist_ok=True)
    for di, dn in enumerate(dirs):
        if only_dirs and dn not in only_dirs: continue
        r.root.rotation_euler.z = rig.dir_yaw(di) + math.radians(spec.get("yaw_offset", 0))
        for f in range(min(a["frames"], max_frames or 999)):
            r.reset()
            getattr(mod, "pose_" + name)(r, f / a["frames"])
            render(os.path.join(d, "%s_%02d.png" % (dn, f)))
meta = dict(id=asset_id, frame=rig.CFG["frame"], frame_wh=rig.CFG.get("frame_wh", (rig.CFG["frame"],) * 2), pivot=rig.CFG["pivot"], ppm=rig.CFG["ppm"],
            supersample=rig.CFG["supersample"], normals=normals, directions=dirs, anims=spec["anims"])
json.dump(meta, open(os.path.join(out, asset_id, "spec.json"), "w"), indent=1)
print("RENDERED", asset_id)
