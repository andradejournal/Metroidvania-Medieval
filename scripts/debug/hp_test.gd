extends Node2D
## Cena de teste do HP básico: Niketas contra um Soldado Reanimado no cais.
##
## Sem movimento nem IA: as ações só disparam os golpes, para validar
## Health, HealthBar, HitReaction e o Inventory de Niketas.
##   J  Niketas golpeia o Reanimado (dano + ataque do equipamento)
##   K  o Reanimado golpeia Niketas (dano − defesa do equipamento, mínimo 1)
##   H  Niketas usa um Ramo de arruda do inventário
##   E  Niketas veste ou tira espada e armadura (visual equipado/livre)
##   R  revive os dois com HP cheio e repõe as arrudas

const HERB_ID := &"ramo_arruda"

@export var player_damage := 20
@export var enemy_damage := 15
## Arrudas repostas pelo R.
@export var herb_refill := 3

@onready var _player_health: Health = $Niketas/Health
@onready var _enemy_health: Health = $Reanimado/Health
@onready var _inventory: Inventory = $Niketas/Inventory
@onready var _hud_label: Label = $HUD/Nome
@onready var _hint: Label = $HUD/Dica

var _base_max_hp := 0


func _ready() -> void:
	for label: Label in [_hud_label, _hint]:
		label.add_theme_color_override("font_color", Palette.MARFIM)
		label.add_theme_color_override("font_shadow_color", Palette.SOMBRA_PROFUNDA)
	_base_max_hp = _player_health.max_hp
	_player_health.changed.connect(func(_c: int, _m: int) -> void: _update_hud())
	_player_health.died.connect(func() -> void: _hud_label.text = "NIKETAS  caído  (R)")
	_enemy_health.died.connect(func() -> void: _hint.text = "Reanimado derrotado.  R: reviver")
	_inventory.item_added.connect(func(_i: ItemData, _n: int) -> void: _update_hud())
	_inventory.item_removed.connect(func(_i: ItemData, _n: int) -> void: _update_hud())
	_inventory.equipment_changed.connect(func(_s: StringName, _i: ItemData) -> void: _apply_equipment())
	# Começa com tudo o que carrega vestido.
	for item in _inventory.items():
		if item.is_equippable():
			_inventory.equip(item)
	_player_health.revive()
	_update_hud()
	_reset_hint()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("hp_attack") and not _enemy_health.is_dead():
		_reset_hint()
	if event.is_action_pressed("hp_attack"):
		if not _player_health.is_dead():
			_enemy_health.take_damage(player_damage + _inventory.modifier(&"attack"))
	elif event.is_action_pressed("hp_take_hit"):
		if not _enemy_health.is_dead():
			_player_health.take_damage(maxi(1, enemy_damage - _inventory.modifier(&"defense")))
	elif event.is_action_pressed("hp_heal"):
		var herb := ItemData.find(HERB_ID)
		if _inventory.use(herb):
			_reset_hint()
		else:
			_hint.text = "Sem arruda." if not _inventory.has(HERB_ID) else "HP cheio: a arruda não é gasta."
	elif event.is_action_pressed("inv_toggle_gear"):
		_toggle_gear()
		if not _enemy_health.is_dead():
			_reset_hint()
	elif event.is_action_pressed("hp_reset"):
		_player_health.revive()
		_enemy_health.revive()
		var herb := ItemData.find(HERB_ID)
		_inventory.add(herb, herb_refill - _inventory.count(HERB_ID))
		_reset_hint()
	else:
		return
	get_viewport().set_input_as_handled()


## Tira arma e armadura se alguma estiver vestida; senão veste as que tiver.
func _toggle_gear() -> void:
	if _inventory.weapon() != null or _inventory.armor() != null:
		_inventory.unequip(Inventory.SLOT_WEAPON)
		_inventory.unequip(Inventory.SLOT_ARMOR)
		return
	for category in [ItemData.Category.WEAPON, ItemData.Category.ARMOR]:
		var owned := _inventory.items(category)
		if not owned.is_empty():
			_inventory.equip(owned[0])


## Bônus de HP máximo das relíquias (e do que mais der max_hp).
func _apply_equipment() -> void:
	_player_health.max_hp = _base_max_hp + _inventory.modifier(&"max_hp")
	_player_health.changed.emit(_player_health.current, _player_health.max_hp)
	_update_hud()


func _update_hud() -> void:
	if _player_health.is_dead():
		return
	var gear := "equipado" if _inventory.weapon() != null else "livre"
	_hud_label.text = "NIKETAS  %d/%d   arruda x%d   %s   atq %+d  def %+d" % [
		_player_health.current, _player_health.max_hp, _inventory.count(HERB_ID), gear,
		_inventory.modifier(&"attack"), _inventory.modifier(&"defense"),
	]


func _reset_hint() -> void:
	_hint.text = "J golpear   K receber golpe   H usar arruda   E equipamento   R reviver"
