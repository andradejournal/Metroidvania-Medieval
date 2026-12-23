class_name EventoPonte
extends Node2D
## Evento de bloqueio da ponte (V03): quando o comboio chega (marco `requer`), os almanasianos
## já fecharam o portão. O evento marca `marco` uma única vez (abre a caverna V03 → D01 pelo
## `AcessoCondicional`) e o porta-voz explica. Reentrar na sala não repete nada.
##
## Sem o marco `requer`, não faz nada: a etapa do comboio (P04 → V03) é quem o marca.
## Hoje o marco esperado é `comboio_partiu` (jogador voltou a P04 e confirmou a estrada limpa).

@export var requer: StringName = &"comboio_partiu"
@export var marco: StringName = &"ponte_bloqueada"
@export var speaker := "Guillaume"
## Quem fala (para Niketas virar para ele); vazio = fala sem virar.
@export var falante: NodePath
@export_multiline var falas: PackedStringArray = PackedStringArray([
	"Fecharam o portão da ponte. Ouvimos as trancas caírem antes de chegarmos.",
	"Não eram guardas do império. Os almanasianos desceram para a caverna, sob o arco.",
	"A chave deve estar com eles. Esperaremos aqui, deste lado do rio.",
])
## Quadros de espera depois de entrar na sala (o fade da transição).
@export var espera := 30

var disparado := false


func _ready() -> void:
	if PrologoMarcos.tem(requer) and not PrologoMarcos.tem(marco):
		_disparar.call_deferred()


func _disparar() -> void:
	for i in espera:
		await get_tree().physics_frame
	if disparado or PrologoMarcos.tem(marco):
		return
	disparado = true
	PrologoMarcos.marcar(marco)
	FalaEvento.falar(speaker, falas, get_node_or_null(falante) as Node2D)
