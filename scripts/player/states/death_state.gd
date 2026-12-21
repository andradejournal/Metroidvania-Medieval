class_name DeathState
extends PlayerState
## Vida zerada: cai sem controle, some aos poucos e volta no último ponto
## de descanso (oratório) com a vida cheia.


func can_be_hurt() -> bool:
	return false


func is_invulnerable() -> bool:
	return true


func enter(_previous: StringName) -> void:
	var p := player
	p.hitbox.deactivate()
	p.clear_buffers()
	if p.last_hit != null:
		p.velocity.x = p.last_hit.push_direction(p.global_position.x) * p.last_hit.knockback.x * 0.6


func exit(_next: StringName) -> void:
	player.sprite.modulate.a = 1.0


func physics(delta: float) -> void:
	var p := player
	p.apply_gravity(delta)
	p.velocity.x = move_toward(p.velocity.x, 0.0, config.ground_deceleration * 0.4 * delta)
	p.move()
	var fade_start := config.death_time * 0.45
	if t() > fade_start:
		p.sprite.modulate.a = clampf(1.0 - (t() - fade_start) / (config.death_time - fade_start), 0.0, 1.0)
	if t() >= config.death_time:
		p.respawn(p.checkpoint, true)
