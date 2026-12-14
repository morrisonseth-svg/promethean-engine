"""Pack rendered frames into sprite sheets (rows = directions, cols = frames) + JSON sidecar.
python3 pack_sheets.py <render_dir> <asset_id> <dest_dir> [--colors N]"""
import sys, os, json
from PIL import Image, ImageFilter
src, aid, dest = sys.argv[1], sys.argv[2], sys.argv[3]
colors = int(sys.argv[sys.argv.index("--colors") + 1]) if "--colors" in sys.argv else 0
spec = json.load(open(os.path.join(src, aid, "spec.json")))
F, dirs = spec["frame"], spec["directions"]
FW, FH = spec.get("frame_wh", (F, F))
os.makedirs(os.path.join(dest, aid), exist_ok=True)
for name, a in spec["anims"].items():
    if not os.path.isdir(os.path.join(src, aid, name)): continue
    n = a["frames"]
    def build(sfx, sharpen):
        sh = Image.new("RGBA", (FW * n, FH * len(dirs)))
        for di, d in enumerate(dirs):
            for f in range(n):
                im = Image.open(os.path.join(src, aid, name, "%s_%02d%s.png" % (d, f, sfx))).convert("RGBA").resize((FW, FH), Image.LANCZOS)
                if sharpen: im = im.filter(ImageFilter.UnsharpMask(radius=1, percent=70, threshold=2))
                sh.paste(im, (f * FW, di * FH))
        return sh
    sheet = build("", True)
    if spec.get("normals"): build("_n", False).save(os.path.join(dest, aid, name + "_n.png"), optimize=True)
    if colors:  # optional era-style palette crush, keeps alpha
        a_ch = sheet.getchannel("A").point(lambda v: 255 if v > 96 else 0)
        sheet = sheet.convert("RGB").quantize(colors, dither=Image.Dither.NONE).convert("RGBA"); sheet.putalpha(a_ch)
    sheet.save(os.path.join(dest, aid, name + ".png"), optimize=True)
    json.dump(dict(id=aid, anim=name, frame_w=FW, frame_h=FH, frames=n, fps=a["fps"], loop=a["loop"],
                   pivot=spec["pivot"], directions=dirs, hit_frame=a.get("hit_frame"), ppm=spec["ppm"]),
              open(os.path.join(dest, aid, name + ".json"), "w"), indent=1)
print("PACKED", aid)
