class_name KillZone
extends Area2D
## Abismo: quem cai aqui volta ao `respawn_point` (jogador perde vida;
## inimigos morrem).

@export var respawn_point: NodePath


func _ready() -> void:
	collision_layer = 0
	collision_mask = (1 << 2) | (1 << 3)
	monitoring = true
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node2D) -> void:
	if body is Player:
		var marker := get_node(respawn_point) as Node2D
		(body as Player).fall_into_abyss.call_deferred(marker.global_position)
	elif body.has_method("die_in_abyss"):
		body.call_deferred("die_in_abyss")
