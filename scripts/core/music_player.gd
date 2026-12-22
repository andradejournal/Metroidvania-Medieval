extends Node
## Autoload "Music": trilha ambiente por cena (beta), com crossfade.
##
## Cais jogável: Kyrie com ison. Fase Beta 1: Phos Hilaron na muralha e
## Dies irae quando o jogador desce à cisterna (y > CISTERN_Y).
## As faixas vêm de tools/audio/gen_music.py. M liga/desliga a música.

const TRACKS := {
	&"cais": "res://assets/audio/music/cais_kyrie_ison.ogg",
	&"cisterna": "res://assets/audio/music/cisterna_dies_irae.ogg",
	&"muralha": "res://assets/audio/music/muralha_phos_hilaron.ogg",
}
const CISTERN_Y := 440.0
const FADE := 1.8
const VOLUME_DB := -6.0

var current: StringName = &""
var enabled := true

var _a := AudioStreamPlayer.new()
var _b := AudioStreamPlayer.new()
var _front: AudioStreamPlayer
var _timer := 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for p in [_a, _b]:
		p.volume_db = -80.0
		p.bus = &"Master"
		add_child(p)
	_front = _a


func _process(delta: float) -> void:
	_timer -= delta
	if _timer > 0.0:
		return
	_timer = 0.4
	play(_pick_track())


func _unhandled_key_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo and event.keycode == KEY_M:
		enabled = not enabled
		play(_pick_track() if enabled else &"")


func _pick_track() -> StringName:
	if not enabled:
		return &""
	var scene := get_tree().current_scene
	if scene == null:
		return &""
	var path := scene.scene_file_path
	if path.ends_with("cais_jogavel.tscn") or path.ends_with("cais_provisorio.tscn"):
		return &"cais"
	if "/prologo/" in path:
		return _prologue_track(path.get_file())
	if path.ends_with("castrum_sancti_michaelis.tscn"):
		return &"muralha"
	if path.ends_with("fase_beta1.tscn"):
		var player := get_tree().get_first_node_in_group("player") as Node2D
		if player and player.global_position.y > CISTERN_Y:
			return &"cisterna"
		return &"muralha"
	return &""


func play(track: StringName) -> void:
	if track == current:
		return
	current = track
	var old := _front
	_front = _b if _front == _a else _a
	var tw := create_tween().set_parallel(true)
	tw.tween_property(old, "volume_db", -80.0, FADE)
	tw.chain().tween_callback(old.stop)
	if track == &"":
		return
	var stream := load(TRACKS[track]) as AudioStreamOggVorbis
	if stream == null:
		return
	stream.loop = true
	_front.stream = stream
	_front.volume_db = -80.0
	_front.play()
	create_tween().tween_property(_front, "volume_db", VOLUME_DB, FADE)


## Prólogo: o prefixo do arquivo define o clima.
## D = subterrâneo (Dies irae); P, H, O = porto, povoado, cidade (Kyrie);
## V, M = estrada, ruínas, montanha (Phos Hilaron).
func _prologue_track(file: String) -> StringName:
	match file.substr(0, 1):
		"D":
			return &"cisterna"
		"V", "M":
			return &"muralha"
	return &"cais"
