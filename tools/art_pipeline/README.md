# Art pipeline (Blender → 8-direction isometric sprite sheets)

Everything is code: each asset is a Python file in `assets/` that builds the model from primitives and defines `pose_<anim>(rig, t)` for t in [0,1). No hand-made Blender files.

## Run
Needs Blender 4.x (`apt install blender` on Linux) and Python 3 with Pillow.
```
tools/art_pipeline/build_all.sh            # all assets -> art/sprites/, preview -> art/preview/
tools/art_pipeline/build_all.sh "" --quick # fewer samples, for iteration
blender -b -P pipeline/sprite_render.py -- creature /tmp/r --anim walk   # one anim
python3 pipeline/pack_sheets.py /tmp/r creature art/sprites [--colors 64]
```
About 2.5 minutes for everything on 4 CPU cores (Cycles, CPU only).

## Format (agreed with gameplay)
- Orthographic 2:1 isometric camera, 30° elevation, 40 px per metre. Floor tile 128x64 px.
- Frames 128x128, feet pivot at (64,112). Creature is ~90 px tall.
- One PNG per animation: rows = directions S, SW, W, NW, N, NE, E, SE; columns = frames.
- Sidecar `<anim>.json`: frame_w/h, frames, fps, loop, pivot, directions, hit_frame.
- Lighting is fixed in screen space (warm key upper-left, cold rim), so all sprites match.
- Godot: `art/sprite_loader.gd` builds SpriteFrames at runtime (`walk_SW` etc.).

## Add an asset
Copy `assets/barrel.py` (prop) or `assets/twitcher.py` (humanoid via `_humanoid.py`), set `SPEC`, write the pose functions, run the build. Grafts are meant to be runtime overlays/glows in Godot, not new sheets.

## Humanoids on the MakeHuman base (Dec 13 quality pass)
`pipeline/mhrig.py` imports the CC0 MakeHuman base mesh, builds a skeleton from its joint helpers, auto-weights it,
re-proportions it (pose-bone scale, baked to rest) and drops the arms from A-pose. Clothes are shells of the body
pushed out along normals (`creature._shell`). `assets/creature.py` and `assets/twitcher.py` show the pattern.
`_humanoid.py` (primitive mannequin) is kept for quick blockouts. Stitch-hound is still primitive-built.
