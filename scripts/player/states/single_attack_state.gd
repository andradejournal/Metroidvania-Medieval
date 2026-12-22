class_name SingleAttackState
extends PlayerState
## Golpe único no chão, sem combo: UP_ATTACK (corte de arrombar) e
## HEAVY_ATTACK (golpe de peso). Os dados vêm de `config.<data_key>`.
##
## Mesmas fases do AttackState (preparação, ativo, recuperação). Na
## recuperação tardia a esquiva e a defesa interrompem.

var data_key: StringName
var data: AttackData


func _init(p_player: Player, p_id: StringName, p_animation: StringName, p_allowed: Array[StringName], p_data_key: StringName) -> void:
	super(p_player, p_id, p_animation, p_allowed)
	data_key = p_data_key


func enter(_previous: StringName) -> void:
	data = config.get(data_key)
	player.consume(&"attack")
	player.velocity.x *= 0.3


func exit(_next: StringName) -> void:
	player.hitbox.deactivate()
	player.combo_timer = 0.0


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
	if not p.is_on_floor():
		p.start_fall()
		return
	if tt >= data.startup + data.active + data.cancel_delay:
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
