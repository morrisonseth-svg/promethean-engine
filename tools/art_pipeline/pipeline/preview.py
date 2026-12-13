"""Build a preview board + animated GIF from packed sheets. python3 preview.py <sheets_dir> <out.png>"""
import sys, os, json, random
from PIL import Image, ImageDraw
D, OUT = sys.argv[1], sys.argv[2]
F = 128
def frame(aid, anim, d, f):
    meta = json.load(open(f"{D}/{aid}/{anim}.json")); s = Image.open(f"{D}/{aid}/{anim}.png")
    r = meta["directions"].index(d) if d in meta["directions"] else 0
    return s.crop((f * F, r * F, f * F + F, r * F + F))
def floor(w, h, seed=2):
    random.seed(seed); im = Image.new("RGBA", (w, h), (12, 11, 10, 255)); dr = ImageDraw.Draw(im)
    for gy in range(-2, h // 32 + 2):
        for gx in range(-2, w // 128 + 2):
            cx = gx * 128 + (64 if gy % 2 else 0); cy = gy * 32; v = random.randint(30, 46)
            dr.polygon([(cx, cy - 31), (cx + 63, cy), (cx, cy + 31), (cx - 63, cy)], fill=(v, v - 3, v - 7, 255))
    # torch-light falloff
    m = Image.new("L", (w, h), 0); md = ImageDraw.Draw(m)
    for i in range(40, 0, -1): md.ellipse([w/2 - i*14, h/2 - i*8, w/2 + i*14, h/2 + i*8], fill=int(255 * (1 - i / 40) ** 0.6))
    dark = Image.new("RGBA", (w, h), (0, 0, 0, 255)); return Image.composite(im, dark, m)
W, H = 1024, 560
scene = floor(W, H)
place = [("coffin", "idle", "S", 0, 300, 250), ("barrel", "idle", "S", 0, 700, 200), ("barrel", "idle", "S", 0, 745, 228),
         ("twitcher", "attack", "SW", 4, 640, 330), ("stitchhound", "walk", "W", 2, 420, 390),
         ("creature", "attack", "SE", 4, 520, 300)]
for aid, an, d, f, x, y in sorted(place, key=lambda p: p[5]):
    if os.path.exists(f"{D}/{aid}/{an}.png"): scene.alpha_composite(frame(aid, an, d, f), (x - 64, y - 112))
scene = scene.resize((W, H), Image.NEAREST)
# direction strips (2x nearest) for each character
chars = [a for a in ("creature", "twitcher", "stitchhound") if os.path.exists(f"{D}/{a}/walk.png")]
strip = Image.new("RGBA", (W, 128 * len(chars) * 1), (28, 26, 24, 255))
for ci, a in enumerate(chars):
    for i, d in enumerate(["S", "SW", "W", "NW", "N", "NE", "E", "SE"]):
        strip.alpha_composite(frame(a, "walk", d, 1), (i * 128, ci * 128))
board = Image.new("RGBA", (W, H + strip.height), (0, 0, 0, 255)); board.paste(scene, (0, 0)); board.paste(strip, (0, H))
board.save(OUT)
# GIF: each character plays idle, walk, attack in all 8 dirs at 2x
frames = []
for a in chars:
    for an in ("idle", "walk", "attack"):
        m = json.load(open(f"{D}/{a}/{an}.json"))
        for rep in range(2 if an != "attack" else 1):
            for f in range(m["frames"]):
                g = Image.new("RGBA", (F * 8, F), (28, 26, 24, 255))
                for i, d in enumerate(m["directions"]): g.alpha_composite(frame(a, an, d, f), (i * F, 0))
                frames.append(g.convert("RGB").resize((F * 8, F), Image.NEAREST))
frames[0].save(OUT.replace(".png", ".gif"), save_all=True, append_images=frames[1:], duration=90, loop=0)
print("PREVIEW", OUT)
# 3x close-up of the hero frames
picks = [("creature", "idle", "S", 0), ("creature", "walk", "SW", 2), ("creature", "attack", "SE", 3), ("creature", "attack", "SE", 5),
         ("twitcher", "idle", "SW", 0), ("twitcher", "attack", "SE", 4), ("stitchhound", "attack", "SW", 5)]
cu = Image.new("RGBA", (F * len(picks), F), (24, 22, 20, 255))
for i, p in enumerate(picks):
    if os.path.exists(f"{D}/{p[0]}/{p[1]}.png"): cu.alpha_composite(frame(*p), (i * F, 0))
cu.crop((0, 8, cu.width, F)).resize((cu.width * 2, (F - 8) * 2), Image.NEAREST).save(OUT.replace(".png", "_closeup.png"))
