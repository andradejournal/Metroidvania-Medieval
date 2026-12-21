@tool
class_name Passage
extends Area2D
## Passagem para outra fase. Quando o jogador entra na área, o autoload
## SceneTransition carrega `target_scene` e põe o jogador no Marker2D `entry`.
## A posição do nó é o canto superior esquerdo da área.

@export_file("*.tscn") var target_scene := ""
## Nome do Marker2D de chegada na cena de destino.
@export var entry: StringName = &"Entrada"
@export var size := Vector2i(24, 288):
	set(v):
		size = v
		_update_shape()


func _ready() -> void:
	_update_shape()
	if Engine.is_editor_hint():
		return
	collision_layer = 0
	collision_mask = 1 << 2  # jogador
	monitoring = true
	body_entered.connect(_on_body_entered)


func _update_shape() -> void:
	var shape := get_node_or_null("Forma") as CollisionShape2D
	if shape == null:
		shape = CollisionShape2D.new()
		shape.name = "Forma"
		add_child(shape)
	var rect := RectangleShape2D.new()
	rect.size = Vector2(size)
	shape.shape = rect
	shape.position = Vector2(size) / 2.0


func _on_body_entered(body: Node2D) -> void:
	if body is Player and target_scene != "":
		SceneTransition.go_to(target_scene, entry)
