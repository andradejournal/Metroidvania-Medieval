class_name AcessoCondicional
extends Node2D
## Passagem que só existe depois de um marco do Prólogo (`PrologoMarcos`).
##
## Hoje: a caverna sob o arco oeste da ponte (V03 → D01), aberta pelo marco `ponte_bloqueada`.
## Fechada: a passagem não dispara e uma tampa sólida cobre o buraco, para o jogador andar
## por cima como se fosse chão. Aberta: tampa some, passagem liga e a arte de "aberto" aparece.
## A posição do nó é o canto superior esquerdo da tampa.

@export var passagem: NodePath
@export var marco: StringName = &"ponte_bloqueada"
@export var tamanho_tampa := Vector2(64, 64)
## Nós visíveis só com o acesso aberto (a boca do buraco) e só com ele fechado.
@export var visivel_aberto: Array[NodePath] = []
@export var visivel_fechado: Array[NodePath] = []

var aberto := false
var _tampa: StaticBody2D


func _ready() -> void:
	add_to_group(PrologoMarcos.GRUPO)
	_tampa = StaticBody2D.new()
	_tampa.name = "Tampa"
	_tampa.collision_layer = 1
	_tampa.collision_mask = 0
	var forma := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = tamanho_tampa
	forma.shape = rect
	forma.position = tamanho_tampa / 2.0
	_tampa.add_child(forma)
	add_child(_tampa)
	_aplicar(PrologoMarcos.tem(marco))


func _on_marco(nome: StringName) -> void:
	if nome == marco:
		_aplicar(true)


func _aplicar(abrir: bool) -> void:
	aberto = abrir
	var p := get_node_or_null(passagem) as Passage
	if p != null:
		p.set_deferred(&"monitoring", abrir)
	var forma := _tampa.get_child(0) as CollisionShape2D
	forma.set_deferred(&"disabled", abrir)
	for np in visivel_aberto:
		var n := get_node_or_null(np) as CanvasItem
		if n != null:
			n.visible = abrir
	for np in visivel_fechado:
		var n := get_node_or_null(np) as CanvasItem
		if n != null:
			n.visible = not abrir
