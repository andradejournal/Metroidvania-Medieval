@tool
class_name StoneBlock
extends StaticBody2D
## Bloco de cantaria do cais jogável: colisão + desenho com as texturas
## geradas por tools/sprites/elenco_v3/cais_jogavel.js. A posição é o canto
## superior esquerdo; `size` em pixels.
##
## one_way: plataforma fina atravessável por baixo (camada 2).
## in_front: desenha na frente do jogador (teto da passagem baixa).

const TOP := preload("res://assets/environment/cais_jogavel/cantaria_topo.png")
const BODY := preload("res://assets/environment/cais_jogavel/cantaria.png")

@export var size := Vector2i(128, 72):
	set(v):
		size = Vector2i(maxi(4, v.x), maxi(4, v.y))
		_rebuild()
@export var one_way := false:
	set(v):
		one_way = v
		_rebuild()
@export var in_front := false:
	set(v):
		in_front = v
		z_index = 5 if v else 0
## Desenha a fileira de topo (borda dourada). Desligue em tetos e paredes.
@export var top_row := true:
	set(v):
		top_row = v
		queue_redraw()


func _ready() -> void:
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	z_index = 5 if in_front else 0
	_rebuild()


func _rebuild() -> void:
	if not is_inside_tree():
		return
	collision_layer = 2 if one_way else 1
	collision_mask = 0
	var shape := get_node_or_null("Forma") as CollisionShape2D
	if shape == null:
		shape = CollisionShape2D.new()
		shape.name = "Forma"
		add_child(shape)
	var rect := RectangleShape2D.new()
	rect.size = Vector2(size)
	shape.shape = rect
	shape.position = Vector2(size) / 2.0
	shape.one_way_collision = one_way
	queue_redraw()


func _draw() -> void:
	var y := 0
	if top_row:
		draw_texture_rect(TOP, Rect2(0, 0, size.x, mini(14, size.y)), true)
		y = 14
	if size.y > y:
		draw_texture_rect(BODY, Rect2(0, y, size.x, size.y - y), true)
	# Arestas laterais escuras para o bloco não "colar" no fundo.
	draw_rect(Rect2(0, 0, 1, size.y), Palette.SOMBRA_PROFUNDA)
	draw_rect(Rect2(size.x - 1, 0, 1, size.y), Palette.SOMBRA_PROFUNDA)
	if not top_row:
		draw_rect(Rect2(0, size.y - 1, size.x, 1), Palette.SOMBRA_PROFUNDA)
