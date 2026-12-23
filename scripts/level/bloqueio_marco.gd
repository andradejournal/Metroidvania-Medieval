class_name BloqueioMarco
extends Node2D
## Saída de sala fechada até um marco do Prólogo (`PrologoMarcos`). Hoje:
## - P04 → V01 até `comboio_instruido` (falar com o porta-voz do comboio);
## - V02 → V03 até `comboio_partiu` (a estrada limpa e o comboio avisado).
## Fechada: uma barreira sólida na borda da sala, a passagem desligada e um aviso no HUD
## quando o jogador encosta. O aviso muda se `marco_alt` estiver marcado.
## A posição do nó é o canto superior esquerdo da barreira.

@export var marco: StringName
@export var passagem: NodePath
@export var tamanho := Vector2(8, 384)
@export var aviso := ""
@export var marco_alt: StringName = &""
@export var aviso_alt := ""

var aberto := false
var _corpo: StaticBody2D
var _area: Area2D


func _ready() -> void:
	add_to_group(PrologoMarcos.GRUPO)
	_corpo = StaticBody2D.new()
	_corpo.collision_layer = 1
	_corpo.collision_mask = 0
	_corpo.add_child(_forma(tamanho))
	add_child(_corpo)
	_area = Area2D.new()
	_area.collision_layer = 0
	_area.collision_mask = 1 << 2      # jogador
	var f := _forma(tamanho + Vector2(24, 0))
	f.position.x -= 12
	_area.add_child(f)
	_area.body_entered.connect(_on_encosta)
	add_child(_area)
	_aplicar(PrologoMarcos.tem(marco))


func _forma(t: Vector2) -> CollisionShape2D:
	var forma := CollisionShape2D.new()
	var rect := RectangleShape2D.new()
	rect.size = t
	forma.shape = rect
	forma.position = t / 2.0
	return forma


func _on_marco(nome: StringName) -> void:
	if nome == marco:
		_aplicar(true)


func _aplicar(abrir: bool) -> void:
	aberto = abrir
	(_corpo.get_child(0) as CollisionShape2D).set_deferred(&"disabled", abrir)
	_area.set_deferred(&"monitoring", not abrir)
	var p := get_node_or_null(passagem) as Area2D
	if p != null:
		p.set_deferred(&"monitoring", abrir)


func _on_encosta(body: Node2D) -> void:
	if aberto or not body.is_in_group(&"player"):
		return
	var texto := aviso_alt if marco_alt != &"" and PrologoMarcos.tem(marco_alt) and aviso_alt != "" else aviso
	var hud := get_tree().get_first_node_in_group(&"hud")
	if hud != null and hud.has_method(&"show_toast") and texto != "":
		hud.show_toast(texto)
