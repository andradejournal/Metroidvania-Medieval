class_name VisivelPorMarco
extends Node
## Mostra ou esconde nós conforme um marco do Prólogo. Hoje: o comboio (NPCs e carroça) some
## de P04 quando parte (`comboio_partiu`). Interativos escondidos ficam desligados.

@export var marco: StringName
## true: os alvos aparecem só com o marco; false: somem com o marco.
@export var visivel_com_marco := false
@export var alvos: Array[NodePath] = []


func _ready() -> void:
	add_to_group(PrologoMarcos.GRUPO)
	_aplicar(PrologoMarcos.tem(marco))


func _on_marco(nome: StringName) -> void:
	if nome == marco:
		_aplicar(true)


func _aplicar(marcado: bool) -> void:
	var ver := marcado == visivel_com_marco
	for np in alvos:
		var n := get_node_or_null(np)
		if n == null:
			continue
		if n is CanvasItem:
			(n as CanvasItem).visible = ver
		for it in _descendentes(n):
			if it is Interactable:
				(it as Interactable).enabled = ver


func _descendentes(n: Node) -> Array[Node]:
	var out: Array[Node] = [n]
	for c in n.get_children():
		out.append_array(_descendentes(c))
	return out
