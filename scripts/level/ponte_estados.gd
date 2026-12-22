class_name PonteEstados
extends Node2D
## Estados de arte da ponte do Genuso (V03): "ida", "emboscada" e "apos".
## Só liga e desliga os filhos Ida, Emboscada e Apos; a colisão é a mesma nos três.
## O estado fica em `estado_global` (estático): vale para a sessão e sobrevive à troca de cena, então
## o dano não se desfaz sozinho. A máquina narrativa (etapa 5) só precisa chamar `definir_estado`.

const ESTADOS: Array[StringName] = [&"ida", &"emboscada", &"apos"]
static var estado_global: StringName = &"ida"

@export var estado: StringName = &""  ## vazio = usa o estado global da sessão


func _ready() -> void:
	if estado != &"":
		estado_global = estado
	_aplicar()


func definir_estado(novo: StringName) -> void:
	if novo in ESTADOS:
		estado_global = novo
		_aplicar()


func _aplicar() -> void:
	for e in ESTADOS:
		var n := get_node_or_null(NodePath(String(e).capitalize())) as Node2D
		if n:
			n.visible = (e == estado_global)
