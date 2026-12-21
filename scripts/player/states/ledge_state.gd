class_name LedgeState
extends PlayerState
## LEDGE_HANG: pendurado na borda (mãos 52 px acima dos pés).
## ↑, pulo ou segurar para a parede: sobe (LEDGE_CLIMB). ↓ ou direção
## oposta: solta. LEDGE_CLIMB leva `ledge_climb_time` s: primeiro ergue o
## corpo, depois passa por cima da borda.

var _start := Vector2.ZERO
var _target := Vector2.ZERO


func enter(_previous: StringName) -> void:
	var p := player
	p.velocity = Vector2.ZERO
	p.air_attack_used = false
	if id == Player.LEDGE_CLIMB:
		_start = p.global_position
		_target = p.ledge_corner + Vector2(p.facing * (Player.STAND_SIZE.x / 2.0 + 3.0), -0.01)


func physics(_delta: float) -> void:
	var p := player
	if id == Player.LEDGE_HANG:
		p.velocity = Vector2.ZERO
		var dx := p.input_x()
		if p.input_y() > 0 or (dx != 0 and dx != p.facing):
			p.ledge_cooldown = 0.3
			p.start_fall(false)
			return
		if p.buffered(&"jump") or p.input_y() < 0 or (dx == p.facing and t() > 0.15):
			p.consume(&"jump")
			p.change_state(Player.LEDGE_CLIMB)
		return
	var k := clampf(t() / config.ledge_climb_time, 0.0, 1.0)
	if k < 0.6:
		var up := k / 0.6
		p.global_position = Vector2(_start.x, lerpf(_start.y, _target.y, up)).round()
	else:
		var over := (k - 0.6) / 0.4
		p.global_position = Vector2(lerpf(_start.x, _target.x, over), _target.y).round()
	if k >= 1.0:
		p.global_position = _target
		p.velocity = Vector2.ZERO
		p.change_state(Player.IDLE)
