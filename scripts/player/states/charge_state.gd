class_name ChargeState
extends PlayerState
## CHARGE: o jogador segura `heavy` e junta força para o golpe de peso.
##
## Soltar depois de `charge_time` dispara HEAVY_ATTACK. Soltar antes cancela
## sem custo. Esquiva e defesa interrompem a qualquer momento. Fica
## vulnerável enquanto carrega (é o preço do golpe).

var _flashed := false


func enter(_previous: StringName) -> void:
	player.velocity.x *= config.charge_move_factor
	_flashed = false


func physics(delta: float) -> void:
	var p := player
	var tt := t()
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0.0, config.ground_deceleration * delta)
	p.move()
	if not p.is_on_floor():
		p.start_fall()
		return
	if tt >= config.charge_time and not _flashed:
		_flashed = true
		ImpactSpark.spawn(p, p.global_position + Vector2(p.facing * 22, -56), ImpactSpark.Kind.GLINT)
	# A animação roda até o fim da carga e segura o último quadro.
	p.sprite.set_progress(minf(tt / config.charge_time, 1.0))
	if p.buffered(&"dash") and p.dash_cooldown_timer <= 0.0:
		p.consume(&"dash")
		p.change_state(Player.DASH)
		return
	if p.buffered(&"block"):
		p.consume(&"block")
		p.change_state(Player.PARRY)
		return
	if not p.heavy_held():
		if tt >= config.charge_time:
			p.change_state(Player.HEAVY_ATTACK)
		else:
			p.change_state(p.pick_locomotion())
