class_name VardanAI
extends CharacterBody2D
## Vardan, o Sentinela Morto: boss almanasiano (ficha em contexto/arte/BOSS_VARDAN.md).
##
## DORMANT: parado como estátua até o jogador chegar perto.
## MARCH: anda até o jogador sem pressa. Vira devagar (`turn_delay`), então dá
##   para passar por trás dele.
## ATTACK: golpe pesado com preparação longa; o escudo sai da frente durante o golpe.
## BLOCK: (fase 1) "muralha de ferro": golpe leve pela frente é defendido, sem dano.
## STAGGER: sofreu parry ou golpe de peso (guard_break); guarda aberta.
## TRANSITION: na metade da vida larga o escudo (invulnerável durante a animação).
## DEATH: cai e fica no chão; emite `defeated`.
##
## "Marcha fúnebre": golpe leve que passa nunca o interrompe nem o empurra; só
## parry e golpe de peso param o Vardan. Na fase 2 não há escudo, o passo fica
## irregular e o golpe tem preparação variável, às vezes repetido.
## Se o jogador morre, a luta recomeça do zero quando ele volta.

signal awakened
signal phase_changed(phase: int)
signal defeated

enum State { DORMANT, MARCH, ATTACK, BLOCK, STAGGER, TRANSITION, DEATH }

@export var max_health := 200
@export var gravity := 950.0
@export var wake_range := 170.0
@export var attack_range := 46.0
@export var turn_delay := 0.4
@export_range(0.1, 0.9) var phase2_threshold := 0.5
@export_group("Fase 1")
@export var march_speed := 14.0
@export var attack_windup := 0.8
@export var attack_active := 0.14
@export var attack_recovery := 0.9
@export var attack_damage := 24.0
@export var block_time := 0.45
@export var stagger_time := 1.2
@export_group("Fase 2")
@export var march_speed_phase2 := 24.0
@export var attack_windup_phase2 := Vector2(0.4, 0.85)
@export var attack_active_phase2 := 0.12
@export var attack_recovery_phase2 := 0.55
@export var attack_damage_phase2 := 20.0
@export_range(0.0, 1.0) var double_attack_chance := 0.4
@export var stagger_time_phase2 := 0.9
@export var transition_time := 1.3
@export_group("Golpe")
@export var attack_knockback := Vector2(220, -110)
@export var attack_hitbox := Rect2(8, -74, 44, 70)

var state := State.DORMANT
var state_time := 0.0
var phase := 1
var facing := -1
var _target: Player
var _home := Vector2.ZERO
var _home_facing := -1
var _turn_time := 0.0
var _windup := 0.8
var _chain := false
var _lurch_time := 0.0
var _lurch_factor := 1.0
var _flash := 0.0
var _waiting_player_return := false

@onready var sprite: SpriteAnimator = $Sprite
@onready var hurtbox: Hurtbox = $Hurtbox
@onready var hitbox: Hitbox = $Golpe
@onready var vitals: Health = $Health


func _ready() -> void:
	add_to_group(&"enemy")
	add_to_group(&"boss")
	collision_layer = 1 << 3
	collision_mask = 1 | 2
	floor_snap_length = 4.0
	vitals.max_hp = max_health
	vitals.current = max_health
	hurtbox.team = Hurtbox.Team.ENEMY
	hurtbox.handler = _on_hit
	hitbox.team = Hurtbox.Team.ENEMY
	hitbox.landed.connect(_on_hit_landed)
	_home = global_position
	_home_facing = facing
	_set_state(State.DORMANT)


var health: float:
	get:
		return float(vitals.current)


func _set_state(s: State) -> void:
	state = s
	state_time = 0.0
	if s != State.ATTACK:
		hitbox.deactivate()
	match s:
		State.DORMANT:
			sprite.play(&"idle", true)
		State.MARCH:
			sprite.play(_anim(&"walk"), true)
		State.ATTACK:
			sprite.play(_anim(&"attack"), true)
		State.BLOCK:
			sprite.play(&"block", true)
		State.STAGGER:
			sprite.play(_anim(&"hurt"), true)
		State.TRANSITION:
			sprite.play(&"phase_transition", true)
		State.DEATH:
			sprite.play(&"death", true)


func _anim(base: StringName) -> StringName:
	return StringName("%s_phase2" % base) if phase == 2 and base != &"death" else base


func _physics_process(delta: float) -> void:
	state_time += delta
	velocity.y = minf(velocity.y + gravity * delta, 480.0)
	if _target == null or not is_instance_valid(_target):
		_target = get_tree().get_first_node_in_group(&"player") as Player
	_watch_player_death()
	match state:
		State.DORMANT:
			velocity.x = 0.0
			if _player_in_reach(wake_range):
				_face_target()
				awakened.emit()
				_set_state(State.MARCH)
		State.MARCH:
			_march(delta)
		State.ATTACK:
			_attack()
		State.BLOCK:
			velocity.x = move_toward(velocity.x, 0.0, 400.0 * delta)
			if state_time >= block_time:
				_set_state(State.MARCH)
		State.STAGGER:
			velocity.x = move_toward(velocity.x, 0.0, 500.0 * delta)
			if state_time >= (stagger_time if phase == 1 else stagger_time_phase2):
				_set_state(State.MARCH)
		State.TRANSITION:
			velocity.x = 0.0
			sprite.set_progress(state_time / transition_time)
			if state_time >= transition_time:
				_set_state(State.MARCH)
		State.DEATH:
			velocity.x = move_toward(velocity.x, 0.0, 500.0 * delta)
	_update_flash(delta)
	sprite.facing_right = facing > 0
	move_and_slide()


func _march(delta: float) -> void:
	if not _target_alive():
		velocity.x = 0.0
		sprite.play(_anim(&"idle"))
		return
	var dx := _target.global_position.x - global_position.x
	# Vira devagar: quem passa por trás ganha um instante.
	if signf(dx) != float(facing) and absf(dx) > 4.0:
		_turn_time += delta
		if _turn_time >= turn_delay:
			facing = -facing
			_turn_time = 0.0
		velocity.x = 0.0
		sprite.play(_anim(&"idle"))
		return
	_turn_time = 0.0
	if absf(dx) <= attack_range and absf(_target.global_position.y - global_position.y) < 40.0:
		_start_attack()
		return
	sprite.play(_anim(&"walk"))
	# Velocidade acompanha a passada: hesita quando dobra os joelhos,
	# arrasta o pé e recupera a distância com um passo mais longo.
	var step_factors := [0.85, 1.15, 0.65, 0.25, 0.65, 1.7, 1.5, 1.25]
	var step_factor: float = step_factors[sprite.frame_index % step_factors.size()]
	var speed := march_speed
	if phase == 2:
		# Passo irregular: para, hesita e dá arrancadas.
		_lurch_time -= delta
		if _lurch_time <= 0.0:
			_lurch_time = randf_range(0.35, 0.9)
			_lurch_factor = [0.0, 0.6, 1.0, 1.7].pick_random()
		speed = march_speed_phase2 * _lurch_factor
	velocity.x = facing * speed * step_factor


func _start_attack() -> void:
	velocity.x = 0.0
	if phase == 1:
		_windup = attack_windup
	else:
		_windup = randf_range(attack_windup_phase2.x, attack_windup_phase2.y)
	_set_state(State.ATTACK)
	ImpactSpark.spawn(self, global_position + Vector2(facing * 22, -84), ImpactSpark.Kind.GLINT)


func _attack() -> void:
	velocity.x = 0.0
	var active := attack_active if phase == 1 else attack_active_phase2
	var recovery := attack_recovery if phase == 1 else attack_recovery_phase2
	var t := state_time
	var in_active := t >= _windup and t < _windup + active
	if in_active and not hitbox.active:
		var hit := HitInfo.new()
		hit.damage = attack_damage if phase == 1 else attack_damage_phase2
		hit.knockback = attack_knockback
		hit.hitstop_ms = 90.0
		hit.shake = 2.5
		hit.attacker = self
		hit.attack_name = "Golpe pesado" if phase == 1 else "Golpe a duas mãos"
		hitbox.activate(hit, attack_hitbox, facing)
		velocity.x = facing * 50.0
	elif not in_active and hitbox.active:
		hitbox.deactivate()
	# Quadros 0–4: balanço e preparação. O 5 é o impacto, 6–7 recuperam o equilíbrio.
	const IMPACT_START := 5.0 / 8.0
	const RECOVERY_START := 6.0 / 8.0
	if t < _windup:
		sprite.set_progress(IMPACT_START * t / _windup)
	elif t < _windup + active:
		sprite.set_progress(lerpf(IMPACT_START, RECOVERY_START, (t - _windup) / active))
	else:
		sprite.set_progress(lerpf(RECOVERY_START, 1.0, (t - _windup - active) / recovery))
	if t >= _windup + active + recovery:
		if phase == 2 and not _chain and randf() < double_attack_chance and _target_alive():
			_chain = true
			_face_target()
			_start_attack()
			return
		_chain = false
		_set_state(State.MARCH)


func _on_hit(hit: HitInfo) -> int:
	if state == State.DEATH or state == State.TRANSITION:
		return HitInfo.Result.IGNORED
	var from_front := int(signf(hit.source_position.x - global_position.x)) == facing
	# Muralha de ferro: o escudo defende golpes leves pela frente (fase 1, fora do golpe).
	var shield_up := phase == 1 and state in [State.DORMANT, State.MARCH, State.BLOCK]
	if from_front and shield_up and not hit.guard_break:
		ImpactSpark.spawn(self, hit.contact_point, ImpactSpark.Kind.BLOCK)
		if state == State.DORMANT:
			awakened.emit()
		_set_state(State.BLOCK)
		velocity.x = -facing * 20.0
		return HitInfo.Result.BLOCKED
	vitals.take_damage(maxi(1, roundi(hit.damage)))
	FloatingNumber.spawn(self, global_position + Vector2(0, -96), hit.damage)
	_flash = 0.12
	if vitals.current <= 0:
		_die()
		return HitInfo.Result.HIT
	if state == State.DORMANT:
		awakened.emit()
		_set_state(State.MARCH)
	if hit.guard_break:
		# Golpe de peso quebra a guarda e empurra um pouco.
		velocity.x = hit.push_direction(global_position.x) * hit.knockback.x * 0.3
		_set_state(State.STAGGER)
	# Marcha fúnebre: golpe leve não interrompe nem empurra.
	if phase == 1 and float(vitals.current) <= max_health * phase2_threshold:
		_enter_phase_2()
	return HitInfo.Result.HIT


func _on_hit_landed(result: int, _target_box: Hurtbox, _hit: HitInfo) -> void:
	if result == HitInfo.Result.PARRIED:
		hitbox.deactivate()
		_chain = false
		velocity.x = -facing * 50.0
		_set_state(State.STAGGER)


func _enter_phase_2() -> void:
	phase = 2
	_chain = false
	_turn_time = 0.0
	_set_state(State.TRANSITION)
	phase_changed.emit(2)


func _die() -> void:
	_set_state(State.DEATH)
	hurtbox.set_deferred(&"monitorable", false)
	collision_layer = 0
	defeated.emit()


## Morte do jogador: a luta recomeça do zero quando ele volta.
func _watch_player_death() -> void:
	if state == State.DEATH or _target == null:
		return
	if _target.state.id == Player.DEATH:
		_waiting_player_return = true
	elif _waiting_player_return:
		_waiting_player_return = false
		reset_fight()


func reset_fight() -> void:
	phase = 1
	_chain = false
	vitals.current = max_health
	vitals.changed.emit(vitals.current, vitals.max_hp)
	global_position = _home
	velocity = Vector2.ZERO
	facing = _home_facing
	hurtbox.set_deferred(&"monitorable", true)
	collision_layer = 1 << 3
	_set_state(State.DORMANT)


func _face_target() -> void:
	if _target != null:
		facing = 1 if _target.global_position.x >= global_position.x else -1


func _target_alive() -> bool:
	return _target != null and is_instance_valid(_target) and _target.state.id != Player.DEATH


func _player_in_reach(dist: float) -> bool:
	if not _target_alive():
		return false
	var d := _target.global_position - global_position
	return absf(d.x) <= dist and absf(d.y) < 60.0


func _update_flash(delta: float) -> void:
	_flash = maxf(0.0, _flash - delta)
	sprite.modulate = Color(1.7, 1.5, 1.4) if _flash > 0.0 else Color.WHITE


func state_name() -> String:
	return State.keys()[state]
