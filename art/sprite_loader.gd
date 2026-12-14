class_name SpriteLoader
## Builds SpriteFrames at runtime from sheets made by tools/art_pipeline.
## Animation names are "<anim>_<DIR>", e.g. "walk_SW". Props have only "_S".
## Export note: add "*.json" to the export preset's include_filter so the sidecars ship.

const DIRS := ["S", "SW", "W", "NW", "N", "NE", "E", "SE"]
const ROOT := "res://art/sprites/"
static var _cache := {}
static var _pivots := {}

## Returns SpriteFrames for an asset id (folder name under res://art/sprites/).
static func frames_for(id: String) -> SpriteFrames:
	if _cache.has(id):
		return _cache[id]
	var sf := SpriteFrames.new()
	sf.remove_animation("default")
	var dir := DirAccess.open(ROOT + id)
	if dir == null:
		push_error("SpriteLoader: no sprites for %s" % id)
		return sf
	for f in dir.get_files():
		if not f.ends_with(".json"):
			continue
		var meta: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(ROOT + id + "/" + f))
		var tex: Texture2D = load(ROOT + id + "/" + meta.anim + ".png")
		_pivots[id] = Vector2(float(meta.frame_w) / 2.0 - float(meta.pivot[0]), float(meta.frame_h) / 2.0 - float(meta.pivot[1]))
		var w := int(meta.frame_w)
		var h := int(meta.frame_h)
		for r in meta.directions.size():
			var name := "%s_%s" % [meta.anim, meta.directions[r]]
			sf.add_animation(name)
			sf.set_animation_speed(name, float(meta.fps))
			sf.set_animation_loop(name, bool(meta.loop))
			for c in int(meta.frames):
				var at := AtlasTexture.new()
				at.atlas = tex
				at.region = Rect2(c * w, r * h, w, h)
				sf.add_frame(name, at)
	_cache[id] = sf
	return sf

## Offset that puts the sprite's feet pivot on the node origin (AnimatedSprite2D is centered).
static func pivot_offset(id: String) -> Vector2:
	if not _pivots.has(id):
		frames_for(id)
	return _pivots.get(id, Vector2(0, -48))

## Screen-space vector to one of the 8 direction names.
static func dir_name(v: Vector2) -> String:
	if v == Vector2.ZERO:
		return "S"
	var i := int(round((rad_to_deg(v.angle()) - 90.0) / 45.0))
	return DIRS[posmod(i, 8)]

## Example: sprite.play(SpriteLoader.anim("walk", velocity))
static func anim(base: String, facing: Vector2) -> String:
	return "%s_%s" % [base, dir_name(facing)]
