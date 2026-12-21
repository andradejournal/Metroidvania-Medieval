class_name CrouchState
extends PlayerState
## Agachado (↓). Corpo e hurtbox com 38/40 px. Anda devagar agachado.
## Não levanta enquanto houver teto baixo. ↓ + pulo numa plataforma fina
## desce por ela. A esquiva sai daqui também.


func uses_crouch_shape() -> bool:
	return true


func physics(delta: float) -> void:
	var p := player
	p.apply_gravity(delta)
	var stand_ok := p.can_stand()
	if p.buffered(&"jump"):
		if p.on_one_way_floor():
			p.consume(&"jump")
			p.drop_through()
			return
		if stand_ok:
			p.start_jump()
			return
	if p.buffered(&"dash") and p.dash_cooldown_timer <= 0.0:
		p.consume(&"dash")
		p.change_state(Player.DASH)
		return
	var dir := p.input_x()
	if dir != 0:
		p.facing = dir
	p.ground_move(delta, dir * config.crouch_speed)
	p.move()
	p.sprite.play(&"crouch_walk" if dir != 0 else &"crouch")
	if not p.is_on_floor():
		p.start_fall()
		return
	if p.input_y() <= 0 and stand_ok:
		p.change_state(p.pick_locomotion())
