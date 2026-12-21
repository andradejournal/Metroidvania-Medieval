class_name Interactable
extends Area2D
## Algo com que o jogador interage (E, ↑ ou Y no gamepad).
## Camada 9. O jogador encontra o mais próximo pelo próprio sensor.

enum Kind { TALK, REST }

@export var kind := Kind.TALK
## Texto do aviso no HUD.
@export var prompt := "Falar"
@export var speaker := ""
@export_multiline var lines: PackedStringArray = []
@export var enabled := true
## Largura da área de interação.
@export var reach := Vector2(40, 64)


func _ready() -> void:
	collision_layer = 1 << 8
	collision_mask = 0
	monitoring = false
	monitorable = true
	if get_child_count() == 0:
		var shape := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = reach
		shape.shape = rect
		shape.position = Vector2(0, -reach.y / 2.0)
		add_child(shape)


func interact(player: Player) -> void:
	match kind:
		Kind.TALK:
			player.start_dialogue(self)
		Kind.REST:
			player.start_rest(self)
