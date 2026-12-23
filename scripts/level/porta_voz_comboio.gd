class_name PortaVozComboio
extends Interactable
## Porta-voz do comboio em P04 (Guillaume). A fala muda com os marcos do Prólogo:
##   sem `comboio_instruido`  → pede o reconhecimento da estrada e marca `comboio_instruido`;
##   sem `estrada_limpa`      → o comboio espera;
##   com `estrada_limpa`      → confirma a partida, marca `comboio_partiu` e, quando a conversa
##                              acaba, leva Niketas com o comboio até a ponte (V03, `entrada`).
## A conversa de partida acontece uma vez só: depois dela o comboio já não está em P04.
## As falas são rascunhos (especificação v1.0, seção 5), sem nomes ou fatos novos.

@export_file("*.tscn") var destino := ""
@export var entrada: StringName = &"ChegadaComboio"
@export var falas_partida_inicial: PackedStringArray = PackedStringArray([
	"A estrada que leva a Ócrida está perigosa. Os homens que vimos no caminho pareciam endemoniados.",
	"Vai adiante e abre passagem pela estrada da floresta e pelas ruínas. Esperaremos aqui.",
])
@export var falas_esperando: PackedStringArray = PackedStringArray([
	"Ainda há perigo na estrada. Não partiremos antes de a passagem estar livre.",
])
@export var falas_partida: PackedStringArray = PackedStringArray([
	"A estrada está livre? Então podemos partir.",
	"Seguiremos até a ponte do Genuso.",
])

var _partindo := false


func interact(player: Player) -> void:
	if _partindo:
		return
	if not PrologoMarcos.tem(&"comboio_instruido"):
		lines = falas_partida_inicial
		PrologoMarcos.marcar(&"comboio_instruido")
	elif not PrologoMarcos.tem(&"estrada_limpa"):
		lines = falas_esperando
	else:
		lines = falas_partida
		PrologoMarcos.marcar(&"comboio_partiu")
		_partindo = true
		_partir_depois.call_deferred(player)
	super(player)


## Espera a conversa acabar e leva Niketas junto com o comboio até a ponte.
func _partir_depois(player: Player) -> void:
	while is_instance_valid(player) and player.state is InteractState:
		await get_tree().physics_frame
	if destino != "":
		SceneTransition.go_to(destino, entrada)
