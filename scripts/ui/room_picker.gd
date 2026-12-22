class_name RoomPicker
extends CanvasLayer
## Seletor de salas do Prólogo (F10): lista as 24 salas por região e leva o
## jogador à sala clicada, pela entrada oeste. Só para teste e revisão.
## Os nomes vêm de data/level/prologo_mapa.json; as cenas, da pasta do Prólogo.

const PASTA := "res://scenes/environments/prologo/"
const MAPA_JSON := "res://data/level/prologo_mapa.json"
const REGIOES := {
	"P": "Porto de Dirráquio", "V": "Vale do Genuso", "M": "Montanhas",
	"H": "Povoado", "O": "Ócrida", "D": "Catacumbas",
}
const COR_ATUAL := Color(0.95, 0.75, 0.3, 1.0)
const FONTE := 8  # escala 1:1 da fonte Imago Pixel

## ID da sala atual (P01, D08 etc.), destacada na lista.
@export var room_id := ""

var _painel: PanelContainer
var _primeiro: Button


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_monta()
	_painel.hide()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("debug_rooms"):
		_alterna(not _painel.visible)
	elif _painel.visible and event.is_action_pressed("ui_cancel"):
		_alterna(false)
	else:
		return
	get_viewport().set_input_as_handled()


func _alterna(aberto: bool) -> void:
	_painel.visible = aberto
	get_tree().paused = aberto
	if aberto and _primeiro != null:
		_primeiro.grab_focus()


func _monta() -> void:
	var nomes: Dictionary = {}
	var dados: Variant = JSON.parse_string(FileAccess.get_file_as_string(MAPA_JSON))
	if dados is Dictionary:
		for id: String in dados.get("salas", {}):
			nomes[id] = dados["salas"][id].get("nome", "")
	var por_regiao: Dictionary = {}
	for arquivo in DirAccess.get_files_at(PASTA):
		if arquivo.ends_with(".tscn"):
			var regiao := arquivo.substr(0, 1)
			if not por_regiao.has(regiao):
				por_regiao[regiao] = []
			por_regiao[regiao].append(arquivo)

	_painel = PanelContainer.new()
	_painel.set_anchors_preset(Control.PRESET_CENTER)
	_painel.grow_horizontal = Control.GROW_DIRECTION_BOTH
	_painel.grow_vertical = Control.GROW_DIRECTION_BOTH
	add_child(_painel)
	var margem := MarginContainer.new()
	for lado in ["left", "right", "top", "bottom"]:
		margem.add_theme_constant_override("margin_" + lado, 6)
	_painel.add_child(margem)
	var raiz := VBoxContainer.new()
	margem.add_child(raiz)
	var titulo := Label.new()
	titulo.text = "Ir para a sala (F10 ou Esc fecha)"
	titulo.add_theme_color_override("font_color", COR_ATUAL)
	titulo.add_theme_font_size_override("font_size", FONTE)
	raiz.add_child(titulo)
	var colunas := HBoxContainer.new()
	colunas.add_theme_constant_override("separation", 8)
	raiz.add_child(colunas)

	for regiao: String in REGIOES:
		if not por_regiao.has(regiao):
			continue
		var coluna := VBoxContainer.new()
		colunas.add_child(coluna)
		var cab := Label.new()
		cab.text = REGIOES[regiao]
		cab.modulate = Color(0.7, 0.72, 0.8)
		cab.add_theme_font_size_override("font_size", FONTE)
		coluna.add_child(cab)
		var arquivos: Array = por_regiao[regiao]
		arquivos.sort()
		for arquivo: String in arquivos:
			var id := arquivo.substr(0, 3)
			var botao := Button.new()
			botao.text = "%s %s" % [id, nomes.get(id, "")]
			botao.alignment = HORIZONTAL_ALIGNMENT_LEFT
			botao.focus_mode = Control.FOCUS_ALL
			botao.add_theme_font_size_override("font_size", FONTE)
			for estilo in ["normal", "hover", "pressed", "focus"]:
				var caixa := StyleBoxFlat.new()
				caixa.bg_color = Color(0.25, 0.27, 0.34, 0.9) if estilo != "normal" else Color(0, 0, 0, 0)
				caixa.content_margin_left = 3
				caixa.content_margin_right = 3
				caixa.content_margin_top = 1
				caixa.content_margin_bottom = 1
				botao.add_theme_stylebox_override(estilo, caixa)
			if id == room_id:
				botao.add_theme_color_override("font_color", COR_ATUAL)
			botao.pressed.connect(_vai.bind(PASTA + arquivo))
			coluna.add_child(botao)
			if _primeiro == null or id == room_id:
				_primeiro = botao


func _vai(caminho: String) -> void:
	_alterna(false)
	SceneTransition.go_to(caminho, &"EntradaOeste")
