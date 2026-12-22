class_name CastViewer
extends Node2D
## Mostra o elenco V3 sobre o fundo provisório do cais (tela 640x360).
##
## ←/→: foca um personagem em 3x · Esc: volta ao grupo ·
## Espaço: equipado/livre · V: vira todos de lado · W: caminhada · J: golpe.
## Aliados olham para a direita e inimigos para a esquerda; V inverte.

## Nó que contém os PixelCharacter, na ordem do elenco.
@export var cast_path: NodePath = ^"Elenco"
## Chão do cenário provisório (linha de contato dos pés).
@export var ground_y := 288
## Quantos personagens, a partir do primeiro, olham para a direita.
@export var allies_count := 6
@export var focus_scale := 3
@export var focus_position := Vector2i(320, 288)

var focus := -1:
	set(v):
		focus = v
		_refresh()
var equipped := true:
	set(v):
		equipped = v
		_refresh()
var walking := false:
	set(v):
		walking = v
		_refresh()
var flipped := false:
	set(v):
		flipped = v
		_refresh()

var _cast: Array[PixelCharacter] = []
var _home: Array[Vector2] = []


func _ready() -> void:
	for child in get_node(cast_path).get_children():
		if child is PixelCharacter:
			_cast.append(child)
			_home.append(child.position)
	_refresh()


func _unhandled_input(event: InputEvent) -> void:
	if _cast.is_empty():
		return
	if event.is_action_pressed("cast_next"):
		focus = (focus + 1) % _cast.size()
	elif event.is_action_pressed("cast_prev"):
		focus = _cast.size() - 1 if focus <= 0 else focus - 1
	elif event.is_action_pressed("cast_clear_focus"):
		focus = -1
	elif event.is_action_pressed("cast_toggle_equipment"):
		equipped = not equipped
	elif event.is_action_pressed("cast_toggle_walk"):
		walking = not walking
	elif event.is_action_pressed("attack"):
		for member in _cast:
			if member.visible:
				member.play_attack()
	elif event.is_action_pressed("cast_flip"):
		flipped = not flipped
	else:
		return
	get_viewport().set_input_as_handled()


func _refresh() -> void:
	for i in _cast.size():
		var member := _cast[i]
		member.equipped = equipped
		member.walking = walking
		member.facing_right = (i < allies_count) != flipped
		member.visible = focus == -1 or focus == i
		if focus == i:
			member.position = Vector2(focus_position)
			member.scale = Vector2.ONE * focus_scale
		else:
			member.position = _home[i]
			member.scale = Vector2.ONE
