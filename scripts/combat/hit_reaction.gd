class_name HitReaction
extends Node
## Retorno visual de dano para um PixelCharacter (ou qualquer Node2D com Sprite2D).
##
## Fica como filho do personagem e escuta um Health irmão:
## golpe -> pisca, treme e mostra o número; morte -> some aos poucos;
## reviver -> volta ao normal.

const FLASH_SHADER := preload("res://assets/shaders/hit_flash.gdshader")

@export var health_path := NodePath("../Health")
@export var flash_time := 0.12
@export var shake_px := 2
@export var death_fade_time := 0.7
## Altura (acima dos pés) onde nascem os números de dano.
@export var number_height := 92

var _owner2d: Node2D
var _material: ShaderMaterial
var _base_position := Vector2.ZERO
var _tween: Tween


func _ready() -> void:
	_owner2d = get_parent() as Node2D
	var health := get_node_or_null(health_path) as Health
	if _owner2d == null or health == null:
		push_warning("HitReaction precisa de um pai Node2D e de um Health")
		return
	_material = ShaderMaterial.new()
	_material.shader = FLASH_SHADER
	_material.set_shader_parameter("flash_color", Palette.MARFIM)
	_apply_material.call_deferred()
	health.damaged.connect(_on_damaged)
	health.died.connect(_on_died)
	health.revived.connect(_on_revived)


## O Sprite2D do PixelCharacter é filho interno; por isso include_internal.
func _apply_material() -> void:
	for child in _owner2d.get_children(true):
		if child is Sprite2D:
			(child as Sprite2D).material = _material


func _on_damaged(amount: int) -> void:
	if _tween != null and _tween.is_valid():
		_tween.kill()
		_owner2d.position = _base_position
	_base_position = _owner2d.position
	_tween = create_tween()
	_tween.tween_method(_set_flash, 1.0, 0.0, flash_time)
	# Tremida em pixels inteiros: direita, esquerda, volta.
	var shake := create_tween()
	for dx in [shake_px, -shake_px, 0]:
		shake.tween_property(_owner2d, "position", _base_position + Vector2(dx, 0), 0.03)
	_spawn_number(amount)


func _on_died() -> void:
	var fade := create_tween()
	fade.tween_interval(flash_time)
	fade.tween_property(_owner2d, "modulate:a", 0.0, death_fade_time)


func _on_revived() -> void:
	_owner2d.modulate.a = 1.0
	_set_flash(0.0)


func _set_flash(value: float) -> void:
	_material.set_shader_parameter("flash", value)


## Número de dano que sobe e some. Vai para o pai do personagem, para não
## desaparecer junto com o corpo na morte.
func _spawn_number(amount: int) -> void:
	var label := Label.new()
	label.text = str(amount)
	label.add_theme_font_size_override("font_size", 8)
	label.add_theme_color_override("font_color", Palette.MARFIM)
	label.add_theme_color_override("font_shadow_color", Palette.SOMBRA_PROFUNDA)
	label.add_theme_constant_override("shadow_offset_x", 1)
	label.add_theme_constant_override("shadow_offset_y", 1)
	label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	label.size = Vector2(24, 10)
	var start := _base_position + Vector2(-12 + randi_range(-4, 4), -number_height)
	label.position = start
	_owner2d.get_parent().add_child(label)
	var t := label.create_tween().set_parallel()
	t.tween_property(label, "position:y", start.y - 12, 0.6).set_ease(Tween.EASE_OUT)
	t.tween_property(label, "modulate:a", 0.0, 0.3).set_delay(0.3)
	t.chain().tween_callback(label.queue_free)
