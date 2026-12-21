class_name FloatingNumber
extends Label
## Número de dano que sobe e some (para testar valores no boneco e no inimigo).


static func spawn(context: Node, at: Vector2, amount: float) -> void:
	var n := FloatingNumber.new()
	n.text = str(roundi(amount))
	n.add_theme_font_size_override("font_size", 8)
	n.add_theme_color_override("font_color", Palette.MARFIM)
	n.add_theme_color_override("font_shadow_color", Palette.SOMBRA_PROFUNDA)
	n.add_theme_constant_override("shadow_offset_x", 1)
	n.add_theme_constant_override("shadow_offset_y", 1)
	n.top_level = true
	n.z_index = 30
	n.position = (at + Vector2(-6, -8)).round()
	context.get_tree().current_scene.add_child(n)


var _age := 0.0


func _process(delta: float) -> void:
	_age += delta
	position.y -= 18.0 * delta
	position = Vector2(position.x, position.y)
	modulate.a = clampf(1.5 - _age * 2.0, 0.0, 1.0)
	if _age > 0.75:
		queue_free()
