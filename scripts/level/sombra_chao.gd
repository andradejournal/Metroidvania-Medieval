extends Polygon2D
## Sombra de contato da sala, projetada sobre o piso abaixo dos pés.

const DISTANCIA_MAXIMA := 100.0

@onready var jogador := get_parent().get_node_or_null("Niketas") as CharacterBody2D


func _physics_process(_delta: float) -> void:
	if not is_instance_valid(jogador):
		visible = false
		return
	var pe := jogador.global_position
	var consulta := PhysicsRayQueryParameters2D.create(
		pe - Vector2(0, 2), pe + Vector2(0, DISTANCIA_MAXIMA), 3, [jogador.get_rid()]
	)
	var contato := get_world_2d().direct_space_state.intersect_ray(consulta)
	visible = not contato.is_empty()
	if not visible:
		return
	var chao: Vector2 = contato.position
	var altura := maxf(0.0, chao.y - pe.y)
	global_position = (chao + Vector2(0, 2)).round()
	color = Color(0.08, 0.05, 0.04, 0.38 * (1.0 - altura / DISTANCIA_MAXIMA))
	scale.x = 1.0 + altura / 160.0
