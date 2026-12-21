class_name PrayerState
extends PlayerState
## KNEEL e PRAY: diante do oratório, Niketas ajoelha e faz o sinal da cruz
## (tradição bizantina: testa, peito, ombro direito, ombro esquerdo).
## No fim recupera a vida e o oratório vira ponto de retorno.
## Sem efeitos mágicos: só a animação e uma mensagem discreta.


func enter(_previous: StringName) -> void:
	player.velocity.x = 0.0


func physics(delta: float) -> void:
	var p := player
	p.apply_gravity(delta)
	p.move()
	if id == Player.KNEEL:
		if t() >= config.kneel_time:
			p.change_state(Player.PRAY)
		return
	if t() >= config.pray_time:
		p.finish_rest()
		var h := p.hud()
		if h != null:
			h.show_toast("Descanso: vida restaurada")
		p.clear_buffers()
		p.change_state(Player.IDLE)
