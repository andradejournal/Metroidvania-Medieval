class_name LockedGate
extends StaticBody2D
## Portão trancado (chave-fechadura). A posição é o pé da porta, no centro.
## Quando o jogador chega com `required_item` no Inventory, a porta abre e
## fica aberta. Sem a chave, mostra o aviso no HUD.

@export var required_item: ItemData
@export var size := Vector2(20, 120)
@export var locked_text := "Trancado. Falta a chave."
@export var open_text := "A poterna se abre."

var opened := false
var _shape: CollisionShape2D
var _area: Area2D


func _ready() -> void:
	add_to_group(&"gate")
	collision_layer = 1
	collision_mask = 0
	_shape = CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = size
	_shape.shape = rect
	_shape.position = Vector2(0, -size.y / 2.0)
	add_child(_shape)

	_area = Area2D.new()
	_area.collision_layer = 0
	_area.collision_mask = 1 << 2 # jogador (camada 3)
	var zone := CollisionShape2D.new()
	var zone_rect := RectangleShape2D.new()
	zone_rect.size = Vector2(size.x + 48, size.y)
	zone.shape = zone_rect
	zone.position = Vector2(0, -size.y / 2.0)
	_area.add_child(zone)
	add_child(_area)
	_area.body_entered.connect(_on_body_entered)
	queue_redraw()


func _on_body_entered(body: Node2D) -> void:
	if opened or not body is Player:
		return
	var inv := body.get_node_or_null("Inventory") as Inventory
	if inv != null and required_item != null and inv.has(required_item.id):
		_open()
	else:
		_toast(locked_text)


func _open() -> void:
	opened = true
	_shape.set_deferred("disabled", true)
	visible = false
	_toast(open_text)


func _toast(text: String) -> void:
	var hud: Node = get_tree().get_first_node_in_group(&"hud")
	if hud != null and hud.has_method("show_toast"):
		hud.show_toast(text)


func _draw() -> void:
	if opened:
		return
	var door := Rect2(-size.x / 2.0, -size.y, size.x, size.y)
	draw_rect(door, Palette.BORDO_PROFUNDO)
	draw_rect(Rect2(door.position.x, door.position.y, size.x, 1), Palette.DOURADO_ANTIGO)
	for y in [-size.y * 0.3, -size.y * 0.7]:
		draw_rect(Rect2(door.position.x, y, size.x, 2), Palette.PEDRA_ESCURA)
	draw_rect(Rect2(-1, -size.y * 0.5, 2, 2), Palette.DOURADO_ANTIGO)
