"""Composite a rendered room the way the game layers it: backdrop, y-sorted pieces (closed doors optional), foreground.
python3 room_preview.py <room_dir> <out.png> [--closed 0,2] [--actor sprite.png x y] [--dots]"""
import sys, json, os
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; a = sys.argv
m = json.load(open(os.path.join(d, "room.json"))); im = Image.open(os.path.join(d, m["backdrop"])).convert("RGBA")
closed = [int(x) for x in a[a.index("--closed") + 1].split(",")] if "--closed" in a else []
layers = [(p["sort_y"], Image.open(os.path.join(d, p["image"])).convert("RGBA"), tuple(p["pos"])) for p in m["pieces"]
          if p["closed_for_door"] is None or p["closed_for_door"] in closed]
if "--actor" in a:
    i = a.index("--actor"); s = Image.open(a[i + 1]).convert("RGBA"); x, y = float(a[i + 2]), float(a[i + 3])
    layers.append((y, s, (int(x - s.width / 2), int(y - s.height * 0.875))))
for _, s, pos in sorted(layers, key=lambda t: t[0]): im.alpha_composite(s, pos)
if m.get("foreground"): im.alpha_composite(Image.open(os.path.join(d, m["foreground"])).convert("RGBA"))
bg = Image.new("RGBA", im.size, (6, 6, 9, 255)); bg.alpha_composite(im)
if "--dots" in a:
    dr = ImageDraw.Draw(bg)
    dr.polygon([tuple(p) for p in m["floor_polygon"]], outline=(0, 255, 0))
    for p in m["pieces"]: dr.polygon([tuple(q) for q in p["collision"]], outline=(255, 60, 60))
    for p in m["spawn_points"]: dr.ellipse((p[0] - 2, p[1] - 2, p[0] + 2, p[1] + 2), fill=(255, 255, 0))
    for dd in m["door_slots"]: dr.ellipse((dd["pos"][0] - 5, dd["pos"][1] - 5, dd["pos"][0] + 5, dd["pos"][1] + 5), outline=(0, 200, 255), width=2)
    for l in m["lights"]: dr.ellipse((l["pos"][0] - 3, l["pos"][1] - l["height_px"] - 3, l["pos"][0] + 3, l["pos"][1] - l["height_px"] + 3), fill=(255, 150, 0))
bg.convert("RGB").save(out)
