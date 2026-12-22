class_name ExecuteState
extends PlayerState
## EXECUTE (golpe de misericórdia): finaliza um inimigo desequilibrado.
##
## Entra com `player.execute_target` já definido. Invulnerável do começo ao
## fim. Na marca `startup` o alvo morre, com hitstop, tremor de câmera e
## uma pequena cura. Se o alvo some antes (morreu por outro motivo), o
## golpe segue sem efeito.

var _done := false


func is_invulnerable() -> bool:
	return true


func can_be_hurt() -> bool:
	return false


func enter(_previous: StringName) -> void:
	_done = false
	var p := player
	p.consume(&"attack")
	p.velocity.x = 0.0
	var target := p.execute_target
	if is_instance_valid(target):
		p.facing = 1 if target.body().global_position.x >= p.global_position.x else -1
		target.begin(p)


func exit(_next: StringName) -> void:
	var target := player.execute_target
	# Cancelado antes do golpe: devolve o inimigo à luta.
	if not _done and is_instance_valid(target):
		target.release()
	player.execute_target = null


func physics(delta: float) -> void:
	var p := player
	var data := config.execution
	var tt := t()
	p.apply_gravity(delta)
	p.velocity.x = 0.0
	p.move()
	p.sprite.set_progress(tt / data.total())
	if not _done and tt >= data.startup:
		_done = true
		_strike()
	if tt >= data.total():
		p.change_state(p.pick_locomotion())


func _strike() -> void:
	var p := player
	var target := p.execute_target
	if not is_instance_valid(target):
		return
	var point: Vector2 = target.body().global_position + Vector2(0, -50)
	target.strike(p)
	ImpactSpark.spawn(p, point, ImpactSpark.Kind.FLESH)
	GameTime.hitstop(config.execute_hitstop_ms)
	p.get_tree().call_group(&"game_camera", &"shake", 3.0, 0.2)
	p.heal(config.execute_heal)
	p.audio.play("acerto_carne", 2.0, 0.04)

