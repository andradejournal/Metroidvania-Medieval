extends SceneTree
## Screenshots reais da cena jogável (Beta 0.1). Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_gameplay.gd
## Saída em docs/screenshots/beta01_<nome>.png (640x360) e _x3.png (1920x1080).

const SCENE := "res://scenes/environments/cais_jogavel.tscn"
const OUT_DIR := "res://docs/screenshots"

var scene: Node
var p: CharacterBody2D
var cam: Node


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	scene = load(SCENE).instantiate()
	root.add_child(scene)
	current_scene = scene
	p = scene.get_node("Niketas")
	cam = scene.get_node("Camera")
	await _frames(20)
	await _save("beta01_inicio")

	# Correndo com painel F1 e colisões F2.
	_tap("debug_panel")
	_tap("debug_collisions")
	_hold("run")
	_hold("move_right")
	await _frames(40)
	await _save("beta01_debug_colisoes")
	_release("run")
	_release("move_right")
	_tap("debug_panel")
	_tap("debug_collisions")

	# Combo no boneco, no quadro ativo do 3º golpe, com hitbox visível.
	await _place(Vector2(398, 287))
	_tap("debug_collisions")
	_tap("attack")
	for i in 60:
		await physics_frame
		if i == 12 or i == 34:
			_tap("attack")
		if p.state.id == &"ATTACK_03" and p.hitbox.active:
			break
	await process_frame
	await _save("beta01_combo_boneco")
	_tap("debug_collisions")
	await _frames(40)

	# Pulo na plataforma suspensa sobre o abismo.
	await _place(Vector2(930, 287))
	_hold("move_right")
	_press("jump")
	await _frames(22)
	await _save("beta01_pulo_abismo")
	_release("jump")
	_release("move_right")
	await _frames(60)

	# Passagem baixa, agachado.
	await _place(Vector2(1150, 287))
	_hold("move_down")
	_hold("move_right")
	await _frames(75)
	await _save("beta01_passagem_baixa")
	_release("move_down")
	_release("move_right")
	await _frames(40)

	# Rezando no oratório.
	await _place(Vector2(1380, 287))
	_tap("interact")
	await _frames(90)
	await _save("beta01_oratorio")
	await _frames(160)

	# Conversa com Theodoros.
	await _place(Vector2(1320, 287))
	_tap("interact")
	await _frames(10)
	await _save("beta01_dialogo")
	_tap("interact")
	_tap("interact")
	await _frames(10)

	# Escada.
	await _place(Vector2(1470, 287))
	_hold("move_up")
	await _frames(70)
	await _save("beta01_escada")
	_release("move_up")
	await _frames(100)

	# Pendurado na borda.
	await _place(Vector2(1660, 287))
	_hold("move_right")
	await _frames(4)
	_press("jump")
	for i in 60:
		await physics_frame
		if p.state.id == &"LEDGE_HANG":
			break
	_release("jump")
	_release("move_right")
	await _frames(4)
	await _save("beta01_borda")
	await _frames(60)

	# Reanimado atacando.
	var enemy: Node = scene.get_node_or_null("Inimigos/Reanimado")
	await _place(Vector2(1790, 215))
	p.set("debug_invincible", true)
	for i in 400:
		await physics_frame
		if enemy and enemy.call("state_name") == "ATTACK" and enemy.get("state_time") > 0.3:
			break
	_tap("debug_collisions")
	await _frames(14)
	await _save("beta01_reanimado")
	_tap("debug_collisions")

	# Controles de toque visíveis.
	# Subindo a escadaria de pedra (declive), com o guindaste e a carroça ao fundo.
	await _place(Vector2(500, 287))
	_hold("move_right")
	await _frames(75)
	_release("move_right")
	await _save("beta01_escadaria")
	# Os botões só são montados no _ready: recria a camada forçando a exibição.
	var old := scene.get_node("TouchControls")
	var touch: CanvasLayer = load("res://scripts/ui/touch_controls.gd").new()
	touch.set("force_visible", true)
	touch.set("layout", 2)
	old.queue_free()
	scene.add_child(touch)
	p.set("debug_invincible", false)
	await _place(Vector2(470, 287))
	await _frames(10)
	await _save("beta01_toque")
	quit()


func _place(pos: Vector2) -> void:
	for a in ["move_left", "move_right", "move_up", "move_down", "run", "jump", "block"]:
		_release(a)
	p.call("respawn", pos, false)
	p.set("invulnerable_timer", 0.0)
	cam.call("snap_to_target")
	await _frames(8)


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


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
	await process_frame


func _save(nome: String) -> void:
	await process_frame
	await process_frame
	var base := "%s/%s" % [OUT_DIR, nome]
	var img := root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(base + ".png"))
	img.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	img.save_png(ProjectSettings.globalize_path(base + "_x3.png"))
	print("capturado: ", base)
