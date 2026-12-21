@tool
class_name TileLayout
extends TileMapLayer
## Preenche o TileMapLayer a partir de um desenho em texto (uma linha por
## fileira de tiles, a partir de `first_row`). Cada caractere é a coluna do
## tile no atlas ('0'–'9'); '.' fica vazio. Edite o texto no inspetor.

@export var first_row := 14:
	set(v):
		first_row = v
		_paint()
@export var layout: PackedStringArray = []:
	set(v):
		layout = v
		_paint()


func _ready() -> void:
	_paint()


func _paint() -> void:
	if not is_inside_tree() or tile_set == null:
		return
	clear()
	for j in layout.size():
		var row: String = layout[j]
		for i in row.length():
			var ch := row[i]
			if ch == ".":
				continue
			set_cell(Vector2i(i, first_row + j), 0, Vector2i(int(ch), 0))
