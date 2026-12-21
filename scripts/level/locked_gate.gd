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
	# Grade de ferro: duas travessas, barras verticais e fechadura dourada.
	var left := -size.x / 2.0
	var top := -size.y
	draw_rect(Rect2(left, top, size.x, size.y), Color(Palette.SOMBRA_PROFUNDA, 0.85))
	for x in range(int(left) + 2, int(left + size.x), 5):
		draw_rect(Rect2(x, top, 2, size.y), Palette.PEDRA_ESCURA)
		draw_rect(Rect2(x, top, 1, size.y), Palette.PEDRA_ENVELHECIDA)
	for y in [top + 8.0, top + size.y * 0.5, top + size.y - 10.0]:
		draw_rect(Rect2(left, y, size.x, 3), Palette.PEDRA_ESCURA)
		draw_rect(Rect2(left, y, size.x, 1), Palette.PEDRA_ENVELHECIDA)
	draw_rect(Rect2(-2, top + size.y * 0.5 - 3, 4, 6), Palette.DOURADO_ANTIGO)
	draw_rect(Rect2(left - 2, top - 2, size.x + 4, 3), Palette.PEDRA_ESCURA)
