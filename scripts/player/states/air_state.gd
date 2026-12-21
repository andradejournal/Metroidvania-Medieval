class_name AirState
extends PlayerState
## JUMP_START, JUMP_RISE, JUMP_APEX e FALL.
##
## O impulso sai no primeiro quadro de JUMP_START (sem atraso). Soltar o
## botão durante a subida corta a velocidade (altura variável). A queda usa
## gravidade multiplicada. Saídas: chão (LAND), golpe aéreo, escada, borda,
## pulo de coyote.


func physics(delta: float) -> void:
	var p := player
	if id != Player.JUMP_START and not p.jump_cut_done and p.velocity.y < 0.0 and not p.jump_held():
		p.velocity.y *= config.jump_cut_multiplier
		p.jump_cut_done = true
	p.apply_gravity(delta)
	var dir := p.input_x()
	if dir != 0:
		p.facing = dir
	p.air_move(delta)
	if p.try_air_actions():
		return
	var vy_before := p.velocity.y
	p.move()
	if p.is_on_floor() and vy_before >= 0.0:
		p.land(vy_before)
		return
	if id == Player.JUMP_START and t() < config.jump_start_time:
		return
	var vy := p.velocity.y
	var next := id
	if vy < -config.apex_threshold:
		next = Player.JUMP_RISE
	elif vy <= config.apex_threshold:
		next = Player.FALL if id == Player.FALL else Player.JUMP_APEX
	else:
		next = Player.FALL
	if next != id:
		p.change_state(next)
