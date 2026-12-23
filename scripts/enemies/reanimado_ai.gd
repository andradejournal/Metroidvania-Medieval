class_name ReanimadoAI
extends CharacterBody2D
## Soldado Imperial Reanimado com IA simples.
##
## IDLE -> PATROL entre `patrol_left` e `patrol_right` (globais) ->
## CHASE quando vê o jogador -> ATTACK quando perto (preparação longa e
## legível, ativo curto, recuperação longa) -> volta a CHASE.
## HURT: golpe recebido (empurrão, interrompe a preparação).
## STAGGER: sofreu parry, guarda aberta (janela de contra-ataque).
## EXECUTED: preso pela execução do jogador (golpe de misericórdia).
## DEATH: some aos poucos e é removido. Não para à beira de abismos por
## engano: verifica o chão à frente.

## Morreu (golpe, execução ou abismo). Uma vez por inimigo; não dispara ao trocar de sala.
signal died

enum State { IDLE, PATROL, CHASE, ATTACK, HURT, STAGGER, DEATH, EXECUTED }

const STATE_ANIM := {
	State.IDLE: &"idle", State.PATROL: &"walk", State.CHASE: &"chase", State.ATTACK: &"attack",
	State.HURT: &"hurt", State.STAGGER: &"stagger", State.DEATH: &"death",
	State.EXECUTED: &"stagger",
}

@export var max_health := 40.0
@export var patrol_left := 0.0
@export var patrol_right := 0.0
@export var patrol_speed := 22.0
@export var chase_speed := 42.0
@export var gravity := 950.0
@export var sight_range := 150.0
@export var lose_range := 230.0
@export var attack_range := 36.0
@export_group("Golpe")
@export var attack_windup := 0.55
@export var attack_active := 0.12
@export var attack_recovery := 0.7
@export var attack_damage := 15.0
@export var attack_knockback := Vector2(160, -80)
@export var attack_hitbox := Rect2(4, -54, 40, 40)
@export var hurt_time := 0.35
@export var stagger_time := 1.0
@export var death_time := 1.0

var state := State.IDLE
var state_time := 0.0
var health := 40.0
var facing := 1
var _target: Player
var _home_y := 0.0

@onready var sprite: SpriteAnimator = $Sprite
@onready var hurtbox: Hurtbox = $Hurtbox
@onready var hitbox: Hitbox = $Golpe


func _ready() -> void:
	add_to_group(&"enemy")
	health = max_health
	collision_layer = 1 << 3
	collision_mask = 1 | 2
	floor_snap_length = 4.0
	hurtbox.team = Hurtbox.Team.ENEMY
	hurtbox.handler = _on_hit
	hitbox.team = Hurtbox.Team.ENEMY
	hitbox.landed.connect(_on_hit_landed)
	_setup_executable()
	if patrol_right <= patrol_left:
		patrol_left = global_position.x - 50.0
		patrol_right = global_position.x + 50.0
	_home_y = global_position.y
	_set_state(State.IDLE)


## Desequilibrado (parry ou golpe de peso): pode sofrer a execução.
func _setup_executable() -> void:
	var ex := Executable.new()
	ex.name = "Executable"
	ex.is_vulnerable = func() -> bool: return state == State.STAGGER and health > 0.0
	ex.began.connect(_on_execution_began)
	ex.released.connect(_on_execution_released)
	ex.struck.connect(_on_execution_struck)
	add_child(ex)


func _set_state(s: State) -> void:
	if s == State.DEATH and state != State.DEATH:
		died.emit()
	state = s
	state_time = 0.0
	sprite.play(STATE_ANIM[s], true)
	if s != State.ATTACK:
		hitbox.deactivate()


func _physics_process(delta: float) -> void:
	state_time += delta
	velocity.y = minf(velocity.y + gravity * delta, 480.0)
	if _target == null or not is_instance_valid(_target):
		_target = get_tree().get_first_node_in_group(&"player") as Player
	match state:
		State.IDLE:
			velocity.x = 0.0
			if _sees_player():
				_set_state(State.CHASE)
			elif state_time > 1.2:
				_set_state(State.PATROL)
		State.PATROL:
			_patrol()
		State.CHASE:
			_chase()
		State.ATTACK:
			_attack()
		State.HURT:
			velocity.x = move_toward(velocity.x, 0.0, 600.0 * delta)
			if state_time >= hurt_time:
				_set_state(State.CHASE)
		State.STAGGER:
			velocity.x = move_toward(velocity.x, 0.0, 600.0 * delta)
			if state_time >= stagger_time:
				_set_state(State.CHASE)
		State.EXECUTED:
			velocity.x = 0.0
			# Rede de segurança: se o jogador sumiu, volta à luta.
			if state_time > 3.0:
				_set_state(State.CHASE)
		State.DEATH:
			velocity.x = move_toward(velocity.x, 0.0, 600.0 * delta)
			sprite.modulate.a = clampf(1.0 - state_time / death_time, 0.0, 1.0)
			if state_time >= death_time:
				queue_free()
	sprite.facing_right = facing > 0
	move_and_slide()


func _patrol() -> void:
	if _sees_player():
		_set_state(State.CHASE)
		return
	if global_position.x <= patrol_left:
		facing = 1
	elif global_position.x >= patrol_right:
		facing = -1
	if not _ground_ahead():
		facing = -facing
	velocity.x = facing * patrol_speed


func _chase() -> void:
	if _target == null or _target.state.id == Player.DEATH:
		_set_state(State.PATROL)
		return
	var dx := _target.global_position.x - global_position.x
	if absf(dx) > lose_range or absf(_target.global_position.y - global_position.y) > 80.0:
		_set_state(State.PATROL)
		return
	facing = 1 if dx >= 0.0 else -1
	if absf(dx) <= attack_range and absf(_target.global_position.y - global_position.y) < 30.0:
		velocity.x = 0.0
		_set_state(State.ATTACK)
		ImpactSpark.spawn(self, global_position + Vector2(facing * 26, -56), ImpactSpark.Kind.GLINT)
		return
	velocity.x = facing * chase_speed if _ground_ahead() else 0.0


func _attack() -> void:
	velocity.x = 0.0
	var t := state_time
	var in_active := t >= attack_windup and t < attack_windup + attack_active
	if in_active and not hitbox.active:
		var hit := HitInfo.new()
		hit.damage = attack_damage
		hit.knockback = attack_knockback
		hit.hitstop_ms = 60.0
		hit.shake = 1.5
		hit.attacker = self
		hit.attack_name = "Espada lascada"
		hitbox.activate(hit, attack_hitbox, facing)
		velocity.x = facing * 40.0
	elif not in_active and hitbox.active:
		hitbox.deactivate()
	sprite.set_progress(t / (attack_windup + attack_active + attack_recovery))
	if t >= attack_windup + attack_active + attack_recovery:
		_set_state(State.CHASE)


func _sees_player() -> bool:
	if _target == null or _target.state.id == Player.DEATH:
		return false
	var d := _target.global_position - global_position
	return absf(d.x) <= sight_range and absf(d.y) < 50.0


## Há chão logo à frente? (Evita cair no abismo patrulhando.)
func _ground_ahead() -> bool:
	var from := global_position + Vector2(facing * 14.0, -4.0)
	var q := PhysicsRayQueryParameters2D.create(from, from + Vector2(0, 24), 1 | 2, [get_rid()])
	return not get_world_2d().direct_space_state.intersect_ray(q).is_empty()


func _on_hit(hit: HitInfo) -> int:
	if state == State.DEATH or state == State.EXECUTED:
		return HitInfo.Result.IGNORED
	health -= hit.damage
	FloatingNumber.spawn(self, global_position + Vector2(0, -74), hit.damage)
	var dir := hit.push_direction(global_position.x)
	velocity.x = dir * hit.knockback.x
	velocity.y = hit.knockback.y * 0.5
	if health <= 0.0:
		_set_state(State.DEATH)
		hurtbox.set_deferred(&"monitorable", false)
		return HitInfo.Result.HIT
	facing = -int(dir)
	# Golpe de peso quebra a guarda: desequilibra como um parry.
	if hit.guard_break:
		hitbox.deactivate()
		_set_state(State.STAGGER)
	# Golpes leves não interrompem o desequilíbrio (janela de contra-ataque).
	elif state != State.STAGGER:
		_set_state(State.HURT)
	return HitInfo.Result.HIT


func _on_hit_landed(result: int, _target_box: Hurtbox, _hit: HitInfo) -> void:
	if result == HitInfo.Result.PARRIED:
		hitbox.deactivate()
		velocity.x = -facing * 60.0
		_set_state(State.STAGGER)


func _on_execution_began(executor: Node2D) -> void:
	facing = 1 if executor.global_position.x >= global_position.x else -1
	velocity = Vector2.ZERO
	_set_state(State.EXECUTED)


## O jogador cancelou a execução antes do golpe.
func _on_execution_released() -> void:
	if state == State.EXECUTED:
		_set_state(State.STAGGER)


func _on_execution_struck(_executor: Node2D) -> void:
	health = 0.0
	FloatingNumber.spawn(self, global_position + Vector2(0, -74), max_health)
	_set_state(State.DEATH)
	hurtbox.set_deferred(&"monitorable", false)


func die_in_abyss() -> void:
	died.emit()
	queue_free()


func state_name() -> String:
	return State.keys()[state]
