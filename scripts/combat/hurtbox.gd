class_name Hurtbox
extends Area2D
## Área que recebe golpes. Quem decide o resultado é o dono, por `handler`.
##
## handler: func(hit: HitInfo) -> int (HitInfo.Result).
## Camadas: 5 = hurtbox do jogador, 6 = hurtbox de inimigos.

enum Team { PLAYER, ENEMY }

@export var team := Team.PLAYER:
	set(v):
		team = v
		_apply_layers()

var handler: Callable


func _ready() -> void:
	monitoring = false
	monitorable = true
	_apply_layers()


func receive(hit: HitInfo) -> int:
	if not handler.is_valid():
		return HitInfo.Result.IGNORED
	return handler.call(hit)


func _apply_layers() -> void:
	collision_mask = 0
	collision_layer = 1 << (4 if team == Team.PLAYER else 5)
