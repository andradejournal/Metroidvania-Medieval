class_name TouchControls
extends CanvasLayer
## Botões na tela para aparelhos de toque (iPhone/iPad pela versão web).
##
## Cada botão apenas dispara uma ação já registrada em VisualSettings,
## então teclado e toque seguem o mesmo caminho. O arrastar e a pinça da
## câmera ficam em ShowcaseCamera.

enum Layout { SHOWCASE, CAST }

## Força os botões mesmo sem tela de toque (útil para testar no PC).
@export var force_visible := false
## SHOWCASE: cena com ShowcaseCamera (hora, luz, setores, zoom).
## CAST: visualizador do elenco (CastViewer) no cais provisório.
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
]


func _ready() -> void:
	layer = 90
	visible = force_visible or DisplayServer.is_touchscreen_available()
	if not visible:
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
