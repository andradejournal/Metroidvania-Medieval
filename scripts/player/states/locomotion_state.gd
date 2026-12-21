class_name LocomotionState
extends PlayerState
## IDLE, WALK, RUN e TURN: locomoção no chão.
##
## Entrada: chão sem ação pendente. Saída: qualquer ação do chão
## (pulo, golpe, esquiva, defesa, escada, interação), agachar com ↓,
## queda ao perder o chão (com coyote time). TURN só troca a animação:
## a direção e a aceleração respondem no mesmo quadro.


func physics(delta: float) -> void:
	var p := player
	p.apply_gravity(delta)
	if p.try_ground_actions():
		return
	if p.input_y() > 0:
		p.change_state(Player.CROUCH)
		return
	var dir := p.input_x()
	p.ground_move(delta, dir * p.ground_speed())
	p.move()
	if not p.is_on_floor():
		p.start_fall()
		return
	if dir != 0 and dir != p.facing:
		p.facing = dir
		p.change_state(Player.TURN)
		return
	if id == Player.TURN and t() < config.turn_time:
		return
	var next := p.pick_locomotion()
	if next != id:
		p.change_state(next)
