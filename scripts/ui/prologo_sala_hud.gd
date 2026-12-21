extends CanvasLayer
## HUD de localização do graybox do Prólogo: nome da sala no canto superior
## direito e mini mapa das 24 salas no canto inferior direito, com a sala
## atual destacada. Dados em data/level/prologo_mapa.json (gerado pelo
## tools/levels/gen_prologo_graybox.py).

const MAPA_JSON := "res://data/level/prologo_mapa.json"
const CELULA := 8.0
const MARGEM := 6.0
const COR_SALA := Color(0.35, 0.37, 0.42, 0.95)
const COR_ATUAL := Color(0.95, 0.75, 0.3, 1.0)
const COR_LIGACAO := Color(0.6, 0.62, 0.7, 0.8)

## ID da sala (P01, D08 etc.), usado para achar a posição no mapa.
@export var room_id := ""

var _dados: Dictionary = {}
var _rotulo: Label
var _mini: Control


func _ready() -> void:
	layer = 60
	_dados = JSON.parse_string(FileAccess.get_file_as_string(MAPA_JSON))
	if _dados == null:
		push_warning("prologo_sala_hud: não leu %s" % MAPA_JSON)
		return
	_monta_rotulo()
	_monta_mini()


func _monta_rotulo() -> void:
	_rotulo = Label.new()
	_rotulo.anchor_left = 1.0
	_rotulo.anchor_right = 1.0
	_rotulo.offset_left = -200.0
	_rotulo.offset_right = -MARGEM
	_rotulo.offset_top = MARGEM
	_rotulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_rotulo.add_theme_font_size_override("font_size", 10)
	_rotulo.add_theme_color_override("font_color", COR_ATUAL)
	var salas: Dictionary = _dados.get("salas", {})
	var info: Dictionary = salas.get(room_id, {})
	_rotulo.text = "%s · %s" % [room_id, info.get("nome", "")]
	add_child(_rotulo)


func _monta_mini() -> void:
	var salas: Dictionary = _dados.get("salas", {})
	var max_col := 0
	var max_row := 0
	for id in salas:
		max_col = maxi(max_col, int(salas[id]["col"]))
		max_row = maxi(max_row, int(salas[id]["row"]))
	var tam := Vector2((max_col + 1) * CELULA, (max_row + 1) * CELULA)
	_mini = Control.new()
	_mini.anchor_left = 1.0
	_mini.anchor_top = 1.0
	_mini.anchor_right = 1.0
	_mini.anchor_bottom = 1.0
	_mini.offset_right = -MARGEM
	_mini.offset_bottom = -MARGEM
	_mini.offset_left = -MARGEM - tam.x
	_mini.offset_top = -MARGEM - tam.y
	_mini.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_mini.draw.connect(_desenha_mini)
	add_child(_mini)


func _centro(id: String) -> Vector2:
	var salas: Dictionary = _dados.get("salas", {})
	var s: Dictionary = salas.get(id, {"col": 0, "row": 0})
	return Vector2(int(s["col"]) * CELULA + CELULA * 0.5, int(s["row"]) * CELULA + CELULA * 0.5)


func _desenha_mini() -> void:
	var salas: Dictionary = _dados.get("salas", {})
	for lig in _dados.get("ligacoes", []):
		_mini.draw_line(_centro(lig[0]), _centro(lig[1]), COR_LIGACAO, 1.0)
	for id in salas:
		var s: Dictionary = salas[id]
		var topo := Vector2(int(s["col"]) * CELULA, int(s["row"]) * CELULA)
		var cor := COR_ATUAL if id == room_id else COR_SALA
		_mini.draw_rect(Rect2(topo + Vector2.ONE, Vector2(CELULA - 2.0, CELULA - 2.0)), cor)
