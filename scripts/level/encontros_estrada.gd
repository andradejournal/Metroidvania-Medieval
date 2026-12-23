class_name EncontrosEstrada
extends Node
## Encontros obrigatórios do reconhecimento da estrada (V01 e V02), pedido pelo comboio em P04.
##
## Cada inimigo obrigatório tem um id de missão "<sala>/<nó>" (ex.: "V01/E04_01"). Quando morre,
## o id vira marco (`estrada/<id>`); quando todos os de OBRIGATORIOS estão marcados, marca
## `estrada_limpa` e Niketas avisa que precisa voltar ao comboio. O contador olha só os ids da
## missão, não quantos inimigos estão vivos na sala. Inimigo obrigatório já derrotado não volta
## ao reentrar na sala (o estado da missão não se desfaz).
##
## A lista precisa bater com a tabela INIMIGOS de tools/levels/gen_prologo_graybox.py
## (o gerador confere; teste: scripts/debug/comboio_test.gd).

const OBRIGATORIOS: PackedStringArray = ["V01/E04_01", "V02/E05_01", "V02/E04_01"]
const MARCO_LIMPA := &"estrada_limpa"
const MARCO_INSTRUIDO := &"comboio_instruido"

@export var sala := ""
@export var inimigos: Array[NodePath] = []
@export var fala_limpa: PackedStringArray = PackedStringArray(["O caminho está livre. Preciso voltar ao comboio."])


static func marco_de(id: String) -> StringName:
	return StringName("estrada/" + id)


static func faltam() -> int:
	var n := 0
	for id in OBRIGATORIOS:
		if not PrologoMarcos.tem(marco_de(id)):
			n += 1
	return n


func _ready() -> void:
	for np in inimigos:
		var ini := get_node_or_null(np)
		if ini == null:
			continue
		var id := "%s/%s" % [sala, ini.name]
		if not id in OBRIGATORIOS:
			continue
		if PrologoMarcos.tem(marco_de(id)):
			ini.queue_free()
		elif ini.has_signal(&"died"):
			ini.died.connect(_on_died.bind(id))


func _on_died(id: String) -> void:
	PrologoMarcos.marcar(marco_de(id))
	if faltam() == 0 and PrologoMarcos.tem(MARCO_INSTRUIDO) and not PrologoMarcos.tem(MARCO_LIMPA):
		PrologoMarcos.marcar(MARCO_LIMPA)
		FalaEvento.falar("Niketas", fala_limpa)
