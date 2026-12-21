class_name AirAttackState
extends PlayerState
## Golpe aéreo: um por salto. A gravidade e o controle aéreo continuam;
## a direção fica travada. Tocar o chão cancela a recuperação (LAND).

var data: AttackData


func enter(_previous: StringName) -> void:
	data = config.air_attack
	player.air_attack_used = true


func exit(_next: StringName) -> void:
	player.hitbox.deactivate()


func physics(delta: float) -> void:
	var p := player
	var tt := t()
	if not p.jump_cut_done and p.velocity.y < 0.0 and not p.jump_held():
		p.velocity.y *= config.jump_cut_multiplier
		p.jump_cut_done = true
	p.apply_gravity(delta)
	var keep := p.facing
	p.air_move(delta)
	p.facing = keep
	var in_active := tt >= data.startup and tt < data.startup + data.active
	if in_active and not p.hitbox.active:
		p.hitbox.activate(data.make_hit(p, p.attack_damage_multiplier()), data.hitbox, p.facing)
	elif not in_active and p.hitbox.active:
		p.hitbox.deactivate()
	p.sprite.set_progress(tt / data.total())
	var vy_before := p.velocity.y
	p.move()
	if p.is_on_floor() and vy_before >= 0.0:
		p.land(vy_before)
		return
	if tt >= data.total():
		p.change_state(Player.FALL)
