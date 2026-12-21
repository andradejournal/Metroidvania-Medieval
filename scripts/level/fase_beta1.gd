class_name FaseBeta1
extends Node2D
## Controlador da Fase Beta 1 (O Cais e a Muralha). Por enquanto só cuida do
## uso de consumíveis: H gasta um ramo de arruda ou um pão de cevada do
## inventário do Niketas. Com a vida cheia, não gasta nada.

@export var player_path: NodePath = ^"Niketas"


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed(&"hp_heal"):
		use_consumable()
		get_viewport().set_input_as_handled()


## Devolve true se um consumível foi usado.
func use_consumable() -> bool:
	var player := get_node_or_null(player_path) as Player
	if player == null:
		return false
	var inv := player.get_node_or_null("Inventory") as Inventory
	if inv == null:
		return false
	if player.health >= player.config.max_health:
		_toast("Vida cheia.")
		return false
	var consumables := inv.items(ItemData.Category.CONSUMABLE)
	if consumables.is_empty():
		_toast("Sem ervas nem pão.")
		return false
	var item: ItemData = consumables[0]
	var before := player.health
	if not inv.use(item):
		return false
	_toast("Curou %d de vida." % int(player.health - before))
	return true


func _toast(text: String) -> void:
	var hud: Node = get_tree().get_first_node_in_group(&"hud")
	if hud != null and hud.has_method("show_toast"):
		hud.show_toast(text)
