extends Node2D
## Cena de teste do HP básico: Niketas contra um Soldado Reanimado no cais.
##
## Sem movimento nem IA: as ações só disparam os golpes, para validar
## Health, HealthBar e HitReaction.
##   J  Niketas golpeia o Reanimado
##   K  o Reanimado golpeia Niketas
##   H  Niketas se cura
##   R  revive os dois com HP cheio

@export var player_damage := 20
@export var enemy_damage := 15
@export var heal_amount := 25

@onready var _player_health: Health = $Niketas/Health
@onready var _enemy_health: Health = $Reanimado/Health
@onready var _hud_label: Label = $HUD/Nome
@onready var _hint: Label = $HUD/Dica


func _ready() -> void:
	for label: Label in [_hud_label, _hint]:
		label.add_theme_color_override("font_color", Palette.MARFIM)
		label.add_theme_color_override("font_shadow_color", Palette.SOMBRA_PROFUNDA)
	_player_health.changed.connect(_update_hud)
	_player_health.died.connect(func() -> void: _hud_label.text = "NIKETAS  caído  (R)")
	_enemy_health.died.connect(func() -> void: _hint.text = "Reanimado derrotado.  R: reviver")
	_update_hud(_player_health.current, _player_health.max_hp)
	_reset_hint()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("hp_attack"):
		if not _player_health.is_dead():
			_enemy_health.take_damage(player_damage)
	elif event.is_action_pressed("hp_take_hit"):
		if not _enemy_health.is_dead():
			_player_health.take_damage(enemy_damage)
	elif event.is_action_pressed("hp_heal"):
		_player_health.heal(heal_amount)
	elif event.is_action_pressed("hp_reset"):
		_player_health.revive()
		_enemy_health.revive()
		_reset_hint()
	else:
		return
	get_viewport().set_input_as_handled()


func _update_hud(current: int, maximum: int) -> void:
	_hud_label.text = "NIKETAS  %d/%d" % [current, maximum]


func _reset_hint() -> void:
	_hint.text = "J golpear   K receber golpe   H curar   R reviver"
