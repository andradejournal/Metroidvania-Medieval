extends SceneTree
## Rota da dungeon do Prólogo: o robô entra em D01 pela V03 e segue
## D01 → D02 → D03 → D04 → D06 → D07 → D08 → D01 (corda do atalho), caindo nos buracos.
##
##   godot --headless --fixed-fps 60 --path . -s res://scripts/debug/prologo_dungeon_test.gd
##
## Cada passo começa num marcador de chegada, anda na direção dada e espera a
## passagem levar para a sala seguinte. Pula quando trava.

const DIR := "res://scenes/environments/prologo/"
const LIMITE := 3000

# (sala de partida, marcador de chegada, ação, sala de destino[, extra])
# extra: {"x": px, "dy": px} põe o robô num ponto x do piso (dy = altura sobre o piso,
# negativa = acima), em vez do marcador. A ação "pula" fica pulando (sobe a "escada").
# D03 e D08 têm entrada e saída no alto: descer o ziguezague e subir os degraus são
# checados pelo gerador (alcance), e aqui o robô parte do piso ou da borda.
const ROTA := [
	["D01_vestibulo", "EntradaPoco_V03", "move_right", "D02_cripta"],
	["D02_cripta", "EntradaOeste", "move_right", "D03_poco"],
	["D03_poco", "", "move_left", "D04_ossuario", {"x": 560.0, "dy": 0.0}],
	["D04_ossuario", "EntradaPoco_D03", "move_left", "D06_celas"],
	["D06_celas", "EntradaLeste", "move_left", "D07_camara_ritual"],
	["D07_camara_ritual", "EntradaPoco_D06", "move_right", "D08_arena"],
	["D08_arena", "", "move_up", "D01_vestibulo", {"x": 1152.0, "dy": -192.0}],   # sobe a corda
]

var _fails := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	change_scene_to_file(DIR + ROTA[0][0] + ".tscn")
	await _frames(10)
	var st: Node = root.get_node("SceneTransition")
	st.fade_time = 0.05

	# O atalho D08 → D01 só abre depois da vitória sobre o Vardan (BossArena): a luta tem
	# teste próprio (d08_arena_test.gd); aqui a vitória já vem gravada no save do MetSys.
	var metsys: Node = root.get_node("MetSys")
	if metsys.save_data == null:
		metsys.set_save_data()
	metsys.save_data.stored_objects[&"prologo/D08/B01"] = true

	for passo in ROTA:
		await _passo(st, passo[0], passo[1], passo[2], passo[3], passo[4] if passo.size() > 4 else {})

	print("DUNGEON: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


func _player() -> CharacterBody2D:
	return get_first_node_in_group(&"player") as CharacterBody2D


func _passo(st: Node, origem: String, marcador: String, acao: String, destino: String, extra: Dictionary) -> void:
	await _frames(5)
	var atual := current_scene.scene_file_path
	if atual != DIR + origem + ".tscn":
		_falha("esperava estar em %s, está em %s" % [origem, atual])
		return
	var p := _player()
	if extra.has("x"):
		var piso := (current_scene.find_child("EntradaOeste", true, false) as Node2D).global_position.y
		p.global_position = Vector2(float(extra["x"]), piso + float(extra["dy"]))
	else:
		var m := current_scene.find_child(marcador, true, false) as Node2D
		if m == null:
			_falha("%s: marcador %s não existe" % [origem, marcador])
			return
		p.global_position = m.global_position
	p.velocity = Vector2.ZERO
	await _frames(5)
	if acao != "pula":
		Input.action_press(acao)
		Input.action_press("run")
	var quadros := 0
	var parado := 0
	var x_ant := p.global_position.x
	while quadros < LIMITE and not st.busy:
		await physics_frame
		quadros += 1
		p = _player()
		if absf(p.global_position.x - x_ant) < 0.3:
			parado += 1
		else:
			parado = 0
		x_ant = p.global_position.x
		if acao == "pula":
			if quadros % 40 == 1:
				_evento("jump", true)
			elif quadros % 40 == 6:
				_evento("jump", false)
		elif parado > 4 and p.is_on_floor():
			_evento("jump", true)
		elif parado == 0 or not p.is_on_floor():
			if parado == 0:
				_evento("jump", false)
	if acao != "pula":
		Input.action_release(acao)
		Input.action_release("run")
	_evento("jump", false)
	while st.busy:
		await physics_frame
	await _frames(5)
	var chegou := current_scene.scene_file_path == DIR + destino + ".tscn"
	if chegou:
		print("PASSOU  %s -> %s (%d quadros)" % [origem, destino, quadros])
	else:
		_falha("%s -> %s (%d quadros), está em %s" % [origem, destino, quadros, current_scene.scene_file_path])


func _falha(msg: String) -> void:
	_fails += 1
	print("FALHOU  " + msg)


func _evento(acao: String, pressionado: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = acao
	ev.pressed = pressionado
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
