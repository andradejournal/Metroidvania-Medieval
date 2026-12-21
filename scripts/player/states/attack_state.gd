class_name AttackState
extends PlayerState
## ATTACK_01, ATTACK_02 e ATTACK_03: combo de três golpes no chão.
##
## Fases em segundos (AttackData): preparação, ativo (hitbox ligada) e
## recuperação. Um novo ataque apertado durante o golpe fica guardado e
## encadeia o próximo ao fim do ativo + cancel_delay. Na recuperação, a
## esquiva e a defesa interrompem. Depois do golpe, `combo_window` segundos
## para continuar o combo a partir da locomoção.

var index := 0
var data: AttackData
var _queued := false


func _init(p_player: Player, p_id: StringName, p_animation: StringName, p_allowed: Array[StringName], p_index: int) -> void:
	super(p_player, p_id, p_animation, p_allowed)
	index = p_index


func enter(_previous: StringName) -> void:
	data = config.attacks[index]
	player.combo_step = index + 1
	_queued = false
	var dir := player.input_x()
	if dir != 0:
		player.facing = dir
	player.velocity.x *= 0.3


func exit(next: StringName) -> void:
	player.hitbox.deactivate()
	if not Player.ATTACK_STATES.has(next):
		player.combo_timer = config.combo_window


func physics(delta: float) -> void:
	var p := player
	var tt := t()
	p.apply_gravity(delta)
	if tt < data.advance_time:
		p.velocity.x = p.facing * data.advance_speed
	else:
		p.velocity.x = move_toward(p.velocity.x, 0.0, config.ground_deceleration * delta)
	p.move()
	var in_active := tt >= data.startup and tt < data.startup + data.active
	if in_active and not p.hitbox.active:
		p.hitbox.activate(data.make_hit(p, p.attack_damage_multiplier()), data.hitbox, p.facing)
	elif not in_active and p.hitbox.active:
		p.hitbox.deactivate()
	p.sprite.set_progress(tt / data.total())
	if p.buffered(&"attack") and tt >= data.startup * 0.5:
		p.consume(&"attack")
		_queued = true
	if not p.is_on_floor():
		p.start_fall()
		return
	if tt >= data.startup + data.active + data.cancel_delay:
		if _queued and index + 1 < config.attacks.size():
			p.change_state(Player.ATTACK_STATES[index + 1])
			return
		if p.buffered(&"dash") and p.dash_cooldown_timer <= 0.0:
			p.consume(&"dash")
			p.change_state(Player.DASH)
			return
		if p.buffered(&"block"):
			p.consume(&"block")
			p.change_state(Player.PARRY)
			return
	if tt >= data.total():
		p.change_state(p.pick_locomotion())
