class_name CollisionOverlay
extends Node2D
## Desenha as formas de colisão (F2) por cima do mundo, em pixels inteiros.
## Azul: cenário · ciano: corpos · verde: hurtbox · vermelho: hitbox ativa ·
## amarelo: interação, escadas e abismo.

var shown := false:
	set(v):
		shown = v
		visible = v


func _ready() -> void:
	z_index = 100
	visible = shown
	process_mode = Node.PROCESS_MODE_ALWAYS


func _process(_delta: float) -> void:
	if shown:
		queue_redraw()


func _draw() -> void:
	_walk(get_tree().current_scene)


func _walk(node: Node) -> void:
	for child in node.get_children():
		if child is CollisionShape2D:
			_draw_shape(child)
		_walk(child)


func _draw_shape(cs: CollisionShape2D) -> void:
	if cs.disabled:
		return
	var poly := cs.shape as ConvexPolygonShape2D
	if poly != null:
		# Declives (escadaria de pedra): cenário em azul.
		var pts := PackedVector2Array()
		for v in poly.points:
			pts.append((cs.global_transform * v).round())
		draw_colored_polygon(pts, Color(Palette.AZUL_ACINZENTADO, 0.18))
		pts.append(pts[0])
		draw_polyline(pts, Palette.AZUL_ACINZENTADO, 1.0)
		return
	var rect := cs.shape as RectangleShape2D
	if rect == null:
		return
	var owner_obj := cs.get_parent()
	var color := Palette.AZUL_ACINZENTADO
	if owner_obj is Hitbox:
		if not (owner_obj as Hitbox).active:
			return
		color = Color(0.9, 0.2, 0.2)
	elif owner_obj is Hurtbox:
		color = Color(0.3, 0.85, 0.35)
	elif owner_obj is CharacterBody2D:
		color = Color(0.3, 0.8, 0.9)
	elif owner_obj is Area2D:
		color = Color(0.95, 0.8, 0.2)
	var r := Rect2(cs.global_position - rect.size / 2.0, rect.size)
	r.position = r.position.round()
	draw_rect(r, Color(color, 0.18))
	draw_rect(r, color, false, 1.0)
