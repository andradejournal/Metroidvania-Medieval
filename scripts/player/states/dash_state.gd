class_name DashState
extends PlayerState
## Esquiva rasteira: corpo baixo (38 px), velocidade constante
## distância/duração, colide com paredes (move_and_slide). Invulnerável
## nos primeiros `dash_invulnerability` s. Recarga conta a partir do fim.
## Ao terminar sob teto baixo, continua agachado.


func uses_crouch_shape() -> bool:
	return true


func is_invulnerable() -> bool:
	return player.state_time < config.dash_invulnerability


func enter(_previous: StringName) -> void:
	var dir := player.input_x()
	if dir != 0:
		player.facing = dir
	player.velocity.y = 0.0


func exit(_next: StringName) -> void:
	player.dash_cooldown_timer = config.dash_cooldown


func physics(delta: float) -> void:
	var p := player
	p.apply_gravity(delta)
	p.velocity.x = p.facing * config.dash_distance / config.dash_duration
	p.move()
	if not p.is_on_floor():
		p.velocity.x = p.facing * config.run_speed
		p.start_fall()
		return
	if p.buffered(&"jump") and t() >= config.dash_duration * 0.5 and p.can_stand():
		p.start_jump()
		return
	if t() >= config.dash_duration:
		var dir := p.input_x()
		p.velocity.x = dir * p.ground_speed() if dir == p.facing else 0.0
		if not p.can_stand():
			p.change_state(Player.CROUCH)
		else:
			p.change_state(p.pick_locomotion())
