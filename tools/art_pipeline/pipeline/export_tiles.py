"""Copy tile-set sheets (1 frame, 1 direction) to <dest>/<biome>/<name>.png plus <biome>.json index.
python3 export_tiles.py <sheets_dir> <dest_dir> <biome> <asset_id> [<asset_id> ...]"""
import sys, os, json, shutil
src, dest, biome, ids = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
out = os.path.join(dest, biome); os.makedirs(out, exist_ok=True); index = {}
for aid in ids:
    for f in sorted(os.listdir(os.path.join(src, aid))):
        if not f.endswith(".json"): continue
        m = json.load(open(os.path.join(src, aid, f))); n = m["anim"]
        shutil.copy(os.path.join(src, aid, n + ".png"), os.path.join(out, n + ".png"))
        kind = "floor" if n.startswith("floor") or n.startswith("chasm") else ("wall" if n.split("_")[0] in ("wall", "niche", "torch", "corner", "door") else "prop")
        index[n] = dict(kind=kind, size=[m["frame_w"], m["frame_h"]], pivot=m["pivot"])
json.dump(dict(biome=biome, tile_px=[128, 64], note="pivot = pixel of the tile centre on the ground; nw = left back edge, ne = right back edge",
               tiles=index), open(os.path.join(out, biome + ".json"), "w"), indent=1)
print("TILES", biome, len(index))
