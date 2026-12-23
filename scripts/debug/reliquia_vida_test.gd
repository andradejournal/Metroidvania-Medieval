extends SceneTree
## Regressão do BUG-001: equipar e desequipar a Lasca do Gargano (+10 HP máx.)
## não pode curar Niketas. Usa o jogador de verdade (Player.refresh_stats).
##   godot --headless --path . -s res://scripts/debug/reliquia_vida_test.gd

var _fails := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var player := (load("res://scenes/player/niketas_jogador.tscn") as PackedScene).instantiate()
	var inv := Inventory.new()
	inv.name = "Inventory"
	inv.relic_slots = 2
	player.add_child(inv)
	root.add_child(player)
	await physics_frame
	var hp: Health = player.get("vitals")
	var base := hp.max_hp
	var lasca := ItemData.find(&"lasca_gargano")
	inv.add(lasca)
	_check(hp.current == base, "começa com a vida cheia (%d/%d)" % [hp.current, hp.max_hp])

	# Ferido: ciclos de equipar e desequipar não curam.
	hp.take_damage(base - 40)
	hp.set("_invulnerable_left", 0.0)
	for i in 3:
		inv.equip(lasca)
		_check(hp.max_hp == base + 10 and hp.current == 40,
				"ciclo %d, equipada: 40/%d (está %d/%d)" % [i + 1, base + 10, hp.current, hp.max_hp])
		inv.unequip(inv.equipped_slots_of(lasca)[0])
		_check(hp.max_hp == base and hp.current == 40,
				"ciclo %d, desequipada: 40/%d (está %d/%d)" % [i + 1, base, hp.current, hp.max_hp])

	# Vida cheia: continua cheia no novo máximo, e volta ao máximo antigo ao tirar.
	hp.heal(base)
	inv.equip(lasca)
	_check(hp.current == base + 10 and hp.max_hp == base + 10, "cheia + equipar: %d/%d" % [hp.current, hp.max_hp])
	inv.unequip(inv.equipped_slots_of(lasca)[0])
	_check(hp.current == base and hp.max_hp == base, "desequipar corta para %d/%d" % [hp.current, hp.max_hp])

	# Ferido acima do máximo sem a relíquia: só corta, não sobra cura.
	inv.equip(lasca)
	hp.take_damage(5)
	inv.unequip(inv.equipped_slots_of(lasca)[0])
	_check(hp.current == base and hp.max_hp == base, "105/110 desequipada vira %d/%d" % [hp.current, hp.max_hp])

	print("RELÍQUIA DE VIDA: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


func _check(ok: bool, nome: String) -> void:
	if not ok:
		_fails += 1
	print("%s  %s" % ["PASSOU" if ok else "FALHOU", nome])
