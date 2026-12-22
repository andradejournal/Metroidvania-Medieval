class_name FollowNode
extends Node2D
## Segue a posição global de outro nó (com `offset`). Serve para pôr uma luz em volta do
## jogador numa cena gerada, sem precisar escrever o nó como filho da instância dele.

@export var target_path: NodePath
@export var offset := Vector2.ZERO

var _target: Node2D


func _ready() -> void:
	_target = get_node_or_null(target_path) as Node2D


func _process(_delta: float) -> void:
	if is_instance_valid(_target):
		global_position = _target.global_position + offset
