class_name InteractState
extends PlayerState
## Conversa com um NPC. Parado; interação, pulo ou ataque avançam o
## diálogo. Termina quando o HUD não tem mais falas.


func enter(_previous: StringName) -> void:
	var p := player
	p.velocity.x = 0.0
	var target := p.dialogue_target
	if target != null:
		p.facing = 1 if target.global_position.x >= p.global_position.x else -1
		var h := p.hud()
		if h != null:
			h.open_dialogue(target.speaker, target.lines)


func exit(_next: StringName) -> void:
	var h := player.hud()
	if h != null:
		h.close_dialogue()


func physics(delta: float) -> void:
	var p := player
	p.apply_gravity(delta)
	p.move()
	for action: StringName in [&"interact", &"attack", &"jump"]:
		if p.buffered(action):
			p.clear_buffers()
			var h := p.hud()
			if h == null or not h.advance_dialogue():
				p.change_state(Player.IDLE)
			return
