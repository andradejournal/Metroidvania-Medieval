class_name LandState
extends PlayerState
## Aterrissagem. Leve: 0,06 s, encerra assim que houver direção.
## Pesada (queda rápida): 0,16 s com velocidade reduzida. Pulo, golpe,
## esquiva e defesa interrompem a qualquer momento.

var _hard := false


func enter(_previous: StringName) -> void:
	_hard = player.landing_speed >= config.hard_landing_speed
	if _hard:
		player.velocity.x *= config.hard_landing_speed_factor
		player.get_tree().call_group(&"game_camera", &"shake", 1.0, 0.08)


func physics(delta: float) -> void:
	var p := player
	p.apply_gravity(delta)
	if p.try_ground_actions():
		return
	var dir := p.input_x()
	if dir != 0:
		p.facing = dir
	var speed := p.ground_speed() * (config.hard_landing_speed_factor if _hard else 1.0)
	p.ground_move(delta, dir * speed)
	p.move()
	if not p.is_on_floor():
		p.start_fall()
		return
	var duration := config.hard_landing_time if _hard else config.soft_landing_time
	if t() >= duration or (not _hard and dir != 0):
		if p.input_y() > 0:
			p.change_state(Player.CROUCH)
		else:
			p.change_state(p.pick_locomotion())
