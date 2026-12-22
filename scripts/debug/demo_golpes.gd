extends SceneTree
## Demonstração visual dos golpes especiais (abre janela, sem teste).
## O jogador executa cada golpe sozinho, com uma legenda na tela.
##
##   godot --path . -s res://scripts/debug/demo_golpes.gd

const SCENE := "res://scenes/environments/cais_jogavel.tscn"
const REANIMADO := "res://scenes/enemies/reanimado_ia.tscn"
const ST_STAGGER := 5

var scene: Node
var p: CharacterBody2D
var label: Label


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	scene = load(SCENE).instantiate()
	root.add_child(scene)
	current_scene = scene
	p = scene.get_node("Niketas")
	p.set("debug_invincible", true)
	for old_enemy in get_nodes_in_group(&"enemy"):
		old_enemy.queue_free()
	var layer := CanvasLayer.new()
	layer.layer = 100
	label = Label.new()
	label.position = Vector2(12, 10)
	label.add_theme_font_size_override("font_size", 8)
	layer.add_child(label)
	root.add_child(layer)
	await _wait(1.0)

	await _say("CORTE DE ARROMBAR  (cima + ataque)")
	_place(Vector2(200, 287))
	await _wait(0.6)
	_hold("move_up")
	_tap("attack")
	await _wait(0.9)
	_release("move_up")
	await _wait(0.8)

	await _say("GOLPE DE PESO  (segurar heavy, soltar)  -  quebra a guarda")
	_place(Vector2(200, 287))
	var e: Node2D = _spawn(Vector2(238, 288))
	await _wait(0.8)
	_hold("heavy")
	await _wait(0.8)
	_release("heavy")
	await _wait(1.0)

	await _say("EXECUCAO  (inimigo desequilibrado + ataque)")
	e.queue_free()
	_place(Vector2(200, 287))
	e = _spawn(Vector2(232, 288))
	e.call("_set_state", ST_STAGGER)
	await _wait(0.8)
	_tap("attack")
	await _wait(1.8)

	await _say("QUEDA SAGRADA  (no ar: baixo + ataque)  -  quica no inimigo")
	_place(Vector2(200, 160))
	e = _spawn(Vector2(200, 288))
	await _wait(0.3)
	_hold("move_down")
	_tap("attack")
	await _wait(1.0)
	_release("move_down")
	await _wait(1.5)

	await _say("Fim da demonstracao")
	await _wait(1.5)
	quit()


func _say(text: String) -> void:
	label.text = text
	print(text)
	await _wait(0.4)


func _spawn(at: Vector2) -> Node2D:
	var e: Node2D = load(REANIMADO).instantiate()
	e.set("patrol_left", at.x - 1.0)
	e.set("patrol_right", at.x + 1.0)
	e.set("sight_range", 0.0)
	scene.add_child(e)
	e.global_position = at
	return e


func _place(pos: Vector2) -> void:
	for a in ["move_left", "move_right", "move_up", "move_down", "jump", "block", "heavy"]:
		_release(a)
	p.call("respawn", pos, false)
	p.set("invulnerable_timer", 0.0)
	p.velocity = Vector2.ZERO
	p.set("facing", 1)


func _wait(sec: float) -> void:
	await create_timer(sec).timeout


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


func _hold(action: String) -> void:
	_press(action)


func _tap(action: String) -> void:
	_press(action)
	_release(action)
