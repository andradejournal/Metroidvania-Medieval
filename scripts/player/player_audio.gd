class_name PlayerAudio
extends Node
## Sons do jogador: passos, golpes, impactos, pulo, aterrissagem e esquiva.
##
## O `Player` cria este nó em `_ready`. Ele escuta `state_changed`, a hitbox
## (golpe no ar quando ela liga, impacto em `landed`) e o quadro do
## SpriteAnimator para os passos (quadros 0 e 4 do ciclo de 8 de WALK/RUN;
## o contador anda mesmo com a pose PROVISÓRIA). Os WAV vêm de
## tools/audio/gen_sfx.py. Cada som toca com tom levemente sorteado.

const DIR := "res://assets/audio/sfx/"
const STEPS: Array[String] = ["passo_pedra_1", "passo_pedra_2", "passo_pedra_3", "passo_pedra_4"]
const SWINGS := {
	&"ATTACK_01": "golpe_1",
	&"ATTACK_02": "golpe_2",
	&"ATTACK_03": "golpe_3",
	&"AIR_ATTACK": "golpe_aereo",
	&"UP_ATTACK": "golpe_2",
	&"HEAVY_ATTACK": "golpe_3",
}
const STEP_FRAMES: Array[int] = [0, 4]
const VOICES := 6
const VOLUME_DB := -4.0

var player: Player
var _streams: Dictionary = {}
var _pool: Array[AudioStreamPlayer] = []
var _next := 0
var _last_frame := -1
var _last_step := -1
var _hitbox_was_active := false
## Últimos sons tocados (para testes e debug).
var history: Array[String] = []


func _init(p_player: Player) -> void:
	player = p_player
	name = "Audio"


func _ready() -> void:
	for i in VOICES:
		var p := AudioStreamPlayer.new()
		p.bus = &"Master"
		add_child(p)
		_pool.append(p)
	player.state_changed.connect(_on_state_changed)
	player.hitbox.landed.connect(_on_hit_landed)


func _physics_process(_delta: float) -> void:
	var active := player.hitbox.active
	if active and not _hitbox_was_active and SWINGS.has(player.state.id):
		play(SWINGS[player.state.id], -1.0 if player.state.id in [Player.ATTACK_03, Player.HEAVY_ATTACK] else -3.0, 0.06)
	_hitbox_was_active = active
	_footsteps()


func _footsteps() -> void:
	var id := player.state.id
	if id != Player.WALK and id != Player.RUN:
		_last_frame = -1
		return
	var f := player.sprite.frame_index
	if f == _last_frame:
		return
	_last_frame = f
	if STEP_FRAMES.has(f) and player.is_on_floor():
		var pick := randi() % STEPS.size()
		if pick == _last_step:
			pick = (pick + 1) % STEPS.size()
		_last_step = pick
		play(STEPS[pick], -8.0 if id == Player.WALK else -5.0, 0.08)


func _on_state_changed(_previous: StringName, current: StringName) -> void:
	match current:
		Player.JUMP_START:
			play("pulo", -6.0)
		Player.LAND:
			var hard := player.landing_speed >= player.config.hard_landing_speed
			play("aterrissagem", 0.0 if hard else -6.0, 0.05)
		Player.DASH:
			play("esquiva", -3.0)
		Player.WALK, Player.RUN:
			_last_frame = -1


func _on_hit_landed(result: int, _target: Hurtbox, _hit: HitInfo) -> void:
	match result:
		HitInfo.Result.HIT:
			play("acerto_carne", 0.0, 0.08)
		HitInfo.Result.BLOCKED, HitInfo.Result.PARRIED:
			play("acerto_bloqueado", -2.0, 0.06)


## Chamado pelo `Player.receive_hit`: apanhou, defendeu ou aparou.
func on_hit_received(result: int) -> void:
	if result == HitInfo.Result.HIT:
		play("acerto_carne", -2.0, 0.1)
	elif result == HitInfo.Result.PARRIED:
		play("defesa_aparo", 0.0, 0.0)
	elif result == HitInfo.Result.BLOCKED:
		play("defesa_bloqueio", -2.0, 0.06)


func play(sound: String, volume_db := 0.0, pitch_jitter := 0.05) -> void:
	var stream := _stream(sound)
	if stream == null:
		return
	var p := _pool[_next]
	_next = (_next + 1) % _pool.size()
	p.stream = stream
	p.volume_db = VOLUME_DB + volume_db
	p.pitch_scale = 1.0 + randf_range(-pitch_jitter, pitch_jitter)
	p.play()
	history.append(sound)
	if history.size() > 32:
		history.pop_front()


func _stream(sound: String) -> AudioStream:
	if not _streams.has(sound):
		var path := DIR + sound + ".wav"
		_streams[sound] = load(path) if ResourceLoader.exists(path) else null
	return _streams[sound]
