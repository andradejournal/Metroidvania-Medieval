class_name TouchControls
extends CanvasLayer
## Botões na tela para aparelhos de toque (iPhone/iPad pela versão web).
##
## Cada botão apenas dispara uma ação já registrada em VisualSettings,
## então teclado e toque seguem o mesmo caminho. O arrastar e a pinça da
## câmera ficam em ShowcaseCamera.

enum Layout { SHOWCASE, CAST, PLAYER }

## Força os botões mesmo sem tela de toque (útil para testar no PC).
@export var force_visible := false
## SHOWCASE: cena com ShowcaseCamera (hora, luz, setores, zoom).
## CAST: visualizador do elenco (CastViewer) no cais provisório.
## PLAYER: cena jogável. Usa TouchScreenButton (multitoque: andar e pular
## ao mesmo tempo) e mantém a ação apertada enquanto o dedo estiver em cima.
@export var layout := Layout.SHOWCASE

const TOP_LEFT := [
	["Nomes", "toggle_labels"],
	["Hora", "cycle_time"],
	["Luz", "toggle_lighting"],
	["Debug", "toggle_debug"],
]
const TOP_RIGHT := [["1", "sector_1"], ["2", "sector_2"], ["3", "sector_3"]]
const BOTTOM_RIGHT := [["-", "zoom_out"], ["+", "zoom_in"], ["R", "cam_reset"]]
const CAST_TOP_LEFT := [["Nomes", "toggle_labels"]]
const CAST_BOTTOM := [
	["<", "cast_prev"],
	["Grupo", "cast_clear_focus"],
	[">", "cast_next"],
	["Equip.", "cast_toggle_equipment"],
	["Virar", "cast_flip"],
	["Andar", "cast_toggle_walk"],
]


func _ready() -> void:
	layer = 90
	visible = force_visible or is_mobile()
	if not visible:
		return
	if layout == Layout.PLAYER:
		_build_player()
		return
	if layout == Layout.CAST:
		_row(CAST_TOP_LEFT, Control.PRESET_TOP_LEFT, 30)
		_row(CAST_BOTTOM, Control.PRESET_CENTER_BOTTOM, 30)
		return
	_row(TOP_LEFT, Control.PRESET_TOP_LEFT, 30)
	_row(TOP_RIGHT, Control.PRESET_TOP_RIGHT, 18)
	_row(BOTTOM_RIGHT, Control.PRESET_BOTTOM_RIGHT, 18)


func _row(buttons: Array, preset: Control.LayoutPreset, width: int) -> void:
	var box := HBoxContainer.new()
	box.add_theme_constant_override("separation", 2)
	add_child(box)
	for spec: Array in buttons:
		box.add_child(_button(spec[0], spec[1], width))
	box.set_anchors_and_offsets_preset(preset, Control.PRESET_MODE_MINSIZE, 3)


func _button(text: String, action: String, width: int) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.custom_minimum_size = Vector2(width, 16)
	b.add_theme_font_size_override("font_size", 8)
	b.add_theme_color_override("font_color", Palette.MARFIM)
	b.add_theme_color_override("font_pressed_color", Palette.DOURADO_ANTIGO)
	for state in ["normal", "hover", "pressed", "focus"]:
		var sb := StyleBoxFlat.new()
		sb.bg_color = Color(Palette.SOMBRA_PROFUNDA, 0.55 if state != "pressed" else 0.85)
		sb.border_color = Color(Palette.MARFIM, 0.35)
		sb.set_border_width_all(1)
		b.add_theme_stylebox_override(state, sb)
	b.pressed.connect(_fire.bind(action))
	return b


func _fire(action: String) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = true
	Input.parse_input_event(ev)
	var up := InputEventAction.new()
	up.action = action
	up.pressed = false
	Input.parse_input_event(up)


# --- Layout PLAYER (cena jogável) ------------------------------------------------

## [texto, ação, x, y, largura, altura, passby]. Coordenadas da tela 640x360 (canto de cima à esquerda).
## Arranjo de controle de videogame, com 12 px de folga das bordas para o polegar não escorregar
## para fora da tela:
## - esquerda: cruz de 44 px com o centro vazio (o polegar desliza entre as setas: passby);
## - direita: Pular (o mais usado) no canto onde o polegar descansa, Golpe à esquerda dele,
##   Esquiva e Defesa logo acima, em arco; Usar e Correr menores, acima do arco;
## - topo: os botões de depuração no meio, longe da vida (esquerda) e do nome da sala (direita).
const PLAYER_BUTTONS := [
	["<", "move_left", 12, 262, 44, 44, true],
	[">", "move_right", 100, 262, 44, 44, true],
	["^", "move_up", 56, 218, 44, 44, true],
	["v", "move_down", 56, 306, 44, 44, true],
	["Pular", "jump", 572, 290, 56, 56, false],
	["Golpe", "attack", 508, 298, 56, 48, false],
	["Esquiva", "dash", 580, 232, 48, 48, false],
	["Defesa", "block", 520, 242, 48, 48, false],
	["Usar", "interact", 584, 196, 44, 28, false],
	["Correr", "run_toggle", 528, 206, 44, 28, false],
	["Painel", "debug_panel", 248, 4, 44, 16, false],
	["Reinic.", "debug_restart", 348, 4, 44, 16, false],
]


## Celular ou tablet (inclui iPhone/Android pela versão web).
static func is_mobile() -> bool:
	return DisplayServer.is_touchscreen_available() or OS.has_feature("mobile") \
		or OS.has_feature("web_ios") or OS.has_feature("web_android")


var _pad: Node2D


func _build_player() -> void:
	_pad = Node2D.new()
	add_child(_pad)
	for spec: Array in PLAYER_BUTTONS:
		_pad.add_child(_touch_button(spec[0], spec[1], Vector2(spec[2], spec[3]), Vector2(spec[4], spec[5]), spec[6]))
	# Opção "Controle": liga e desliga os botões do celular.
	var toggle := _button("Controle", "", 44)
	for c in toggle.pressed.get_connections():
		toggle.pressed.disconnect(c["callable"])
	toggle.toggle_mode = true
	toggle.button_pressed = true
	toggle.toggled.connect(func(on: bool) -> void: _pad.visible = on)
	add_child(toggle)
	toggle.set_anchors_and_offsets_preset(Control.PRESET_CENTER_TOP, Control.PRESET_MODE_MINSIZE, 3)


func _touch_button(text: String, action: String, pos: Vector2, size: Vector2, passby: bool) -> TouchScreenButton:
	var b := TouchScreenButton.new()
	b.action = action
	b.passby_press = passby
	b.position = pos
	var seta: Vector2 = SETAS.get(action, Vector2.ZERO)
	b.texture_normal = _box_texture(size, 0.45, seta)
	b.texture_pressed = _box_texture(size, 0.85, seta)
	var shape := RectangleShape2D.new()
	shape.size = size
	b.shape = shape
	b.shape_centered = true
	b.visibility_mode = TouchScreenButton.VISIBILITY_ALWAYS
	if seta != Vector2.ZERO:
		return b   # a seta já está desenhada na textura (a fonte bitmap não tem ^)
	var l := Label.new()
	l.text = text
	l.size = size
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	l.add_theme_font_size_override("font_size", 8)
	l.add_theme_color_override("font_color", Palette.MARFIM)
	b.add_child(l)
	return b


## Direção da seta desenhada nos botões da cruz.
const SETAS := {
	"move_left": Vector2.LEFT, "move_right": Vector2.RIGHT,
	"move_up": Vector2.UP, "move_down": Vector2.DOWN,
}


func _box_texture(size: Vector2, alpha: float, seta := Vector2.ZERO) -> ImageTexture:
	var img := Image.create(int(size.x), int(size.y), false, Image.FORMAT_RGBA8)
	img.fill(Color(Palette.SOMBRA_PROFUNDA, alpha))
	var edge := Color(Palette.MARFIM, 0.4)
	for x in int(size.x):
		img.set_pixel(x, 0, edge)
		img.set_pixel(x, int(size.y) - 1, edge)
	for y in int(size.y):
		img.set_pixel(0, y, edge)
		img.set_pixel(int(size.x) - 1, y, edge)
	if seta != Vector2.ZERO:
		# Triângulo cheio de 14 px apontando para `seta`, no centro do botão.
		var c := Vector2i(int(size.x) / 2, int(size.y) / 2)
		var cor := Color(Palette.MARFIM, 0.9)
		for i in 8:
			for j in range(-i, i + 1):
				var passo := i - 4   # i: da ponta (0) para a base (7)
				var p := c + (Vector2i(-int(seta.x) * passo, j) if seta.x != 0 else Vector2i(j, -int(seta.y) * passo))
				img.set_pixelv(p, cor)
	return ImageTexture.create_from_image(img)
