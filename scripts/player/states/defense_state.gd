class_name DefenseState
extends PlayerState
## PARRY e BLOCK (mesmo botão).
##
## PARRY: os primeiros `parry_window` s depois de apertar. Um golpe frontal
## aparável nessa janela é aparado (Player.receive_hit): hitstop, faísca
## metálica, inimigo desequilibrado e janela de contra-ataque, em que o
## ataque sai na hora. Sem parry, segue para BLOCK se o botão continua
## apertado. BLOCK reduz o dano frontal; costas recebem dano cheio.


func enter(_previous: StringName) -> void:
	if id == Player.PARRY:
		player.parry_success_time = -1.0


func exit(_next: StringName) -> void:
	if id == Player.PARRY:
		player.parry_success_time = -1.0


func physics(delta: float) -> void:
	var p := player
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0.0, config.ground_deceleration * delta)
	p.move()
	if not p.is_on_floor():
		p.start_fall()
		return
	if p.buffered(&"dash") and p.dash_cooldown_timer <= 0.0:
		p.consume(&"dash")
		p.change_state(Player.DASH)
		return
	if id == Player.PARRY:
		if p.parry_success_time >= 0.0:
			if p.buffered(&"attack"):
				if p.try_execute():
					return
				p.consume(&"attack")
				p.combo_timer = 0.0
				p.change_state(Player.ATTACK_01)
				return
			if t() >= p.parry_success_time + config.parry_recover_time:
				p.change_state(Player.BLOCK if p.block_held() else p.pick_locomotion())
			return
		if t() >= config.parry_window:
			p.change_state(Player.BLOCK if p.block_held() else p.pick_locomotion())
		return
	if not p.block_held():
		p.change_state(p.pick_locomotion())
