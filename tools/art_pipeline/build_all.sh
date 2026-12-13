#!/bin/sh
# Render every asset and pack sheets. Usage: art/build_all.sh <out_sheets_dir> [--quick]
set -e
HERE=$(cd "$(dirname "$0")" && pwd); OUT=${1:-$HERE/../../art/sprites}; TMP=$(mktemp -d)
for a in $(ls "$HERE/assets" | grep -v '^_' | sed 's/\.py$//'); do
  blender -b -P "$HERE/pipeline/sprite_render.py" -- "$a" "$TMP" $2 > "$TMP/$a.log" 2>&1 || { tail -20 "$TMP/$a.log"; exit 1; }
  python3 "$HERE/pipeline/pack_sheets.py" "$TMP" "$a" "$OUT"
done
python3 "$HERE/pipeline/preview.py" "$OUT" "$HERE/../../art/preview/preview.png"
