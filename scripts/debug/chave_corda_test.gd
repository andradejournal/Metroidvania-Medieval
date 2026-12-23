extends SceneTree
## Chave do Vardan e corda D08 → D01 (especificação v1.0, T12–T14, T16, T18).
##
##   godot --headless --fixed-fps 60 --path . -s res://scripts/debug/chave_corda_test.gd
##
## A luta em si tem teste próprio (d08_arena_test.gd); aqui a vitória vem de BossArena._on_defeated.

const DIR := "res://scenes/environments/prologo/"
const D08 := DIR + "D08_arena.tscn"
const D07 := DIR + "D07_camara_ritual.tscn"
const D01 := DIR + "D01_vestibulo.tscn"
const V03 := DIR + "V03_ponte.tscn"
const BOSS := &"prologo/D08/B01"
const MARCOS := [&"chave_ponte", &"portao_aberto", &"ponte_bloqueada"]

var _fails := 0
var _st: Node


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var metsys: Node = root.get_node("MetSys")
	if metsys.save_data == null:
		metsys.set_save_data()
	metsys.save_data.stored_objects.erase(BOSS)
	for m in MARCOS:
		PrologoMarcos.desmarcar(m)
	_st = root.get_node("SceneTransition")
	_st.fade_time = 0.05

	# T12: antes da vitória, sem chave e sem corda.
	await _carrega(D08)
	var chave: Node = current_scene.get_node("ChaveDaPonte")
	var corda: Area2D = current_scene.get_node("Corda")
	var subida: Area2D = current_scene.get_node("PassagemPoco_D01")
	_check("antes da vitória: chave não existe", not chave.disponivel and not chave.visible)
	_check("antes da vitória: corda não existe", not corda.visible and not corda.monitorable and not subida.monitoring)

	# T13: vitória → exatamente uma chave, no chão; corda aparece.
	current_scene.get_node("Arena_B01").call("_on_defeated")
	await _frames(40)
	_check("vitória: a chave cai e fica disponível", chave.disponivel and chave.visible)
	var n := 0
	for c in current_scene.get_children():
		if c.get_script() == chave.get_script():
			n += 1
	_check("vitória: exatamente uma chave", n == 1, str(n))
	_check("vitória: corda aparece", corda.visible and corda.monitorable and subida.monitoring)
	_check("derrotar o chefe não é pegar a chave", not PrologoMarcos.tem(&"chave_ponte"))

	# T18: sai sem a chave e volta pelo caminho normal: a chave continua lá.
	await _carrega(D07)
	await _carrega(D08)
	chave = current_scene.get_node_or_null("ChaveDaPonte")
	_check("voltando sem a chave: ela continua na arena", chave != null and chave.disponivel and chave.visible)
	_check("voltando: o chefe não reaparece", current_scene.get_node_or_null("Inimigos/B01_01") == null
		or current_scene.get_node("Inimigos/B01_01").is_queued_for_deletion())

	# Pegar.
	var p := _player()
	_poe(p, chave.global_position)
	await _frames(20)
	_check("pegar a chave marca chave_ponte", PrologoMarcos.tem(&"chave_ponte"))
	_check("Niketas fala da chave", String(_player().state.get_script().get_global_name()) == "InteractState")
	await _fecha_dialogo()
	await _carrega(D08)
	_check("a chave pega não volta", current_scene.get_node_or_null("ChaveDaPonte") == null)

	# T14: a corda leva D08 → D01; a D01 não tem caminho de volta pela corda.
	p = _player()
	_poe(p, Vector2(1152, 512))
	await _frames(5)
	Input.action_press("move_up")
	var q := 0
	while q < 600 and not _st.busy:
		await physics_frame
		q += 1
	Input.action_release("move_up")
	while _st.busy:
		await physics_frame
	await _frames(10)
	_check("a corda leva à D01", current_scene.scene_file_path == D01, "%s (%d quadros)" % [current_scene.scene_file_path, q])
	var m := current_scene.get_node_or_null("EntradaPoco_D08") as Node2D
	_check("chegada da corda num ponto seguro da D01", m != null and _player().is_on_floor()
		and _player().global_position.distance_to(m.global_position) < 4.0)
	_check("a D01 não leva à arena pela corda", current_scene.get_node_or_null("PassagemPoco_D08") == null)

	# T16: com a chave, o portão da V03 abre.
	PrologoMarcos.marcar(&"ponte_bloqueada")
	await _carrega(V03)
	var portao: Node = current_scene.get_node("PortaoPonte")
	portao.interact(_player())
	await _frames(3)
	_check("com a chave da arena, o portão da ponte abre", portao.aberto and PrologoMarcos.tem(&"portao_aberto"))
	await _fecha_dialogo()

	metsys.save_data.stored_objects.erase(BOSS)
	for mm in MARCOS:
		PrologoMarcos.desmarcar(mm)
	print("CHAVE E CORDA: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


func _carrega(cena: String) -> void:
	change_scene_to_file(cena)
	await _frames(12)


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
