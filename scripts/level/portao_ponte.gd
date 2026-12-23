class_name PortaoPonte
extends Interactable
## Portão da ponte do Genuso (V03), na ponta leste do tabuleiro. Controla o avanço por terra
## para a V04.
##
## Uma só fonte de verdade: o marco `portao_aberto` (`PrologoMarcos`). Dele saem a colisão, a
## arte (nós `Fechado` e `Aberto`), o aviso de interação e a passagem V03 → V04 (`passagem`).
## Interagir com a chave (marco `chave_ponte`) abre o portão de vez: não fecha de novo, não gasta
## a chave duas vezes. A colisão vai do tabuleiro até o teto da sala: não dá para pular por cima.
## A posição do nó é o pé do portão, no centro.

@export var passagem: NodePath
@export var marco_aberto: StringName = &"portao_aberto"
@export var marco_chave: StringName = &"chave_ponte"
@export var marco_bloqueio: StringName = &"ponte_bloqueada"
## Largura da colisão; a altura vai do pé (y local 0) até y global 0.
@export var largura := 64.0
@export var nodo_fechado: NodePath = ^"Fechado"
@export var nodo_aberto: NodePath = ^"Aberto"
@export_multiline var fala_trancado := "O portão está trancado por dentro."
@export_multiline var fala_bloqueado := "Fecharam o portão. Os almanasianos seguiram pela caverna. A chave deve estar com eles."
@export_multiline var fala_abre := "A chave do portão. A passagem está livre. Podemos prosseguir."

var aberto := false
var _corpo: StaticBody2D


func _ready() -> void:
	speaker = "Niketas"
	prompt = "Examinar"
	reach = Vector2(largura + 48, 96)
	super()
	add_to_group(PrologoMarcos.GRUPO)
	_corpo = StaticBody2D.new()
	_corpo.name = "Corpo"
	_corpo.collision_layer = 1
	_corpo.collision_mask = 0
	var forma := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	var alt := maxf(global_position.y, 96.0)
	rect.size = Vector2(largura, alt)
	forma.shape = rect
	forma.position = Vector2(0, -alt / 2.0)
	_corpo.add_child(forma)
	add_child(_corpo)
	_aplicar(PrologoMarcos.tem(marco_aberto))


func interact(player: Player) -> void:
	if aberto:
		return
	if PrologoMarcos.tem(marco_chave):
		lines = PackedStringArray([fala_abre])
		PrologoMarcos.marcar(marco_aberto)   # chama _on_marco → _aplicar(true)
	elif PrologoMarcos.tem(marco_bloqueio):
		lines = PackedStringArray([fala_bloqueado])
	else:
		lines = PackedStringArray([fala_trancado])
	super(player)


func _on_marco(nome: StringName) -> void:
	if nome == marco_aberto:
		_aplicar(true)


func _aplicar(abrir: bool) -> void:
	aberto = abrir
	enabled = not abrir
	(_corpo.get_child(0) as CollisionShape2D).set_deferred(&"disabled", abrir)
	var p := get_node_or_null(passagem) as Area2D
	if p != null:
		p.set_deferred(&"monitoring", abrir)
	var f := get_node_or_null(nodo_fechado) as CanvasItem
	if f != null:
		f.visible = not abrir
	var a := get_node_or_null(nodo_aberto) as CanvasItem
	if a != null:
		a.visible = abrir
