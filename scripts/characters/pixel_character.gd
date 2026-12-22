@tool
class_name PixelCharacter
extends Node2D
## Personagem ou inimigo do protótipo visual, com idle e caminhada opcionais.
##
## A posição do nó é o ponto de contato dos pés com o chão.
## A animação roda em FPS próprio (6–10), independente dos 60 FPS da engine.
## Mostra o nome com F1 (sinal VisualSettings.labels_toggled).
##
## Variantes opcionais (elenco V3): equipado/livre e direita/esquerda.
## `sheet` é a variante equipada olhando para a direita; as outras três são
## texturas próprias, desenhadas já espelhadas (nunca use flip_h).

@export var sheet: Texture2D:
	set(v):
		sheet = v
		_rebuild()
## Livre (sem o objeto principal nas mãos), olhando para a direita.
@export var sheet_free: Texture2D:
	set(v):
		sheet_free = v
		_rebuild()
## Equipado, olhando para a esquerda.
@export var sheet_left: Texture2D:
	set(v):
		sheet_left = v
		_rebuild()
## Livre, olhando para a esquerda.
@export var sheet_free_left: Texture2D:
	set(v):
		sheet_free_left = v
		_rebuild()
## Folhas de caminhada equipada, em células 96x80 (8 quadros a 8 FPS).
@export var walk_sheet: Texture2D:
	set(v):
		walk_sheet = v
		_rebuild()
@export var walk_sheet_left: Texture2D:
	set(v):
		walk_sheet_left = v
		_rebuild()
## Folhas opcionais de repouso e ataque equipado, na mesma grade de 96x80.
@export var idle_sheet: Texture2D:
	set(v):
		idle_sheet = v
		_rebuild()
@export var idle_sheet_left: Texture2D:
	set(v):
		idle_sheet_left = v
		_rebuild()
@export var attack_sheet: Texture2D
@export var attack_sheet_left: Texture2D
@export var attack_fps := 10.0
@export var walking := false:
	set(v):
		if walking != v:
			walking = v
			_time = 0.0
			_rebuild()
@export var equipped := true:
	set(v):
		equipped = v
		_rebuild()
@export var facing_right := true:
	set(v):
		facing_right = v
		_rebuild()
@export_range(1, 32) var frame_count := 8:
	set(v):
		frame_count = v
		_rebuild()
@export_range(1.0, 12.0, 1.0) var fps := 8.0
## Coluna, dentro do frame, que fica sobre a posição do nó (centro entre os pés).
@export var anchor_x := 0:
	set(v):
		anchor_x = v
		_rebuild()
## Linha, dentro do frame, da última fileira de pixels do pé.
@export var feet_row := 0:
	set(v):
		feet_row = v
		_rebuild()
@export var display_name := ""
## Começa num frame aleatório para personagens iguais não ficarem sincronizados.
@export var random_start := true

var _sprite: Sprite2D
var _label: Label
var _time := 0.0
var _attacking := false


func _ready() -> void:
	_rebuild()
	if random_start and not Engine.is_editor_hint():
		_time = randf() * frame_count / fps
	if Engine.is_editor_hint():
		return
	_label = Label.new()
	_label.text = display_name
	_label.add_theme_font_size_override("font_size", 8)
	_label.add_theme_color_override("font_color", Palette.MARFIM)
	_label.add_theme_color_override("font_shadow_color", Palette.SOMBRA_PROFUNDA)
	_label.add_theme_constant_override("shadow_offset_x", 1)
	_label.add_theme_constant_override("shadow_offset_y", 1)
	_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_label.size = Vector2(80, 10)
	_label.position = Vector2(-40, -feet_row - 12)
	_label.visible = VisualSettings.labels_visible
	add_child(_label)
	VisualSettings.labels_toggled.connect(func(v: bool) -> void: _label.visible = v)


func _process(delta: float) -> void:
	if _sprite == null or _sprite.hframes <= 1:
		return
	_time += delta
	var active_fps := fps
	if _attacking:
		active_fps = attack_fps
	elif _current_walk_sheet() != null:
		active_fps = 8.0
	elif _current_idle_sheet() != null:
		active_fps = 6.0
	var index := int(_time * active_fps)
	if _attacking and index >= _sprite.hframes:
		_attacking = false
		_time = 0.0
		_rebuild()
		return
	_sprite.frame = index % _sprite.hframes


func _rebuild() -> void:
	if not is_inside_tree():
		return
	if _sprite == null:
		_sprite = Sprite2D.new()
		_sprite.centered = false
		add_child(_sprite, false, Node.INTERNAL_MODE_FRONT)
	var animated: Texture2D = null
	if _attacking:
		animated = attack_sheet if facing_right else attack_sheet_left
		if not equipped or animated == null:
			_attacking = false
			animated = null
	if animated == null:
		animated = _current_walk_sheet()
	if animated == null:
		animated = _current_idle_sheet()
	_sprite.texture = animated if animated != null else _current_sheet()
	_sprite.hframes = int(animated.get_width() / 96.0) if animated != null else maxi(1, frame_count)
	_sprite.frame = 0
	_sprite.offset = Vector2(-anchor_x, -(feet_row + 1))


## Toca um golpe completo e volta automaticamente ao repouso ou caminhada.
func play_attack() -> void:
	if not equipped or attack_sheet == null or attack_sheet_left == null:
		return
	_attacking = true
	_time = 0.0
	_rebuild()


func _current_idle_sheet() -> Texture2D:
	if not equipped:
		return null
	return idle_sheet if facing_right else idle_sheet_left


func _current_walk_sheet() -> Texture2D:
	if not walking or not equipped:
		return null
	return walk_sheet if facing_right else walk_sheet_left


## Textura da variante atual; cai para `sheet` se a variante não existir.
func _current_sheet() -> Texture2D:
	var chosen: Texture2D
	if facing_right:
		chosen = sheet if equipped else sheet_free
	else:
		chosen = sheet_left if equipped else sheet_free_left
	return chosen if chosen != null else sheet
