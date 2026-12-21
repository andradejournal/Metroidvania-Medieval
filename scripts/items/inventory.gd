class_name Inventory
extends Node
## Itens que um personagem carrega e o que ele tem equipado.
##
## Componente puro, como o Health: não desenha nada. A tela (quando existir)
## escuta os sinais. Modelo de metroidvania: sem grade nem peso; cada item tem
## uma contagem limitada pela pilha do próprio ItemData.
##
## Encaixes de equipamento: &"weapon", &"armor" e &"relic_0" … &"relic_N".

signal item_added(item: ItemData, amount: int)
signal item_removed(item: ItemData, amount: int)
signal item_used(item: ItemData)
## `item` é null quando o encaixe foi esvaziado.
signal equipment_changed(slot: StringName, item: ItemData)

const SLOT_WEAPON := &"weapon"
const SLOT_ARMOR := &"armor"
const RELIC_PREFIX := "relic_"

## Itens com que o dono começa (um de cada; repita na lista para mais).
@export var starting_items: Array[ItemData] = []
@export_range(1, 8) var relic_slots := 3:
	set(v):
		relic_slots = v
		_resize_relics()
## Health que os consumíveis curam. Vazio = consumíveis de cura não funcionam.
@export var health_path := NodePath()
## PixelCharacter cujo visual equipado/livre segue a arma e a armadura.
@export var character_path := NodePath()

# Ordem de inserção = ordem de aquisição (o Dictionary do Godot preserva).
var _counts: Dictionary[StringName, int] = {}
var _items: Dictionary[StringName, ItemData] = {}
var _equipped: Dictionary[StringName, ItemData] = {}


func _ready() -> void:
	_resize_relics()
	for item in starting_items:
		if item != null:
			add(item)
	# Adiado: o dono (pai) ainda está montando os filhos durante o _ready.
	_sync_character.call_deferred()


# --- Posse -----------------------------------------------------------------

## Adiciona até `amount` unidades e devolve quantas couberam.
func add(item: ItemData, amount := 1) -> int:
	if item == null or amount <= 0:
		return 0
	var have := count(item.id)
	var added := mini(amount, item.stack_limit() - have)
	if added <= 0:
		return 0
	_counts[item.id] = have + added
	_items[item.id] = item
	item_added.emit(item, added)
	return added


## Tira até `amount` unidades e devolve quantas saíram. Sem nenhuma, desequipa.
func remove(item: ItemData, amount := 1) -> int:
	if item == null or amount <= 0:
		return 0
	var have := count(item.id)
	var removed := mini(amount, have)
	if removed == 0:
		return 0
	if have - removed == 0:
		_counts.erase(item.id)
		_items.erase(item.id)
		for slot in equipped_slots_of(item):
			unequip(slot)
	else:
		_counts[item.id] = have - removed
	item_removed.emit(item, removed)
	return removed


func count(item_id: StringName) -> int:
	return _counts.get(item_id, 0)


func has(item_id: StringName) -> bool:
	return count(item_id) > 0


## Itens possuídos em ordem de aquisição; `category` -1 = todos.
func items(category := -1) -> Array[ItemData]:
	var result: Array[ItemData] = []
	for item: ItemData in _items.values():
		if category == -1 or item.category == category:
			result.append(item)
	return result


# --- Uso -------------------------------------------------------------------

## Usa um consumível. Devolve false se não tem, se não é consumível ou se
## não faria efeito (HP cheio): nesses casos nada é gasto.
func use(item: ItemData) -> bool:
	if item == null or not item.is_consumable() or not has(item.id):
		return false
	if item.heal_amount > 0:
		var health := _health()
		if health == null or health.heal(item.heal_amount) == 0:
			return false
	remove(item, 1)
	item_used.emit(item)
	return true


# --- Equipamento -----------------------------------------------------------

## Equipa um item possuído. Arma e armadura vão no encaixe próprio (trocando
## o anterior). Relíquias vão em `relic_slot`, ou no primeiro encaixe livre
## quando ele é -1; sem encaixe livre, falha. Uma relíquia não ocupa dois encaixes.
func equip(item: ItemData, relic_slot := -1) -> bool:
	if item == null or not item.is_equippable() or not has(item.id):
		return false
	var slot: StringName
	match item.category:
		ItemData.Category.WEAPON:
			slot = SLOT_WEAPON
		ItemData.Category.ARMOR:
			slot = SLOT_ARMOR
		ItemData.Category.RELIC:
			if is_equipped(item):
				return false
			if relic_slot == -1:
				relic_slot = _free_relic_slot()
			if relic_slot < 0 or relic_slot >= relic_slots:
				return false
			slot = StringName(RELIC_PREFIX + str(relic_slot))
	if _equipped.get(slot) == item:
		return true
	_equipped[slot] = item
	equipment_changed.emit(slot, item)
	_sync_character()
	return true


## Esvazia um encaixe e devolve o que estava nele (o item continua no inventário).
func unequip(slot: StringName) -> ItemData:
	var old: ItemData = _equipped.get(slot)
	if old == null:
		return null
	_equipped[slot] = null
	equipment_changed.emit(slot, null)
	_sync_character()
	return old


func equipped(slot: StringName) -> ItemData:
	return _equipped.get(slot)


func weapon() -> ItemData:
	return equipped(SLOT_WEAPON)


func armor() -> ItemData:
	return equipped(SLOT_ARMOR)


## Relíquias por encaixe (null nos vazios), tamanho = relic_slots.
func relics() -> Array[ItemData]:
	var result: Array[ItemData] = []
	for i in relic_slots:
		result.append(_equipped.get(StringName(RELIC_PREFIX + str(i))))
	return result


func is_equipped(item: ItemData) -> bool:
	return not equipped_slots_of(item).is_empty()


func equipped_slots_of(item: ItemData) -> Array[StringName]:
	var result: Array[StringName] = []
	for slot: StringName in _equipped:
		if item != null and _equipped[slot] == item:
			result.append(slot)
	return result


## Soma de um atributo em tudo que está equipado (ex.: modifier(&"defense")).
func modifier(stat: StringName) -> int:
	var total := 0
	for item: ItemData in _equipped.values():
		if item != null:
			total += item.modifiers.get(stat, 0)
	return total


# --- Save ------------------------------------------------------------------

## Estado em tipos simples (serve para JSON ou ConfigFile).
func to_dict() -> Dictionary:
	var counts := {}
	for item_id: StringName in _counts:
		counts[String(item_id)] = _counts[item_id]
	var equipment := {}
	for slot: StringName in _equipped:
		if _equipped[slot] != null:
			equipment[String(slot)] = String(_equipped[slot].id)
	return {"items": counts, "equipment": equipment}


## Restaura o estado salvo. Ids que não existem mais em data/items/ são ignorados
## com aviso. Substitui tudo o que havia (sem emitir item_added por item).
func from_dict(data: Dictionary) -> void:
	_counts.clear()
	_items.clear()
	_equipped.clear()
	_resize_relics()
	var counts: Dictionary = data.get("items", {})
	for key: String in counts:
		var item := ItemData.find(StringName(key))
		if item == null:
			push_warning("Inventory: item salvo '%s' não existe mais" % key)
			continue
		var amount := mini(int(counts[key]), item.stack_limit())
		if amount > 0:
			_counts[item.id] = amount
			_items[item.id] = item
	var equipment: Dictionary = data.get("equipment", {})
	for slot_name: String in equipment:
		var slot := StringName(slot_name)
		var item: ItemData = _items.get(StringName(equipment[slot_name]))
		if _slot_accepts(slot, item) and not (item.category == ItemData.Category.RELIC and is_equipped(item)):
			_equipped[slot] = item
	for slot: StringName in _equipped:
		equipment_changed.emit(slot, _equipped[slot])
	_sync_character()


# --- Interno ---------------------------------------------------------------

func _resize_relics() -> void:
	for i in 8:
		var slot := StringName(RELIC_PREFIX + str(i))
		if i < relic_slots:
			if not _equipped.has(slot):
				_equipped[slot] = null
		elif _equipped.has(slot):
			var old: ItemData = _equipped[slot]
			_equipped.erase(slot)
			if old != null and is_inside_tree():
				equipment_changed.emit(slot, null)


func _slot_accepts(slot: StringName, item: ItemData) -> bool:
	if item == null:
		return false
	match item.category:
		ItemData.Category.WEAPON:
			return slot == SLOT_WEAPON
		ItemData.Category.ARMOR:
			return slot == SLOT_ARMOR
		ItemData.Category.RELIC:
			return String(slot).begins_with(RELIC_PREFIX) and _equipped.has(slot)
	return false


func _free_relic_slot() -> int:
	for i in relic_slots:
		if _equipped.get(StringName(RELIC_PREFIX + str(i))) == null:
			return i
	return -1


func _health() -> Health:
	if health_path.is_empty():
		return null
	return get_node_or_null(health_path) as Health


## Equipado = tem arma ou armadura; livre = nenhuma das duas.
func _sync_character() -> void:
	if character_path.is_empty() or not is_inside_tree():
		return
	# Sem tipar como PixelCharacter: o Inventory não depende da cadeia visual.
	var character := get_node_or_null(character_path)
	if character != null and "equipped" in character:
		character.set("equipped", weapon() != null or armor() != null)
