@tool
class_name Ladder
extends Area2D
## Escada de madeira. A posição é o topo, no centro. `height` em pixels.
## Desenha o segmento `escada.png` repetido e cria a área de subida
## (camada 10). O topo deve coincidir com uma plataforma fina.

const SEGMENT := preload("res://assets/environment/cais_jogavel/escada.png")

@export var height := 112:
	set(v):
		height = maxi(16, v)
		_rebuild()
## Textura do segmento (repete em y). Vazio = a escada de madeira. A corda da D08 usa corda.png.
@export var segment: Texture2D
## Largura desenhada do segmento.
@export var segment_width := 20


func _ready() -> void:
	collision_layer = 1 << 9
	collision_mask = 0
	monitoring = false
	monitorable = true
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_rebuild()


func top_y() -> float:
	return global_position.y


func _rebuild() -> void:
	if not is_inside_tree():
		return
	var shape := get_node_or_null("Forma") as CollisionShape2D
	if shape == null:
		shape = CollisionShape2D.new()
		shape.name = "Forma"
		add_child(shape)
	var rect := RectangleShape2D.new()
	rect.size = Vector2(12, height + 10)
	shape.shape = rect
	shape.position = Vector2(0, (height - 10) / 2.0)
	queue_redraw()


func _draw() -> void:
	draw_texture_rect(segment if segment != null else SEGMENT,
		Rect2(-segment_width / 2.0, 0, segment_width, height), true)
