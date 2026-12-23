extends SceneTree
## Fluxo do comboio (especificação v1.0, T03–T07): P04 → reconhecimento V01/V02 → volta → V03.
##
##   godot --headless --fixed-fps 60 --path . -s res://scripts/debug/comboio_test.gd
##
## Os inimigos são "mortos" pelo estado DEATH da IA (a luta em si tem teste próprio).

const DIR := "res://scenes/environments/prologo/"
const P04 := DIR + "P04_portao.tscn"
const V01 := DIR + "V01_estrada.tscn"
const V02 := DIR + "V02_ruinas_baixas.tscn"
const V03 := DIR + "V03_ponte.tscn"
const MARCOS := [&"comboio_instruido", &"estrada_limpa", &"comboio_partiu", &"ponte_bloqueada",
	&"estrada/V01/E04_01", &"estrada/V02/E05_01", &"estrada/V02/E04_01"]
const DEATH := 6   # ReanimadoAI.State.DEATH
## T07: de V01 a M02, só almanasianos e reanimados.
const ELENCO_SALAS := ["V01_estrada", "V02_ruinas_baixas", "V03_ponte", "V04_ruinas_elevadas",
	"M01_subida", "M02_desfiladeiro"]
const MANIFESTOS_OK := ["res://data/animations/almanasiano.json", "res://data/animations/reanimado.json"]

var _fails := 0
var _st: Node


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for m in MARCOS:
		PrologoMarcos.desmarcar(m)
	_st = root.get_node("SceneTransition")
	_st.fade_time = 0.05

	# T07: elenco.
	for sala in ELENCO_SALAS:
		var inst: Node = (load(DIR + sala + ".tscn") as PackedScene).instantiate()
		var ruins := []
		var ini := inst.get_node_or_null("Inimigos")
		if ini != null:
			for e in ini.get_children():
				var spr := e.get_node_or_null("Sprite")
				var man: String = spr.manifest_path if spr != null else ""
				if not man in MANIFESTOS_OK:
					ruins.append("%s=%s" % [e.name, man])
		_check("elenco de %s: só almanasianos e reanimados" % sala, ruins.is_empty(), str(ruins))
		inst.free()

	# S0: P04, comboio formado; a saída para V01 está fechada.
	await _carrega(P04)
	var guillaume := current_scene.get_node("Personagens/Guillaume") as CanvasItem
	_check("comboio em P04 (porta-voz visível)", guillaume.visible)
	await _anda("move_right", 300)
	_check("antes da conversa, P04 não leva a V01", current_scene.scene_file_path == P04)

	# Conversa inicial (T03).
	var conversa: Node = current_scene.get_node("Personagens/Guillaume/Conversa")
	conversa.interact(_player())
	await _frames(2)
	var texto := " ".join(conversa.lines)
	_check("porta-voz fala dos inimigos endemoniados e do destino",
		"endemoniados" in texto and "Ócrida" in texto and PrologoMarcos.tem(&"comboio_instruido"), texto)
	await _fecha_dialogo()
	_poe(_player(), Vector2(560, 704))
	await _anda("move_right", 300)
	_check("depois da conversa, P04 leva a V01", current_scene.scene_file_path == V01, current_scene.scene_file_path)

	# T04: reconhecimento parcial.
	_mata("Inimigos/E04_01")
	await _frames(10)
	_check("V01 limpa não basta (estrada ainda não limpa)", not PrologoMarcos.tem(&"estrada_limpa"))
	await _carrega(P04)
	conversa = current_scene.get_node("Personagens/Guillaume/Conversa")
	conversa.interact(_player())
	await _frames(2)
	_check("com a estrada pela metade, o comboio não parte",
		not PrologoMarcos.tem(&"comboio_partiu") and "Ainda há perigo" in " ".join(conversa.lines))
	await _fecha_dialogo()

	# V02: saída para V03 fechada.
	await _carrega(V02)
	_poe(_player(), Vector2(1180, 704))
	await _anda("move_right", 200)
	_check("V02 não leva à V03 antes do comboio", current_scene.scene_file_path == V02)

	# T05: completa o reconhecimento.
	_mata("Inimigos/E05_01")
	_mata("Inimigos/E04_01")
	await _frames(20)
	_check("todos os alvos derrotados: estrada limpa", PrologoMarcos.tem(&"estrada_limpa"))
	_check("Niketas avisa que precisa voltar", String(_player().state.get_script().get_global_name()) == "InteractState")
	await _fecha_dialogo()
	_poe(_player(), Vector2(1180, 704))
	await _anda("move_right", 200)
	_check("avançar sem voltar ao comboio não conclui a etapa",
		current_scene.scene_file_path == V02 and not PrologoMarcos.tem(&"comboio_partiu"))

	# Regra 4: inimigo obrigatório derrotado não volta.
	await _carrega(V01)
	_check("V01: inimigo derrotado não reaparece", current_scene.get_node_or_null("Inimigos/E04_01") == null)

	# T06: volta e parte; um único avanço até V03.
	await _carrega(P04)
	conversa = current_scene.get_node("Personagens/Guillaume/Conversa")
	conversa.interact(_player())
	await _frames(2)
	_check("volta ao porta-voz: comboio parte", PrologoMarcos.tem(&"comboio_partiu"))
	conversa.interact(_player())   # repetir não pode gerar outro avanço
	await _fecha_dialogo()
	var q := 0
	while q < 300 and current_scene.scene_file_path != V03:
		await physics_frame
		q += 1
	while _st.busy:
		await physics_frame
	await _frames(5)
	var m := current_scene.get_node_or_null("ChegadaComboio") as Node2D
	_check("o comboio leva Niketas à ponte (V03)", current_scene.scene_file_path == V03 and m != null
		and _player().global_position.distance_to(m.global_position) < 4.0, current_scene.scene_file_path)
	await _frames(60)
	_check("chegada do comboio dispara o bloqueio da ponte", PrologoMarcos.tem(&"ponte_bloqueada"))
	await _fecha_dialogo()

	# Depois: P04 sem o comboio; V02 → V03 aberta.
	await _carrega(P04)
	guillaume = current_scene.get_node("Personagens/Guillaume") as CanvasItem
	_check("comboio saiu de P04 (NPCs)", not guillaume.is_visible_in_tree())
	_check("comboio saiu de P04 (conversa desligada)", not current_scene.get_node("Personagens/Guillaume/Conversa").enabled)
	_check("comboio saiu de P04 (carroça)", not current_scene.get_node("Arte/Prop0_carroca").is_visible_in_tree())
	await _carrega(V02)
	_poe(_player(), Vector2(1180, 704))
	await _anda("move_right", 300)
	_check("depois da partida, V02 leva à V03", current_scene.scene_file_path == V03, current_scene.scene_file_path)

	for mm in MARCOS:
		PrologoMarcos.desmarcar(mm)
	print("COMBOIO: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


func _mata(caminho: String) -> void:
	var ini := current_scene.get_node_or_null(caminho)
	if ini == null:
		_check("inimigo %s existe" % caminho, false)
		return
	ini.call("_set_state", DEATH)


func _anda(acao: String, quadros: int) -> void:
	Input.action_press(acao)
	var q := 0
	while q < quadros and not _st.busy:
		await physics_frame
		q += 1
	Input.action_release(acao)
	while _st.busy:
		await physics_frame
	await _frames(10)


func _carrega(cena: String) -> void:
	change_scene_to_file(cena)
	await _frames(10)


func _fecha_dialogo() -> void:
	for i in 6:
		_evento("interact", true)
		await _frames(3)
		_evento("interact", false)
		await _frames(3)
	await _frames(5)


func _player() -> Node2D:
	return get_first_node_in_group(&"player") as Node2D


func _poe(p: Node2D, pos: Vector2) -> void:
	p.global_position = pos
	p.velocity = Vector2.ZERO


func _check(nome: String, ok: bool, info := "") -> void:
	if ok:
		print("PASSOU  " + nome)
	else:
		_fails += 1
		print("FALHOU  %s %s" % [nome, info])


func _evento(acao: String, pressionado: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = acao
	ev.pressed = pressionado
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
