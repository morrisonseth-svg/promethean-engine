extends Node
## Audio autoload ("Audio"). Plays SFX and music with no edits needed elsewhere:
## it listens to EventBus and watches the player/enemies/UI for state changes.
## Sounds live in res://audio/sfx/<id>.ogg or <id>_0.ogg, <id>_1.ogg ... (random
## variant). Music lives in res://audio/music/<id>.ogg and loops.
## Gameplay code may also call Audio.sfx(&"id") / Audio.music(&"id") directly.

const SFX_DIR := "res://audio/sfx/"
const MUSIC_DIR := "res://audio/music/"
const POOL := 24
## Per-sound tuning: volume dB, pitch jitter, min seconds between plays.
const TUNE := {
	&"hit_light": [0.0, 0.07, 0.03], &"hit_heavy": [1.5, 0.05, 0.05],
	&"whiff": [-6.0, 0.10, 0.04], &"dash": [-5.0, 0.08, 0.05],
	&"grab": [-3.0, 0.06, 0.05], &"slam": [2.0, 0.04, 0.1],
	&"throw": [-4.0, 0.08, 0.05], &"throw_impact": [0.0, 0.08, 0.05],
	&"hurt": [0.0, 0.05, 0.15], &"player_death": [0.0, 0.0, 1.0],
	&"enemy_death": [-3.0, 0.08, 0.04], &"discharge": [0.0, 0.05, 0.1],
	&"telegraph": [-7.0, 0.04, 0.08], &"telegraph_boss": [-3.0, 0.0, 0.3],
	&"boss_phase": [-2.0, 0.0, 1.0], &"ichor": [-12.0, 0.05, 0.05],
	&"ui_move": [-10.0, 0.04, 0.03], &"ui_select": [-6.0, 0.02, 0.05],
	&"ui_back": [-8.0, 0.02, 0.05], &"creature_step": [-8.0, 0.08, 0.12],
	&"plague_rat_squeak": [-6.0, 0.15, 0.15], &"imp_slash": [-3.0, 0.1, 0.05],
	&"orlok_claw": [0.0, 0.06, 0.05], &"wolf_howl": [-4.0, 0.08, 6.0],
}
## Enemy brain events -> sounds. Key: "<enemy id>:<state or attack>" and, for
## boss fire/recover states, "<boss id>:<state>:<attack id>". Add rows for new content.
const ENEMY_SFX := {
	"drowned_bargeman:hook": &"drowned_bargeman_grapple", "drowned_bargeman:drag": &"drowned_bargeman_drag",
	"river_wraith:phase": &"river_wraith_phase", "river_wraith:attack": &"river_wraith_strike",
	"imp:attack": &"imp_slash",
	"possessed_drinker:recover": &"possessed_drinker_throw", "possessed_drinker:impact": &"bottle_shatter",
	"wolf:attack": &"wolf_bite", "wolf:flank": &"wolf_howl",
	"plague_rat:attack": &"plague_rat_bite", "plague_rat:flank": &"plague_rat_squeak",
	"plague_sailor:attack": &"plague_sailor_miasma",
	"bone_fence:attack": &"bone_fence",
	"baba_yaga_hut:fire:stomp": &"baba_yaga_hut_stomp", "baba_yaga_hut:fire:hop": &"baba_yaga_hut_hop",
	"baba_yaga_hut:recover:hop": &"baba_yaga_hut_land", "baba_yaga_hut:fire:witch_fire": &"baba_yaga_witch_fire",
	"count_orlok:fire:claw": &"orlok_claw", "count_orlok:fire:shadow_step": &"orlok_shadowstep",
	"count_orlok:fire:rats": &"orlok_rat_summon", "count_orlok:staggered": &"orlok_hiss",
	"bride:fire:arc_burst": &"bride_shriek", "bride:fire:spark_beam": &"discharge",
}
const MUSIC_DB := -9.0
const MUSIC_TRIM := {&"boss_loop": -3.0}  ## per-track level match (dB)

var _cache := {}        # id -> Array[AudioStream]
var _last := {}         # id -> last play time (s)
var _players: Array[AudioStreamPlayer] = []
var _next := 0
var _music_a: AudioStreamPlayer
var _music_b: AudioStreamPlayer
var _music_cur: AudioStreamPlayer
var _music_id: StringName = &""
var _watch := {}        # instance_id -> {telegraph, dash, swing, held, slam, step}
var _area_cache := {}  # biome -> music id
var _loops := {}        # key -> AudioStreamPlayer (looping SFX like bride_tether)

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_make_bus("SFX", true)
	_make_bus("Music", false)
	# Duck music under combat SFX so hits punch through (sidechain compressor).
	var duck := AudioEffectCompressor.new()
	duck.sidechain = &"SFX"; duck.threshold = -24.0; duck.ratio = 4.0
	duck.attack_us = 2000.0; duck.release_ms = 180.0
	AudioServer.add_bus_effect(AudioServer.get_bus_index("Music"), duck)
	for i in POOL:
		var p := AudioStreamPlayer.new(); p.bus = &"SFX"; add_child(p); _players.append(p)
	_music_a = _music_player(); _music_b = _music_player()
	EventBus.on_hit.connect(_on_hit)
	EventBus.on_kill.connect(func(_c): sfx(&"enemy_death"))
	EventBus.on_damaged.connect(_on_damaged)
	EventBus.on_throw.connect(func(_c): sfx(&"throw"))
	EventBus.on_throw_impact.connect(func(_c): sfx(&"throw_impact"))
	EventBus.on_discharge.connect(func(_c): sfx(&"discharge"))
	EventBus.ichor_collected.connect(func(_v): sfx(&"ichor"))
	EventBus.boss_phase.connect(func(_t): sfx(&"boss_phase"))
	get_tree().node_added.connect(_on_node_added)
	get_viewport().gui_focus_changed.connect(func(_c): sfx(&"ui_move"))

# ------------------------------------------------------------------ API
func sfx(id: StringName, volume_db: float = 0.0, pitch: float = 1.0) -> void:
	var tune: Array = TUNE.get(id, [0.0, 0.05, 0.03])
	var now := Time.get_ticks_msec() / 1000.0
	if now - float(_last.get(id, -9.0)) < tune[2]: return
	var vars := _streams(id)
	if vars.is_empty(): return
	_last[id] = now
	var p := _players[_next]; _next = (_next + 1) % POOL  # steals the oldest voice
	p.stream = vars[randi() % vars.size()]
	p.volume_db = tune[0] + volume_db + randf_range(-1.0, 1.0)
	p.pitch_scale = pitch * (1.0 + randf_range(-tune[1], tune[1]))
	p.play()

func music(id: StringName, fade: float = 1.5) -> void:
	if id == _music_id: return
	_music_id = id
	var old := _music_cur
	var nu := _music_b if old == _music_a else _music_a
	_music_cur = nu
	if old and old.playing:
		var tw := create_tween(); tw.tween_property(old, "volume_db", -60.0, fade); tw.finished.connect(old.stop)
	if id == &"": return
	var path := MUSIC_DIR + String(id) + ".ogg"
	if not ResourceLoader.exists(path): return
	var s: AudioStream = load(path)
	if s is AudioStreamOggVorbis: s.loop = true
	nu.stream = s; nu.volume_db = -60.0; nu.play()
	create_tween().tween_property(nu, "volume_db", MUSIC_DB + float(MUSIC_TRIM.get(id, 0.0)), fade)

## Looping SFX (e.g. Audio.loop_start(&"bride_tether", self) ... loop_stop(self)).
func loop_start(id: StringName, key: Object, volume_db: float = 0.0) -> void:
	loop_stop(key)
	var vars := _streams(id)
	if vars.is_empty(): return
	var p := AudioStreamPlayer.new(); p.bus = &"SFX"; add_child(p)
	var s: AudioStream = vars[0]
	if s is AudioStreamOggVorbis: s.loop = true
	p.stream = s; p.volume_db = float(TUNE.get(id, [0.0])[0]) + volume_db; p.play()
	_loops[key.get_instance_id()] = p
	if key is Node and not (key as Node).tree_exiting.is_connected(loop_stop.bind(key)):
		(key as Node).tree_exiting.connect(loop_stop.bind(key), CONNECT_ONE_SHOT)

func loop_stop(key: Object) -> void:
	var p: AudioStreamPlayer = _loops.get(key.get_instance_id())
	if p: p.queue_free(); _loops.erase(key.get_instance_id())

func sfx_later(id: StringName, delay: float) -> void:
	get_tree().create_timer(delay).timeout.connect(sfx.bind(id))

## Called by EnemyBrain.change_state, Enemy.try_attack ("attack") and thrown
## projectiles ("impact"). Looks the sound up in ENEMY_SFX.
func enemy_event(brain, ev: StringName) -> void:
	var e = brain.enemy if brain else null
	if e == null or not is_instance_valid(e) or e.def == null: return
	var id := String(e.def.id)
	if id == "victor_orkney":  # rod channelled into the Bride: hum while it lasts
		if ev == &"channel": loop_start(&"bride_tether", e); sfx(&"victor_rod_channel")
		else: loop_stop(e)
	if id == "bride" and brain.get("partner_lost") and not _w(e).get("berserk", false):
		_w(e)["berserk"] = true; sfx(&"bride_berserk")
	var atk = brain.get("attack")
	var s = null
	if atk and (ev == &"fire" or ev == &"recover"): s = ENEMY_SFX.get("%s:%s:%s" % [id, ev, atk.id])
	if s == null: s = ENEMY_SFX.get("%s:%s" % [id, ev])
	if s: sfx(s)

# ------------------------------------------------------------- events
func _on_hit(ctx: Dictionary) -> void:
	if not ctx.has("player"): return
	var a = ctx.get("ability")
	var heavy := float(ctx.get("damage_mult", 1.0)) > 1.01 or ctx.get("target") is Node and (ctx.target as Node).is_in_group(&"boss")
	var step := int(ctx.get("combo_step", 1))
	if a is AbilityDef:
		heavy = heavy or a.action != &"strike" or step >= a.combo_steps
	# Combo steps climb in pitch (1.0, 1.06, 1.12...) so a chain reads as building;
	# the finisher drops low and fat.
	sfx(&"hit_heavy" if heavy else &"hit_light", 0.0, 0.9 if heavy else 1.0 + 0.06 * (step - 1))

func _on_damaged(ctx: Dictionary) -> void:
	var t = ctx.get("target")
	if t is Node and (t as Node).is_in_group(&"player"):
		sfx(&"hurt")
		_check_player_death.call_deferred(t)

func _check_player_death(t) -> void:
	if is_instance_valid(t) and t.get("dead"): sfx(&"player_death")

func _on_node_added(n: Node) -> void:
	if n is BaseButton: (n as BaseButton).pressed.connect(func(): sfx(&"ui_select"))

func _unhandled_input(e: InputEvent) -> void:
	if get_tree().paused and e.is_action_pressed(&"ui_cancel"): sfx(&"ui_back")

# ----------------------------------------- state watching (no hooks needed)
func _process(_d: float) -> void:
	var player := get_tree().get_first_node_in_group(&"player")
	var boss := get_tree().get_first_node_in_group(&"boss")
	music(&"boss_loop" if boss else (_area_music(player) if player else &"hub_loop"))
	if player: _watch_player(player)
	for e in get_tree().get_nodes_in_group(&"enemies"):
		var w := _w(e)
		var tg: bool = e.get("telegraph") == true
		if tg and not w.get("telegraph", false):
			sfx(&"telegraph_boss" if e.is_in_group(&"boss") else &"telegraph")
		w["telegraph"] = tg

func _watch_player(p: Node) -> void:
	var w := _w(p)
	var dash: bool = _num(p.get("_dash_t")) > 0.0
	if dash and not w.get("dash", false): sfx(&"dash")
	var swing: float = _num(p.get("_swing_t"))
	if swing > float(w.get("swing", 0.0)) + 0.01: sfx(&"whiff")
	var held: bool = p.get("held") != null
	if held and not w.get("held", false): sfx(&"grab")
	var slams: int = int(_num(p.get("slam_count")))
	if slams > int(w.get("slam", slams)): sfx(&"slam")
	var moving: bool = p is CharacterBody2D and (p as CharacterBody2D).velocity.length() > 40.0
	var step_t: float = float(w.get("step", 0.0)) - get_process_delta_time()
	if moving and not dash and step_t <= 0.0:
		sfx(&"creature_step"); step_t = 0.3
	w["step"] = step_t if moving else 0.0
	w["dash"] = dash; w["swing"] = swing; w["held"] = held; w["slam"] = slams

## Area music: res://audio/music/<biome>_loop.ogg for the current biome
## (Game.segment in route acts, else act.biome_id); falls back to act1_loop.
func _area_music(player: Node) -> StringName:
	var g := player.get_parent()
	while g and g.get("act_index") == null: g = g.get_parent()
	if g == null: return &"act1_loop"
	var biome := String(g.get("segment")) if g.get("segment") else ""
	if biome == "" and g.get("act") and g.act.get("biome_id"): biome = String(g.act.biome_id)
	if not _area_cache.has(biome):
		var id := StringName(biome + "_loop")
		_area_cache[biome] = id if biome != "" and ResourceLoader.exists(MUSIC_DIR + String(id) + ".ogg") else &"act1_loop"
	return _area_cache[biome]

func _w(n: Node) -> Dictionary:
	var k := n.get_instance_id()
	if not _watch.has(k):
		_watch[k] = {}
		n.tree_exiting.connect(func(): _watch.erase(k), CONNECT_ONE_SHOT)
	return _watch[k]

# ------------------------------------------------------------- helpers
func _num(v) -> float: return float(v) if v != null else 0.0

func _streams(id: StringName) -> Array:
	if _cache.has(id): return _cache[id]
	var out: Array = []
	var single := SFX_DIR + String(id) + ".ogg"
	if ResourceLoader.exists(single): out.append(load(single))
	var i := 0
	while ResourceLoader.exists(SFX_DIR + "%s_%d.ogg" % [id, i]):
		out.append(load(SFX_DIR + "%s_%d.ogg" % [id, i])); i += 1
	_cache[id] = out
	return out

func _make_bus(bus_name: String, limiter: bool) -> void:
	if AudioServer.get_bus_index(bus_name) != -1: return
	AudioServer.add_bus()
	var idx := AudioServer.bus_count - 1
	AudioServer.set_bus_name(idx, bus_name)
	AudioServer.set_bus_send(idx, &"Master")
	if limiter:
		var l := AudioEffectHardLimiter.new(); l.ceiling_db = -0.5
		AudioServer.add_bus_effect(idx, l)

func _music_player() -> AudioStreamPlayer:
	var p := AudioStreamPlayer.new(); p.bus = &"Music"; add_child(p); return p
