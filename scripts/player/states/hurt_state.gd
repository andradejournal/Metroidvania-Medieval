class_name HurtState
extends PlayerState
## Recebeu dano: empurrão proporcional ao golpe, `hurt_time` s sem controle
## e invulnerabilidade de `hurt_invulnerability` s (pisca). Interrompe
## qualquer estado (entra por Player.receive_hit com force).


func can_be_hurt() -> bool:
	return false


func enter(_previous: StringName) -> void:
	var p := player
	p.hitbox.deactivate()
	p.jump_cut_done = true
	p.invulnerable_timer = config.hurt_invulnerability
	var hit := p.last_hit
	if hit != null:
		var dir := hit.push_direction(p.global_position.x)
		p.facing = -int(dir)
		p.velocity.x = dir * hit.knockback.x
		p.velocity.y = minf(p.velocity.y, hit.knockback.y)


func physics(delta: float) -> void:
	var p := player
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0.0, config.ground_deceleration * 0.5 * delta)
	p.move()
	if t() >= config.hurt_time:
		if p.is_on_floor():
			p.change_state(p.pick_locomotion())
		else:
			p.start_fall(false)
