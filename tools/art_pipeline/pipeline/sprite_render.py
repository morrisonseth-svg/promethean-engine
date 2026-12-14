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
max_frames = int(argv[argv.index("--frames") + 1]) if "--frames" in argv else None

mod = importlib.import_module(asset_id)
if "frame_wh" in mod.SPEC: rig.CFG["frame_wh"] = tuple(mod.SPEC["frame_wh"])
if "pivot" in mod.SPEC: rig.CFG["pivot"] = tuple(mod.SPEC["pivot"])
sc = rig.reset()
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
            sc.render.filepath = os.path.join(d, "%s_%02d.png" % (dn, f))
            bpy.ops.render.render(write_still=True)
meta = dict(id=asset_id, frame=rig.CFG["frame"], frame_wh=rig.CFG.get("frame_wh", (rig.CFG["frame"],) * 2), pivot=rig.CFG["pivot"], ppm=rig.CFG["ppm"],
            supersample=rig.CFG["supersample"], directions=dirs, anims=spec["anims"])
json.dump(meta, open(os.path.join(out, asset_id, "spec.json"), "w"), indent=1)
print("RENDERED", asset_id)
