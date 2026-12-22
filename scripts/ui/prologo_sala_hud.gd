extends CanvasLayer
## HUD de localização do graybox do Prólogo: nome da sala no canto superior
## direito e mini mapa do MetSys no canto inferior direito. Nomes das salas em
## data/level/prologo_mapa.json (gerado pelo tools/levels/gen_prologo_graybox.py).

const MAPA_JSON := "res://data/level/prologo_mapa.json"
const MINIMAP_SCENE := "res://addons/MetroidvaniaSystem/Template/Nodes/Minimap.tscn"
const AREA_MINIMAPA := Vector2i(5, 3)  # células; ímpar para o jogador ficar no centro
const ESCALA_MINIMAPA := 0.5  # as células do tema têm 48 px; metade cabe na tela de 640x360
const MARGEM := 6.0
const COR_ATUAL := Color(0.95, 0.75, 0.3, 1.0)

## ID da sala (P01, D08 etc.), usado para achar a posição no mapa.
@export var room_id := ""

var _dados: Dictionary = {}
var _rotulo: Label
var _mini: Control
var _jogador: Node2D


func _ready() -> void:
	layer = 60
	_dados = JSON.parse_string(FileAccess.get_file_as_string(MAPA_JSON))
	if _dados == null:
		push_warning("prologo_sala_hud: não leu %s" % MAPA_JSON)
		return
	_monta_rotulo()
	_monta_mini()
	var seletor := RoomPicker.new()
	seletor.room_id = room_id
	add_child(seletor)
	if TouchControls.is_mobile():
		_ativa_controle_celular()


func _monta_rotulo() -> void:
	_rotulo = Label.new()
	_rotulo.anchor_left = 1.0
	_rotulo.anchor_right = 1.0
	_rotulo.offset_left = -200.0
	_rotulo.offset_right = -MARGEM
	_rotulo.offset_top = MARGEM
	_rotulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
	_rotulo.add_theme_font_size_override("font_size", 8)
	_rotulo.add_theme_color_override("font_color", COR_ATUAL)
	var salas: Dictionary = _dados.get("salas", {})
	var info: Dictionary = salas.get(room_id, {})
	_rotulo.text = "%s · %s" % [room_id, info.get("nome", "")]
	add_child(_rotulo)


func _monta_mini() -> void:
	# Mini mapa do MetSys (addons/MetroidvaniaSystem). O mapa vem de
	# data/level/MapData.txt, gerado por tools/levels/gen_prologo_metsys.py.
	if MetSys.save_data == null:
		MetSys.set_save_data()  # nova sessão: só as salas visitadas aparecem
	var mini: Control = load(MINIMAP_SCENE).instantiate()
	mini.track_position = true
	mini.display_player_location = true
	mini.area = AREA_MINIMAPA
	mini.scale = Vector2.ONE * ESCALA_MINIMAPA
	var tam: Vector2 = Vector2(AREA_MINIMAPA) * MetSys.CELL_SIZE * ESCALA_MINIMAPA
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
	_mini.add_child(mini)
	add_child(_mini)
	_jogador = get_parent().get_node_or_null("Niketas") as Node2D


func _process(_delta: float) -> void:
	if _jogador == null or MetSys.current_room == null:
		return
	MetSys.current_layer = MetSys.current_room.layer
	MetSys.set_player_position(_jogador.global_position)


## No celular: põe os botões de toque (com a opção "Controle") na sala e
## leva o mini mapa para o alto à esquerda, longe dos botões.
func _ativa_controle_celular() -> void:
	var sala := get_parent()
	if sala and sala.find_children("*", "TouchControls", false, false).is_empty():
		var toque := TouchControls.new()
		toque.layout = TouchControls.Layout.PLAYER
		toque.force_visible = true
		sala.add_child.call_deferred(toque)
	_rotulo.offset_right = -100.0
	_mini.anchor_left = 0.0
	_mini.anchor_top = 0.0
	_mini.anchor_right = 0.0
	_mini.anchor_bottom = 0.0
	var tam := _mini.offset_right - _mini.offset_left
	var alt := _mini.offset_bottom - _mini.offset_top
	_mini.offset_left = MARGEM
	_mini.offset_top = 24.0
	_mini.offset_right = MARGEM + tam
	_mini.offset_bottom = 24.0 + alt
