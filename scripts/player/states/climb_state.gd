class_name ClimbState
extends PlayerState
## Escada (↑ para subir, ↓ para descer). Sem gravidade, centralizado na
## escada, atravessa plataformas finas. Pulo solta da escada. No topo, fica
## de pé sobre a plataforma; no pé, volta ao chão.


func enter(_previous: StringName) -> void:
	var p := player
	p.velocity = Vector2.ZERO
	p.global_position.x = p.ladder.global_position.x
	p.set_one_way_collision(false)
	p.air_attack_used = false


func exit(_next: StringName) -> void:
	player.set_one_way_collision(true)


func physics(_delta: float) -> void:
	var p := player
	var dy := p.input_y()
	p.velocity = Vector2(0.0, dy * config.climb_speed)
	p.move()
	if p.buffered(&"jump"):
		p.consume(&"jump")
		p.velocity = Vector2(p.input_x() * config.walk_speed, -config.jump_velocity * 0.55)
		p.running_air = false
		p.jump_cut_done = true
		p.change_state(Player.JUMP_RISE)
		return
	var top := p.ladder.top_y()
	if p.global_position.y <= top:
		p.global_position.y = top - 0.01
		p.velocity = Vector2.ZERO
		p.change_state(Player.IDLE)
		return
	if dy > 0 and p.is_on_floor():
		p.change_state(Player.IDLE)
		return
	if p.overlapping_ladder() == null:
		p.start_fall(false)
