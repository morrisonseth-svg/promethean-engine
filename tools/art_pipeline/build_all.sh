#!/bin/sh
# Render every asset, pack sheets, export tiles. Usage: build_all.sh <out_dir> [--quick]
HERE=$(cd "$(dirname "$0")" && pwd); OUT=${1:-$HERE/../../art}; TMP=$(mktemp -d)
mkdir -p "$OUT/sprites" "$OUT/tiles" "$OUT/preview"
for a in $(ls "$HERE/assets" | grep -v '^_' | sed 's/\.py$//'); do
  blender -b -P "$HERE/pipeline/sprite_render.py" -- "$a" "$TMP" $2 > "$TMP/$a.log" 2>&1 || { echo "FAILED $a"; tail -5 "$TMP/$a.log"; continue; }
  python3 "$HERE/pipeline/pack_sheets.py" "$TMP" "$a" "$TMP/sheets" >/dev/null
  case $a in crypt_*|*_floor|*_wall) ;; *) rm -rf "$OUT/sprites/$a"; cp -r "$TMP/sheets/$a" "$OUT/sprites/";; esac
  echo "done $a"
done
python3 "$HERE/pipeline/export_tiles.py" "$TMP/sheets" "$OUT/tiles" ingolstadt crypt_floor crypt_wall crypt_extra
for b in rhine leipzig forest baltic_port orkney; do python3 "$HERE/pipeline/export_tiles.py" "$TMP/sheets" "$OUT/tiles" $b ${b}_floor ${b}_wall; done
python3 "$HERE/pipeline/preview.py" "$OUT/sprites" "$OUT/preview/preview.png"
