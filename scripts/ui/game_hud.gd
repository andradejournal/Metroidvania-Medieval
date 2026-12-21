class_name GameHUD
extends CanvasLayer

const HUD_FONT: Font = preload("res://assets/fonts/DejaVuSansMono.ttf")
## HUD mínimo da Beta 0.1: vida, aviso de interação, diálogo e mensagens
## curtas. Fica no grupo "hud"; o jogador chama os métodos públicos.

@export var player_path: NodePath

var _player: Player
var _bar: Control
var _prompt: Label
var _dialogue: PanelContainer
var _speaker: Label
var _text: Label
var _toast: Label
var _toast_time := 0.0
var _lines: PackedStringArray = []
var _line := 0


func _ready() -> void:
	layer = 80
	process_mode = Node.PROCESS_MODE_ALWAYS
	add_to_group(&"hud")
	_player = get_node_or_null(player_path) as Player
	_bar = Control.new()
	_bar.position = Vector2(8, 8)
	_bar.size = Vector2(84, 7)
	_bar.draw.connect(_draw_bar)
	add_child(_bar)
	_prompt = _label(Vector2(0, 300), Vector2(640, 12))
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_toast = _label(Vector2(0, 40), Vector2(640, 12))
	_toast.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_build_dialogue()
	if _player:
		_player.health_changed.connect(func(_h: float, _m: float) -> void: _bar.queue_redraw())


func _label(pos: Vector2, size: Vector2) -> Label:
	var l := Label.new()
	l.position = pos
	l.size = size
	l.add_theme_font_override("font", HUD_FONT)
	l.add_theme_font_size_override("font_size", 8)
	l.add_theme_color_override("font_color", Palette.MARFIM)
	l.add_theme_color_override("font_shadow_color", Palette.SOMBRA_PROFUNDA)
	l.add_theme_constant_override("shadow_offset_x", 1)
	l.add_theme_constant_override("shadow_offset_y", 1)
	add_child(l)
	return l


func _build_dialogue() -> void:
	_dialogue = PanelContainer.new()
	_dialogue.position = Vector2(120, 262)
	_dialogue.size = Vector2(400, 56)
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(Palette.SOMBRA_PROFUNDA, 0.9)
	sb.border_color = Color(Palette.DOURADO_ANTIGO, 0.7)
	sb.set_border_width_all(1)
	sb.set_content_margin_all(6)
	_dialogue.add_theme_stylebox_override("panel", sb)
	var box := VBoxContainer.new()
	box.add_theme_constant_override("separation", 2)
	_dialogue.add_child(box)
	_speaker = Label.new()
	_speaker.add_theme_font_override("font", HUD_FONT)
	_speaker.add_theme_font_size_override("font_size", 8)
	_speaker.add_theme_color_override("font_color", Palette.DOURADO_ANTIGO)
	box.add_child(_speaker)
	_text = Label.new()
	_text.add_theme_font_override("font", HUD_FONT)
	_text.add_theme_font_size_override("font_size", 8)
	_text.add_theme_color_override("font_color", Palette.MARFIM)
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.custom_minimum_size = Vector2(386, 30)
	box.add_child(_text)
	_dialogue.visible = false
	add_child(_dialogue)


func _draw_bar() -> void:
	if _player == null:
		return
	var w := 84.0
	var r := clampf(_player.health / float(_player.vitals.max_hp), 0.0, 1.0)
	_bar.draw_rect(Rect2(0, 0, w, 7), Palette.SOMBRA_PROFUNDA)
	_bar.draw_rect(Rect2(1, 1, w - 2, 5), Palette.BORDO_PROFUNDO)
	_bar.draw_rect(Rect2(1, 1, roundf((w - 2) * r), 5), Palette.VERMELHO_IMPERIAL)
	_bar.draw_rect(Rect2(1, 1, roundf((w - 2) * r), 1), Palette.TERRACOTA)
	_bar.draw_rect(Rect2(0, 0, w, 7), Palette.DOURADO_ANTIGO, false, 1.0)


func _process(delta: float) -> void:
	if _toast_time > 0.0:
		_toast_time -= delta
		_toast.modulate.a = clampf(_toast_time * 2.0, 0.0, 1.0)
	_prompt.text = ""
	if _player == null or _dialogue.visible:
		return
	var s := _player.state.id
	if s in [Player.IDLE, Player.WALK, Player.RUN, Player.TURN]:
		var it := _player.nearest_interactable()
		if it != null:
			_prompt.text = "E: %s" % it.prompt


func show_toast(text: String) -> void:
	_toast.text = text
	_toast_time = 1.6


func open_dialogue(speaker: String, lines: PackedStringArray) -> void:
	_lines = lines
	_line = 0
	_speaker.text = speaker
	_dialogue.visible = not lines.is_empty()
	_text.text = lines[0] if not lines.is_empty() else ""


## Próxima fala. Devolve false quando acabou (e fecha).
func advance_dialogue() -> bool:
	_line += 1
	if _line >= _lines.size():
		close_dialogue()
		return false
	_text.text = _lines[_line]
	return true


func close_dialogue() -> void:
	_dialogue.visible = false
