extends SceneTree
## Teste sem tela do Inventory e dos itens de data/items/.
##   godot --headless --path . -s res://scripts/debug/inventory_test.gd
## Sai com código 0 se tudo passou, 1 se algo falhou.

var _failures := 0


func _initialize() -> void:
	var owner_node := Node.new()
	owner_node.name = "Dono"
	var health := Health.new()
	health.name = "Health"
	health.max_hp = 100
	owner_node.add_child(health)
	var inv := Inventory.new()
	inv.name = "Inventory"
	inv.health_path = NodePath("../Health")
	inv.relic_slots = 2
	owner_node.add_child(inv)
	root.add_child(owner_node)

	var arruda := ItemData.find(&"ramo_arruda")
	var lasca := ItemData.find(&"lasca_gargano")
	var chave := ItemData.find(&"chave_poterna")
	var spathion := ItemData.find(&"spathion")
	var klibanion := ItemData.find(&"klibanion")
	_check(arruda != null and lasca != null and chave != null, "itens carregam por id")
	_check(ItemData.find(&"nao_existe") == null, "id inexistente devolve null")

	# Pilhas
	_check(inv.add(arruda, 5) == 5, "adiciona 5 arrudas")
	_check(inv.add(arruda, 10) == 4, "pilha para em 9")
	_check(inv.count(&"ramo_arruda") == 9, "conta 9 arrudas")
	_check(inv.add(chave) == 1 and inv.add(chave) == 0, "chave é única")

	# Uso
	_check(not inv.use(arruda), "com HP cheio a erva não é gasta")
	health.take_damage(40)
	_check(inv.use(arruda) and health.current == 85, "erva cura 25")
	_check(inv.count(&"ramo_arruda") == 8, "uso gasta uma unidade")
	_check(not inv.use(chave), "chave não se usa")

	# Equipamento
	_check(not inv.equip(spathion), "não equipa o que não tem")
	inv.add(spathion)
	inv.add(klibanion)
	inv.add(lasca)
	_check(inv.equip(spathion) and inv.weapon() == spathion, "equipa arma")
	_check(inv.equip(klibanion) and inv.armor() == klibanion, "equipa armadura")
	_check(not inv.equip(chave), "chave não se equipa")
	_check(inv.equip(lasca) and inv.relics()[0] == lasca, "relíquia vai no 1º encaixe livre")
	_check(not inv.equip(lasca, 1), "relíquia não ocupa dois encaixes")
	_check(inv.modifier(&"attack") == 12 and inv.modifier(&"defense") == 6 and inv.modifier(&"max_hp") == 10, "soma de atributos")
	_check(inv.items(ItemData.Category.CONSUMABLE).size() == 1, "filtro por categoria")

	# Remover desequipa
	inv.remove(lasca)
	_check(inv.relics()[0] == null and inv.modifier(&"max_hp") == 0, "remover desequipa a relíquia")

	# Save e load
	inv.add(lasca)
	inv.equip(lasca, 1)
	var saved := inv.to_dict()
	var json := JSON.stringify(saved)
	var other := Inventory.new()
	other.relic_slots = 2
	root.add_child(other)
	other.from_dict(JSON.parse_string(json))
	_check(other.count(&"ramo_arruda") == 8 and other.has(&"chave_poterna"), "load: contagens")
	_check(other.weapon() == spathion and other.armor() == klibanion, "load: arma e armadura")
	_check(other.relics()[1] == lasca and other.relics()[0] == null, "load: relíquia no encaixe certo")
	other.from_dict({"items": {"sumiu": 1, "spathion": 1}, "equipment": {"armor": "spathion"}})
	_check(other.has(&"spathion") and other.armor() == null, "load: ignora id sumido e encaixe errado")

	print("Inventory: %s" % ("OK" if _failures == 0 else "%d falha(s)" % _failures))
	quit(0 if _failures == 0 else 1)


func _check(condition: bool, label: String) -> void:
	if condition:
		print("  ok    ", label)
	else:
		_failures += 1
		printerr("  FALHA ", label)
