class_name ItemPickup
extends Area2D
## Item no mundo. Some quando o jogador passa por ele e vai para o Inventory
## dele. A posição é o centro do item.

@export var item: ItemData
@export var amount := 1

var _taken := false


func _ready() -> void:
	collision_layer = 0
	collision_mask = 1 << 2 # jogador (camada 3)
	monitoring = true
	var shape := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = Vector2(24, 28)
	shape.shape = rect
	add_child(shape)
	body_entered.connect(_on_body_entered)
	queue_redraw()


func _on_body_entered(body: Node2D) -> void:
	if _taken or item == null or not body is Player:
		return
	var inv := body.get_node_or_null("Inventory") as Inventory
	if inv == null or inv.add(item, amount) == 0:
		return
	_taken = true
	if item.is_equippable():
		inv.equip(item)
	set_deferred("monitoring", false)
	hide()
	var hud: Node = get_tree().get_first_node_in_group(&"hud")
	if hud != null and hud.has_method("show_toast"):
		hud.show_toast("Obtido: %s" % item.display_name)


func _draw() -> void:
	if _taken or item == null:
		return
	var key := item.category == ItemData.Category.KEY
	var fill: Color = Palette.DOURADO_ANTIGO if key else Palette.VERDE_OLIVA
	var pts := PackedVector2Array([Vector2(0, -12), Vector2(7, -5), Vector2(0, 2), Vector2(-7, -5)])
	draw_colored_polygon(pts, fill)
	draw_polyline(pts + PackedVector2Array([pts[0]]), Palette.SOMBRA_PROFUNDA, 1.0)
