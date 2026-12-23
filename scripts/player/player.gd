class_name Player
extends CharacterBody2D
## Niketas jogável (Beta 0.1).
##
## Física em pixels internos por segundo, a 60 Hz, com todos os valores em
## `config` (data/player/niketas_config.tres). A lógica de cada estado fica em
## scripts/player/states/; aqui ficam a máquina de estados, a leitura do
## controle (com buffer), os auxiliares de física e as reações a golpes.
## A origem do nó é o centro dos pés (como no elenco V3).

signal state_changed(previous: StringName, current: StringName)
signal health_changed(health: float, max_health: float)
signal rested

# --- Estados -----------------------------------------------------------------
const IDLE := &"IDLE"
const WALK := &"WALK"
const RUN := &"RUN"
const TURN := &"TURN"
const JUMP_START := &"JUMP_START"
const JUMP_RISE := &"JUMP_RISE"
const JUMP_APEX := &"JUMP_APEX"
const FALL := &"FALL"
const LAND := &"LAND"
const CROUCH := &"CROUCH"
const ATTACK_01 := &"ATTACK_01"
const ATTACK_02 := &"ATTACK_02"
const ATTACK_03 := &"ATTACK_03"
const AIR_ATTACK := &"AIR_ATTACK"
const DASH := &"DASH"
const BLOCK := &"BLOCK"
const PARRY := &"PARRY"
const HURT := &"HURT"
const DEATH := &"DEATH"
const INTERACT := &"INTERACT"
const KNEEL := &"KNEEL"
const PRAY := &"PRAY"
const CLIMB := &"CLIMB"
const LEDGE_HANG := &"LEDGE_HANG"
const LEDGE_CLIMB := &"LEDGE_CLIMB"
const UP_ATTACK := &"UP_ATTACK"
const CHARGE := &"CHARGE"
const HEAVY_ATTACK := &"HEAVY_ATTACK"
const PLUNGE := &"PLUNGE"
const EXECUTE := &"EXECUTE"

const ATTACK_STATES: Array[StringName] = [ATTACK_01, ATTACK_02, ATTACK_03]
const AIR_STATES: Array[StringName] = [JUMP_START, JUMP_RISE, JUMP_APEX, FALL]

# --- Corpo -------------------------------------------------------------------
## Corpo de colisão em pé e agachado (largura x altura, base nos pés).
const STAND_SIZE := Vector2(14, 58)
const CROUCH_SIZE := Vector2(14, 38)
## Hurtbox um pouco mais alta que o corpo (elmo).
const HURT_STAND := Vector2(16, 64)
const HURT_CROUCH := Vector2(16, 40)
## Altura das mãos acima dos pés ao se pendurar numa borda.
const HAND_HEIGHT := 52.0
const MASK_WORLD := 1
const MASK_ONE_WAY := 2

@export var config: PlayerConfig
## Falso quando a câmera livre de debug está ativa.
@export var input_enabled := true

@onready var body_shape: CollisionShape2D = $Corpo
@onready var hurtbox: Hurtbox = $Hurtbox
@onready var hurt_shape: CollisionShape2D = $Hurtbox/Forma
@onready var hitbox: Hitbox = $Golpe
@onready var sensor: Area2D = $Sensor
@onready var sprite: SpriteAnimator = $Sprite

var facing := 1:
	set(v):
		facing = 1 if v >= 0 else -1
		if sprite:
			sprite.facing_right = facing > 0
## Vida: o estado vive no componente `Health` (criado em `_ready`), o mesmo usado
## pelo inventário e pelos testes de HP. Esta propriedade em float é só atalho.
var vitals: Health
var audio: PlayerAudio
var health: float:
	get:
		return float(vitals.current) if vitals != null else 0.0
	set(v):
		if vitals == null:
			return
		vitals.current = clampi(roundi(v), 0, vitals.max_hp)
		vitals.changed.emit(vitals.current, vitals.max_hp)
var states: Dictionary = {}
var state: PlayerState
var state_time := 0.0

# Temporizadores (segundos de jogo).
var coyote_timer := 0.0
var dash_cooldown_timer := 0.0
var invulnerable_timer := 0.0
var counter_timer := 0.0
var combo_timer := 0.0
var ledge_cooldown := 0.0
var _drop_timer := 0.0

var combo_step := 0
var air_attack_used := false
var jump_cut_done := true
## Velocidade horizontal máxima no ar: corrida se saiu do chão correndo.
var running_air := false
var run_latched := false
var debug_invincible := false
var landing_speed := 0.0
var parry_success_time := -1.0
## Inimigo escolhido para a execução (definido antes de entrar em EXECUTE).
var execute_target: Executable
## A queda sagrada acertou um inimigo (o PlungeState faz o quique).
var plunge_hit := false
var checkpoint := Vector2.ZERO
var last_hit: HitInfo
var ladder: Ladder
var ledge_corner := Vector2.ZERO
var dialogue_target: Interactable
var rest_target: Interactable

var _crouch_shape := false
var _buffers: Dictionary = {
	&"jump": 0.0, &"attack": 0.0, &"dash": 0.0, &"block": 0.0, &"interact": 0.0, &"move_up": 0.0,
	&"heavy": 0.0,
}


func _ready() -> void:
	if config == null:
		config = load("res://data/player/niketas_config.tres")
	add_to_group(&"player")
	vitals = Health.new()
	vitals.name = "Health"
	vitals.max_hp = roundi(config.max_health)
	add_child(vitals)
	vitals.changed.connect(func(_c: int, _m: int) -> void: health_changed.emit(health, vitals.max_hp))
	var inv := get_node_or_null("Inventory") as Inventory
	if inv != null:
		inv.health_path = inv.get_path_to(vitals)
		inv.equipment_changed.connect(func(_s: StringName, _i: ItemData) -> void: refresh_stats())
		refresh_stats()
	checkpoint = global_position
	floor_snap_length = 4.0
	collision_layer = 1 << 2
	collision_mask = MASK_WORLD | MASK_ONE_WAY
	hurtbox.team = Hurtbox.Team.PLAYER
	hurtbox.handler = receive_hit
	hitbox.team = Hurtbox.Team.PLAYER
	hitbox.landed.connect(_on_hit_landed)
	audio = PlayerAudio.new(self)
	add_child(audio)
	_build_states()
	facing = facing
	change_state(IDLE, true)
	health_changed.emit(health, vitals.max_hp)


func _build_states() -> void:
	var ground: Array[StringName] = [IDLE, WALK, RUN, TURN, LAND, JUMP_START, FALL, CROUCH,
		ATTACK_01, ATTACK_02, ATTACK_03, DASH, PARRY, BLOCK, INTERACT, KNEEL, CLIMB,
		UP_ATTACK, CHARGE, HEAVY_ATTACK, EXECUTE]
	var air: Array[StringName] = [JUMP_START, JUMP_RISE, JUMP_APEX, FALL, LAND, AIR_ATTACK,
		LEDGE_HANG, CLIMB, PLUNGE]
	var after_action: Array[StringName] = [IDLE, WALK, RUN, TURN, FALL, CROUCH]
	for id: StringName in [IDLE, WALK, RUN, TURN]:
		states[id] = LocomotionState.new(self, id, String(id).to_lower(), ground)
	states[JUMP_START] = AirState.new(self, JUMP_START, &"jump_start", air)
	states[JUMP_RISE] = AirState.new(self, JUMP_RISE, &"jump_rise", air)
	states[JUMP_APEX] = AirState.new(self, JUMP_APEX, &"jump_apex", air)
	states[FALL] = AirState.new(self, FALL, &"fall", air)
	states[LAND] = LandState.new(self, LAND, &"land", ground)
	states[CROUCH] = CrouchState.new(self, CROUCH, &"crouch",
		_ids([IDLE, WALK, RUN, FALL, DASH, JUMP_START]))
	var attack_exits: Array[StringName] = _ids(after_action + [DASH, PARRY, BLOCK, EXECUTE])
	for i in ATTACK_STATES.size():
		var exits: Array[StringName] = attack_exits.duplicate()
		if i + 1 < ATTACK_STATES.size():
			exits.append(ATTACK_STATES[i + 1])
		states[ATTACK_STATES[i]] = AttackState.new(self, ATTACK_STATES[i],
			StringName("attack_%02d" % (i + 1)), exits, i)
	states[AIR_ATTACK] = AirAttackState.new(self, AIR_ATTACK, &"air_attack",
		_ids([JUMP_RISE, JUMP_APEX, FALL, LAND, JUMP_START, PLUNGE]))
	states[UP_ATTACK] = SingleAttackState.new(self, UP_ATTACK, &"up_attack", attack_exits, &"up_attack")
	states[HEAVY_ATTACK] = SingleAttackState.new(self, HEAVY_ATTACK, &"heavy_attack", attack_exits, &"heavy_attack")
	states[CHARGE] = ChargeState.new(self, CHARGE, &"charge", _ids(after_action + [HEAVY_ATTACK, DASH, PARRY, BLOCK]))
	states[PLUNGE] = PlungeState.new(self, PLUNGE, &"plunge", _ids([JUMP_RISE, FALL, LAND]))
	states[EXECUTE] = ExecuteState.new(self, EXECUTE, &"execute", _ids(after_action))
	states[DASH] = DashState.new(self, DASH, &"dash", _ids(after_action + [JUMP_START]))
	states[PARRY] = DefenseState.new(self, PARRY, &"parry", _ids(after_action + [BLOCK, ATTACK_01, DASH, EXECUTE]))
	states[BLOCK] = DefenseState.new(self, BLOCK, &"block", _ids(after_action + [DASH]))
	states[HURT] = HurtState.new(self, HURT, &"hurt", _ids(after_action + [LAND]))
	states[DEATH] = DeathState.new(self, DEATH, &"death", _ids([IDLE]))
	states[INTERACT] = InteractState.new(self, INTERACT, &"interact", _ids([IDLE]))
	states[KNEEL] = PrayerState.new(self, KNEEL, &"kneel", _ids([PRAY, IDLE]))
	states[PRAY] = PrayerState.new(self, PRAY, &"pray", _ids([IDLE]))
	states[CLIMB] = ClimbState.new(self, CLIMB, &"climb", _ids([IDLE, WALK, FALL, JUMP_RISE]))
	states[LEDGE_HANG] = LedgeState.new(self, LEDGE_HANG, &"ledge_hang", _ids([LEDGE_CLIMB, FALL]))
	states[LEDGE_CLIMB] = LedgeState.new(self, LEDGE_CLIMB, &"ledge_climb", _ids([IDLE]))


func _ids(list: Array) -> Array[StringName]:
	var out: Array[StringName] = []
	for item: StringName in list:
		out.append(item)
	return out


# --- Máquina de estados ------------------------------------------------------

## Troca de estado. Sem `force`, só aceita transições declaradas em `allowed`.
## Pedir o estado atual reinicia o estado (tempo e animação).
func change_state(to: StringName, force := false) -> bool:
	if state != null and not force and to != state.id and not state.allowed.has(to):
		push_warning("Player: transição recusada %s -> %s" % [state.id, to])
		return false
	var previous := state.id if state != null else &""
	if state != null:
		state.exit(to)
	state = states[to]
	state_time = 0.0
	state.enter(previous)
	sprite.play(state.animation, true)
	_update_shapes()
	state_changed.emit(previous, to)
	return true


func _physics_process(delta: float) -> void:
	_tick(delta)
	state_time += delta
	state.physics(delta)
	_update_shapes()
	_update_blink()


func _tick(delta: float) -> void:
	for key: StringName in _buffers:
		_buffers[key] = maxf(0.0, _buffers[key] - delta)
	coyote_timer = maxf(0.0, coyote_timer - delta)
	dash_cooldown_timer = maxf(0.0, dash_cooldown_timer - delta)
	invulnerable_timer = maxf(0.0, invulnerable_timer - delta)
	counter_timer = maxf(0.0, counter_timer - delta)
	combo_timer = maxf(0.0, combo_timer - delta)
	ledge_cooldown = maxf(0.0, ledge_cooldown - delta)
	if _drop_timer > 0.0:
		_drop_timer -= delta
		if _drop_timer <= 0.0 and state.id != CLIMB:
			set_collision_mask_value(2, true)


# --- Controle ----------------------------------------------------------------

func _unhandled_input(event: InputEvent) -> void:
	if not input_enabled or event.is_echo():
		return
	for action: StringName in _buffers:
		if event.is_action_pressed(action):
			_buffers[action] = _buffer_window(action)
	if event.is_action_pressed("run_toggle"):
		run_latched = not run_latched


func _buffer_window(action: StringName) -> float:
	match action:
		&"jump":
			return config.jump_buffer
		&"attack":
			return config.attack_buffer
	return 0.1


func buffered(action: StringName) -> bool:
	return _buffers[action] > 0.0


func consume(action: StringName) -> void:
	_buffers[action] = 0.0


func clear_buffers() -> void:
	for key: StringName in _buffers:
		_buffers[key] = 0.0


## -1, 0 ou 1. Analógico com zona morta (definida em VisualSettings).
func input_x() -> int:
	if not input_enabled:
		return 0
	var v := Input.get_axis("move_left", "move_right")
	return 0 if absf(v) < 0.3 else int(signf(v))


func input_y() -> int:
	if not input_enabled:
		return 0
	var v := Input.get_axis("move_up", "move_down")
	return 0 if absf(v) < 0.5 else int(signf(v))


func run_held() -> bool:
	return input_enabled and (Input.is_action_pressed("run") != run_latched)


func jump_held() -> bool:
	return input_enabled and Input.is_action_pressed("jump")


func heavy_held() -> bool:
	return input_enabled and Input.is_action_pressed("heavy")


func block_held() -> bool:
	return input_enabled and Input.is_action_pressed("block")


# --- Física ------------------------------------------------------------------

func apply_gravity(delta: float) -> void:
	var g := config.gravity
	if velocity.y > 0.0:
		g *= config.fall_gravity_multiplier
	velocity.y = minf(velocity.y + g * delta, config.max_fall_speed)


## Acelera até `target` no chão; freia com a desaceleração ao soltar ou inverter.
func ground_move(delta: float, target: float) -> void:
	var rate := config.ground_acceleration
	if target == 0.0 or (velocity.x != 0.0 and signf(target) != signf(velocity.x)):
		rate = config.ground_deceleration
	velocity.x = move_toward(velocity.x, target, rate * delta)


func air_move(delta: float) -> void:
	var dir := input_x()
	var speed := config.run_speed if running_air else config.walk_speed
	if dir != 0:
		velocity.x = move_toward(velocity.x, dir * speed, config.air_acceleration * delta)
	else:
		velocity.x = move_toward(velocity.x, 0.0, config.air_acceleration * config.air_drag_factor * delta)


func move() -> void:
	move_and_slide()


func ground_speed() -> float:
	return config.run_speed if run_held() else config.walk_speed


## Estado de locomoção adequado ao controle atual.
func pick_locomotion() -> StringName:
	var dir := input_x()
	if dir == 0:
		return IDLE
	return RUN if run_held() else WALK


func start_jump() -> void:
	consume(&"jump")
	coyote_timer = 0.0
	velocity.y = -config.jump_velocity
	running_air = run_held() or absf(velocity.x) > config.walk_speed + 1.0
	jump_cut_done = false
	change_state(JUMP_START)


## Saiu do chão sem pular (borda, esquiva, golpe): ativa o coyote time.
func start_fall(with_coyote := true) -> void:
	coyote_timer = config.coyote_time if with_coyote else 0.0
	running_air = absf(velocity.x) > config.walk_speed + 1.0
	jump_cut_done = true
	change_state(FALL, true)


## Tocou o chão vindo do ar. `fall_speed` é a velocidade vertical antes do contato.
func land(fall_speed: float) -> void:
	landing_speed = fall_speed
	air_attack_used = false
	if buffered(&"jump"):
		start_jump()
	else:
		change_state(LAND, true)


func start_attack() -> void:
	if try_execute():
		return
	consume(&"attack")
	if input_y() < 0:
		change_state(UP_ATTACK)
		return
	var step := 0
	if combo_timer > 0.0 and combo_step < ATTACK_STATES.size():
		step = combo_step
	change_state(ATTACK_STATES[step])


## Inimigo desequilibrado ao alcance, à frente, que pode sofrer a execução.
func find_execution_target() -> Executable:
	var best: Executable
	var best_d := INF
	for node in get_tree().get_nodes_in_group(&"executable"):
		var comp := node as Executable
		if comp == null or comp.body() == null or not comp.can_be_executed():
			continue
		var d := comp.body().global_position - global_position
		if absf(d.x) > config.execute_range or absf(d.y) > 30.0:
			continue
		if absf(d.x) > 4.0 and int(signf(d.x)) != facing:
			continue
		if absf(d.x) < best_d:
			best_d = absf(d.x)
			best = comp
	return best


## Começa a execução se houver alvo. Devolve true se trocou de estado.
func try_execute() -> bool:
	if config.execution == null or not is_on_floor():
		return false
	var target := find_execution_target()
	if target == null:
		return false
	consume(&"attack")
	execute_target = target
	return change_state(EXECUTE)


## Ações a partir do chão, por prioridade. Devolve true se trocou de estado.
func try_ground_actions() -> bool:
	if buffered(&"jump"):
		if input_y() > 0 and on_one_way_floor():
			consume(&"jump")
			drop_through()
			return true
		start_jump()
		return true
	if buffered(&"attack"):
		start_attack()
		return true
	if buffered(&"heavy") and config.heavy_attack != null:
		consume(&"heavy")
		return change_state(CHARGE)
	if buffered(&"dash") and dash_cooldown_timer <= 0.0:
		consume(&"dash")
		return change_state(DASH)
	if buffered(&"block"):
		consume(&"block")
		return change_state(PARRY)
	if try_enter_ladder():
		return true
	var target := nearest_interactable()
	if target != null and (buffered(&"interact") or buffered(&"move_up")):
		consume(&"interact")
		consume(&"move_up")
		target.interact(self)
		return true
	return false


func try_air_actions() -> bool:
	if buffered(&"jump") and coyote_timer > 0.0:
		start_jump()
		return true
	if buffered(&"attack") and input_y() > 0 and config.plunge_attack != null:
		return change_state(PLUNGE)
	if buffered(&"attack") and not air_attack_used:
		consume(&"attack")
		return change_state(AIR_ATTACK)
	if try_enter_ladder():
		return true
	if try_grab_ledge():
		return true
	return false


# --- Agachar, plataformas finas e espaço livre --------------------------------

func on_one_way_floor() -> bool:
	if not is_on_floor():
		return false
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		var body := c.get_collider() as CollisionObject2D
		if body != null and c.get_normal().y < -0.5 and body.collision_layer & MASK_ONE_WAY:
			return true
	return false


func drop_through() -> void:
	set_collision_mask_value(2, false)
	_drop_timer = 0.25
	global_position.y += 1.0
	start_fall(false)


## O corpo em pé cabe aqui? (Só paredes sólidas contam, não plataformas finas.)
func fits_at(feet: Vector2, size: Vector2) -> bool:
	var shape := RectangleShape2D.new()
	shape.size = size - Vector2(2, 1)
	var query := PhysicsShapeQueryParameters2D.new()
	query.shape = shape
	query.transform = Transform2D(0.0, feet + Vector2(0, -size.y / 2.0 - 0.5))
	query.collision_mask = MASK_WORLD
	query.exclude = [get_rid()]
	return get_world_2d().direct_space_state.intersect_shape(query, 1).is_empty()


func can_stand() -> bool:
	return fits_at(global_position, STAND_SIZE)


func _update_shapes() -> void:
	var want_crouch := state.uses_crouch_shape() or (_crouch_shape and not can_stand())
	_crouch_shape = want_crouch
	var body_size := CROUCH_SIZE if want_crouch else STAND_SIZE
	var hurt_size := HURT_CROUCH if want_crouch else HURT_STAND
	var rect := body_shape.shape as RectangleShape2D
	if rect.size != body_size:
		rect.size = body_size
		body_shape.position = Vector2(0, -body_size.y / 2.0)
	var hrect := hurt_shape.shape as RectangleShape2D
	if hrect.size != hurt_size:
		hrect.size = hurt_size
		hurt_shape.position = Vector2(0, -hurt_size.y / 2.0)


func is_crouch_shape() -> bool:
	return _crouch_shape


# --- Escadas, bordas e interação ------------------------------------------------

func overlapping_ladder() -> Ladder:
	for area in sensor.get_overlapping_areas():
		if area is Ladder:
			return area
	return null


func try_enter_ladder() -> bool:
	var found := overlapping_ladder()
	if found == null:
		return false
	var dy := input_y()
	var top := found.top_y()
	if dy < 0 and global_position.y > top + 2.0:
		ladder = found
		return change_state(CLIMB)
	if dy > 0 and is_on_floor() and absf(global_position.y - top) <= 3.0:
		ladder = found
		global_position.y = top + 2.0
		return change_state(CLIMB)
	return false


func set_one_way_collision(enabled: bool) -> void:
	set_collision_mask_value(2, enabled)


## Agarra a borda de um bloco sólido se as mãos alcançam o topo durante a
## queda (ou no ápice), segurando na direção da parede.
func try_grab_ledge() -> bool:
	if ledge_cooldown > 0.0 or velocity.y < -config.apex_threshold:
		return false
	if input_x() == 0 or input_x() != facing or not is_on_wall():
		return false
	var space := get_world_2d().direct_space_state
	var p := global_position
	var probe_x := p.x + facing * (STAND_SIZE.x / 2.0 + 4.0)
	var down := PhysicsRayQueryParameters2D.create(Vector2(probe_x, p.y - 62.0), Vector2(probe_x, p.y - 10.0), MASK_WORLD, [get_rid()])
	var hit := space.intersect_ray(down)
	if hit.is_empty() or (hit["normal"] as Vector2).y > -0.7:
		return false
	var top: float = (hit["position"] as Vector2).y
	var across := PhysicsRayQueryParameters2D.create(Vector2(p.x, top + 3.0), Vector2(p.x + facing * 24.0, top + 3.0), MASK_WORLD, [get_rid()])
	var wall := space.intersect_ray(across)
	if wall.is_empty():
		return false
	var wall_x: float = (wall["position"] as Vector2).x
	var stand := Vector2(wall_x + facing * (STAND_SIZE.x / 2.0 + 3.0), top)
	if not fits_at(stand, STAND_SIZE):
		return false
	ledge_corner = Vector2(wall_x, top)
	global_position = Vector2(wall_x - facing * (STAND_SIZE.x / 2.0), top + HAND_HEIGHT)
	velocity = Vector2.ZERO
	return change_state(LEDGE_HANG)


func nearest_interactable() -> Interactable:
	var best: Interactable
	var best_d := INF
	for area in sensor.get_overlapping_areas():
		var it := area as Interactable
		if it == null or not it.enabled:
			continue
		var d := absf(it.global_position.x - global_position.x)
		if d < best_d:
			best_d = d
			best = it
	return best


func start_dialogue(target: Interactable) -> void:
	dialogue_target = target
	change_state(INTERACT)


func start_rest(target: Interactable) -> void:
	rest_target = target
	facing = 1 if target.global_position.x >= global_position.x else -1
	change_state(KNEEL)


## Recalcula a vida máxima pelos itens equipados. Mudar o máximo não cura:
## com a vida cheia, continua cheia no novo máximo; ferido, mantém a vida atual
## (o setter de `max_hp` só corta o que passar do máximo). Assim equipar e
## desequipar uma relíquia de vida não restaura HP (BUG-001).
func refresh_stats() -> void:
	var inv := get_node_or_null("Inventory") as Inventory
	var bonus := inv.modifier(&"max_hp") if inv != null else 0
	var new_max := roundi(config.max_health) + bonus
	var was_full := vitals.current >= vitals.max_hp
	vitals.max_hp = new_max
	if was_full and not vitals.is_dead():
		vitals.current = new_max
	vitals.changed.emit(vitals.current, vitals.max_hp)


## Defesa dos itens equipados, descontada de cada golpe (mínimo 1).
func defense_bonus() -> int:
	var inv := get_node_or_null("Inventory") as Inventory
	return inv.modifier(&"defense") if inv != null else 0


## Cura `amount` de vida, sem passar do máximo. Usado pelos consumíveis.
func heal(amount: float) -> void:
	vitals.heal(roundi(amount))


func finish_rest() -> void:
	add_to_group(&"player")
	health = vitals.max_hp
	checkpoint = global_position
	health_changed.emit(health, vitals.max_hp)
	rested.emit()


func hud() -> Node:
	return get_tree().get_first_node_in_group(&"hud")


# --- Vida, dano e respawn ---------------------------------------------------------

func is_invulnerable() -> bool:
	return debug_invincible or invulnerable_timer > 0.0 or state.is_invulnerable()


## Chamado pela Hurtbox. Decide entre ignorar, aparar, defender ou sofrer o golpe.
func receive_hit(hit: HitInfo) -> int:
	if state.id == DEATH:
		return HitInfo.Result.IGNORED
	var dx := hit.source_position.x - global_position.x
	var from_front := absf(dx) < 2.0 or int(signf(dx)) == facing
	if from_front and state.id == PARRY and hit.parryable and state_time <= config.parry_window and parry_success_time < 0.0:
		parry_success_time = state_time
		counter_timer = config.counter_window
		GameTime.hitstop(config.parry_hitstop_ms)
		ImpactSpark.spawn(self, hit.contact_point, ImpactSpark.Kind.PARRY)
		_toast("Aparado")
		audio.on_hit_received(HitInfo.Result.PARRIED)
		return HitInfo.Result.PARRIED
	if from_front and (state.id == BLOCK or state.id == PARRY):
		ImpactSpark.spawn(self, hit.contact_point, ImpactSpark.Kind.BLOCK)
		audio.on_hit_received(HitInfo.Result.BLOCKED)
		GameTime.hitstop(hit.hitstop_ms * 0.5)
		velocity.x = -facing * config.block_pushback
		if not debug_invincible:
			_apply_damage(maxf(1.0, hit.damage - defense_bonus()) * config.block_damage_factor)
		if health <= 0.0:
			last_hit = hit
			change_state(DEATH, true)
		return HitInfo.Result.BLOCKED
	if is_invulnerable() or not state.can_be_hurt():
		return HitInfo.Result.IGNORED
	last_hit = hit
	_apply_damage(maxf(1.0, hit.damage - defense_bonus()))
	ImpactSpark.spawn(self, hit.contact_point, ImpactSpark.Kind.FLESH)
	audio.on_hit_received(HitInfo.Result.HIT)
	GameTime.hitstop(hit.hitstop_ms)
	if hit.shake > 0.0:
		get_tree().call_group(&"game_camera", &"shake", hit.shake, 0.18)
	change_state(DEATH if health <= 0.0 else HURT, true)
	return HitInfo.Result.HIT


func _apply_damage(amount: float) -> void:
	if amount <= 0.0:
		return
	# Health.take_damage é inteiro e respeita invulnerabilidade própria (0 aqui):
	# a invulnerabilidade do jogador continua em `is_invulnerable()`.
	vitals.take_damage(maxi(1, roundi(amount)))


## Volta ao ponto dado. Usado pelo abismo, pela morte e pelo reinício.
func respawn(at: Vector2, full_heal: bool) -> void:
	global_position = at
	velocity = Vector2.ZERO
	if full_heal:
		health = vitals.max_hp
	health_changed.emit(health, vitals.max_hp)
	invulnerable_timer = 1.0
	clear_buffers()
	hitbox.deactivate()
	sprite.modulate.a = 1.0
	set_one_way_collision(true)
	change_state(IDLE, true)


func fall_into_abyss(respawn_point: Vector2) -> void:
	if state.id == DEATH:
		return
	if not debug_invincible:
		_apply_damage(config.abyss_damage)
	if health <= 0.0:
		global_position = respawn_point
		change_state(DEATH, true)
	else:
		respawn(respawn_point, false)


func _update_blink() -> void:
	if invulnerable_timer > 0.0 and state.id != DEATH:
		sprite.visible = int(invulnerable_timer * 16.0) % 2 == 0
	else:
		sprite.visible = true


# --- Golpes dados ---------------------------------------------------------------

func _on_hit_landed(result: int, _target: Hurtbox, hit: HitInfo) -> void:
	if result == HitInfo.Result.HIT and state.id == PLUNGE:
		plunge_hit = true
	match result:
		HitInfo.Result.HIT:
			GameTime.hitstop(hit.hitstop_ms)
			ImpactSpark.spawn(self, hit.contact_point, ImpactSpark.Kind.FLESH)
			if hit.shake > 0.0:
				get_tree().call_group(&"game_camera", &"shake", hit.shake, 0.15)
		HitInfo.Result.BLOCKED:
			ImpactSpark.spawn(self, hit.contact_point, ImpactSpark.Kind.BLOCK)
			GameTime.hitstop(hit.hitstop_ms * 0.5)


func attack_damage_multiplier() -> float:
	return config.counter_damage_multiplier if counter_timer > 0.0 else 1.0


func _toast(text: String) -> void:
	var h := hud()
	if h != null:
		h.show_toast(text)
