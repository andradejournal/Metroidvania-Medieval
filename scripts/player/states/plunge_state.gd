class_name PlungeState
extends PlayerState
## PLUNGE (queda sagrada): estocada vertical no ar, com baixo + ataque.
##
## Cai em velocidade fixa com a hitbox sob os pés. Acertar um inimigo
## quica o jogador para cima (e devolve o golpe aéreo, como um pogo).
## Tocar o chão termina a queda numa aterrissagem pesada.

var data: AttackData


func enter(_previous: StringName) -> void:
	data = config.plunge_attack
	player.consume(&"attack")
	player.plunge_hit = false
	player.velocity.x *= 0.25
	player.velocity.y = config.plunge_speed
	player.hitbox.activate(data.make_hit(player, player.attack_damage_multiplier()), data.hitbox, player.facing)


func exit(_next: StringName) -> void:
	player.hitbox.deactivate()


func physics(delta: float) -> void:
	var p := player
	p.velocity.y = config.plunge_speed
	p.velocity.x = move_toward(p.velocity.x, 0.0, config.air_acceleration * delta)
	p.sprite.set_progress(minf(t() / 0.2, 1.0))
	if p.plunge_hit:
		p.plunge_hit = false
		p.velocity.y = -config.plunge_bounce
		p.air_attack_used = false
		p.jump_cut_done = true
		p.change_state(Player.JUMP_RISE)
		return
	var vy_before := p.velocity.y
	p.move()
	if p.is_on_floor():
		p.land(maxf(vy_before, config.hard_landing_speed))
		return
	if t() >= data.active:
		p.change_state(Player.FALL)
