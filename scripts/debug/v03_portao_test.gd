extends SceneTree
## Portão da ponte do Genuso (V03) e o evento de bloqueio.
##
##   godot --headless --fixed-fps 60 --path . -s res://scripts/debug/v03_portao_test.gd
##
## Confere (T08, T15, T16 da especificação v1.0): o portão começa fechado e segura o jogador
## no tabuleiro, inclusive pulando; a V04 não é alcançável; sem o comboio, o evento não dispara;
## com o comboio (`comboio_partiu`), o evento dispara uma vez, abre a caverna e o porta-voz fala;
## reentrar não repete; sem a chave o portão não abre; com ela abre, uma vez, e leva à V04;
## voltando da V04 o portão continua aberto.

const DIR := "res://scenes/environments/prologo/"
const V03 := DIR + "V03_ponte.tscn"
const V04 := DIR + "V04_ruinas_elevadas.tscn"
const MARCOS := [&"comboio_partiu", &"ponte_bloqueada", &"chave_ponte", &"portao_aberto"]

var _fails := 0
var _st: Node


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for m in MARCOS:
		PrologoMarcos.desmarcar(m)
	_st = root.get_node("SceneTransition")
	_st.fade_time = 0.05

	# 1. Antes de tudo: fechado, sem evento.
	await _carrega(V03)
	var portao: Node = current_scene.get_node("PortaoPonte")
	var leste: Area2D = current_scene.get_node("PassagemLeste")
	_check("portão começa fechado", not portao.aberto and not leste.monitoring
		and current_scene.get_node("Arte/PortaoPonte/Fechado").visible
		and not current_scene.get_node("Arte/PortaoPonte/Aberto").visible)
	_check("sem o comboio, o evento não dispara", not PrologoMarcos.tem(&"ponte_bloqueada"))
	var p: Node2D = _player()
	var deck := 576.0
	_poe(p, Vector2(1300, deck))
	Input.action_press("move_right")
	Input.action_press("run")
	for i in 240:
		if i % 30 == 0:
			_evento("jump", true)
		elif i % 30 == 8:
			_evento("jump", false)
		await physics_frame
	Input.action_release("move_right")
	Input.action_release("run")
	_evento("jump", false)
	await _frames(30)
	p = _player()
	_check("portão segura o jogador (andando e pulando)",
		current_scene.scene_file_path == V03 and p.global_position.x < 1414.0, "x=%.1f" % p.global_position.x)

	# 2. Examinar sem nada: trancado.
	portao.interact(p)
	await _frames(2)
	_check("examinar antes do bloqueio: trancado", portao.lines[0] == portao.fala_trancado and not portao.aberto)
	await _fecha_dialogo()

	# 3. Comboio chega: evento.
	PrologoMarcos.marcar(&"comboio_partiu")
	await _carrega(V03)
	await _frames(60)
	p = _player()
	_check("evento marca ponte_bloqueada", PrologoMarcos.tem(&"ponte_bloqueada"))
	_check("porta-voz fala (diálogo aberto)", String(p.state.get_script().get_global_name()) == "InteractState",
		str(p.state))
	_check("caverna abre com o bloqueio", current_scene.get_node("Acesso_D01").aberto)
	_check("portão segue fechado depois do bloqueio", not current_scene.get_node("PortaoPonte").aberto)
	await _fecha_dialogo()

	# 4. Reentrar não repete o evento.
	await _carrega(V03)
	await _frames(60)
	p = _player()
	_check("reentrar não repete o evento", String(p.state.get_script().get_global_name()) != "InteractState"
		and not current_scene.get_node("EventoPonte").disparado)

	# 5. Sem a chave: fala do bloqueio, continua fechado.
	portao = current_scene.get_node("PortaoPonte")
	portao.interact(p)
	await _frames(2)
	_check("sem a chave, o portão não abre", not portao.aberto and portao.lines[0] == portao.fala_bloqueado)
	await _fecha_dialogo()

	# 6. Com a chave: abre uma vez.
	PrologoMarcos.marcar(&"chave_ponte")
	portao.interact(p)
	await _frames(3)
	leste = current_scene.get_node("PassagemLeste")
	_check("com a chave, o portão abre", portao.aberto and PrologoMarcos.tem(&"portao_aberto") and leste.monitoring
		and not current_scene.get_node("Arte/PortaoPonte/Fechado").visible
		and current_scene.get_node("Arte/PortaoPonte/Aberto").visible)
	await _fecha_dialogo()
	_check("portão aberto não oferece interação de novo", not portao.enabled)

	# 7. Atravessa para a V04.
	p = _player()
	_poe(p, Vector2(1300, deck))
	Input.action_press("move_right")
	var q := 0
	while q < 600 and not _st.busy:
		await physics_frame
		q += 1
	Input.action_release("move_right")
	while _st.busy:
		await physics_frame
	await _frames(5)
	_check("portão aberto leva à V04", current_scene.scene_file_path == V04, current_scene.scene_file_path)

	# 8. Volta da V04: continua aberto.
	p = _player()
	_poe(p, (current_scene.get_node("EntradaOeste") as Node2D).global_position)
	Input.action_press("move_left")
	q = 0
	while q < 300 and not _st.busy:
		await physics_frame
		q += 1
	Input.action_release("move_left")
	while _st.busy:
		await physics_frame
	await _frames(10)
	_check("voltando da V04, o portão continua aberto",
		current_scene.scene_file_path == V03 and current_scene.get_node("PortaoPonte").aberto)

	for m in MARCOS:
		PrologoMarcos.desmarcar(m)
	print("V03 PORTÃO: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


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
