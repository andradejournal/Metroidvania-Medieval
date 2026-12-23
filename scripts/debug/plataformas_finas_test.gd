extends SceneTree
## Regressão do BUG-004: plataformas finas do Prólogo na camada 2.
##
## 1. Em toda sala do Prólogo, cada corpo com forma one-way está só na camada 2.
## 2. P02: esquivar sob a escada Solido_2–4 termina em pé (não em CROUCH).
## 3. P02: ↓ + pulo em cima do Solido_3 desce pela plataforma.
##
##   godot --headless --path . -s res://scripts/debug/plataformas_finas_test.gd

const DIR := "res://scenes/environments/prologo/"
const P02 := DIR + "P02_armazens.tscn"
const CHAO_P02 := 704.0

var _fails := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	# 1. Camada das plataformas finas, sem instanciar a sala inteira.
	var total := 0
	for f in DirAccess.get_files_at(DIR):
		if not f.ends_with(".tscn"):
			continue
		var cena := (load(DIR + f) as PackedScene).instantiate()
		var errados: Array[String] = []
		for body in cena.find_children("*", "CollisionObject2D", true, false):
			for c in body.get_children():
				if c is CollisionShape2D and (c as CollisionShape2D).one_way_collision:
					total += 1
					if (body as CollisionObject2D).collision_layer != 2:
						errados.append("%s(layer=%d)" % [body.name, (body as CollisionObject2D).collision_layer])
		cena.free()
		if not errados.is_empty():
			_check(false, "%s: plataformas finas fora da camada 2: %s" % [f.get_basename(), ", ".join(errados)])
	_check(total > 0, "%d plataformas finas do Prólogo na camada 2" % total)

	# 2 e 3. Comportamento na P02.
	change_scene_to_file(P02)
	while current_scene == null:
		await physics_frame
	await _frames(10)
	var p := get_first_node_in_group(&"player") as CharacterBody2D

	for x0 in [60.0, 100.0, 140.0, 180.0]:
		await _place(p, Vector2(x0, CHAO_P02 - 0.1))
		_tap("dash")
		await _frames(45)
		_check(p.get("state").id != &"CROUCH" and p.call("can_stand"),
				"P02: esquiva de x=%d sob a escada termina em pé (%s, x=%.0f)" % [x0, p.get("state").id, p.global_position.x])

	await _place(p, Vector2(208, 639.9))
	_check(p.call("on_one_way_floor"), "P02: Solido_3 reconhecido como plataforma fina")
	_press("move_down")
	await _frames(4)
	_tap("jump")
	await _frames(40)
	_release("move_down")
	await _frames(10)
	_check(absf(p.global_position.y - CHAO_P02) < 2.0,
			"P02: ↓ + pulo desce do Solido_3 até o chão (y=%.1f)" % p.global_position.y)

	print("PLATAFORMAS FINAS: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


func _place(p: CharacterBody2D, pos: Vector2) -> void:
	for a in ["move_left", "move_right", "move_down", "jump", "dash"]:
		_release(a)
	p.call("respawn", pos, false)
	p.velocity = Vector2.ZERO
	await _frames(15)


func _press(action: String) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = true
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _release(action: String) -> void:
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = false
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _tap(action: String) -> void:
	_press(action)
	await physics_frame
	_release(action)


func _check(ok: bool, nome: String) -> void:
	if not ok:
		_fails += 1
	print("%s  %s" % ["PASSOU" if ok else "FALHOU", nome])


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
