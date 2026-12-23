extends SceneTree
## Entrada das catacumbas na V03 (sob a ponte) e o rio que não dá para atravessar.
##
##   godot --headless --fixed-fps 60 --path . -s res://scripts/debug/v03_caverna_test.gd
##
## Confere: a M02 não leva mais à D01; antes do marco `ponte_bloqueada` a caverna está
## tampada (Niketas fica em pé em cima dela); quem cai no rio volta à margem de onde veio;
## com o marco, a caverna aparece e leva à D01; da D01, a subida volta à V03.

const DIR := "res://scenes/environments/prologo/"
const V03 := DIR + "V03_ponte.tscn"
const D01 := DIR + "D01_vestibulo.tscn"
const M02 := DIR + "M02_desfiladeiro.tscn"

var _fails := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	PrologoMarcos.desmarcar(&"ponte_bloqueada")
	var st: Node = root.get_node("SceneTransition")
	st.fade_time = 0.05

	# M02 sem acesso às catacumbas.
	change_scene_to_file(M02)
	await _frames(10)
	_check("M02 sem passagem para a D01", current_scene.find_child("PassagemPoco_D01", true, false) == null)

	# V03 antes do bloqueio: caverna tampada.
	change_scene_to_file(V03)
	await _frames(10)
	var acesso: Node = current_scene.get_node("Acesso_D01")
	var passagem := current_scene.get_node("PassagemPoco_D01") as Area2D
	var caverna := current_scene.get_node("Arte/Caverna") as CanvasItem
	_check("caverna fechada antes do marco", not acesso.aberto and not passagem.monitoring and not caverna.visible)
	var piso := (current_scene.get_node("EntradaOeste") as Node2D).global_position.y
	var p := _player()
	_poe(p, Vector2(576, piso - 4))
	await _frames(60)
	_check("Niketas fica em pé sobre a caverna fechada",
		current_scene.scene_file_path == V03 and p.is_on_floor() and absf(p.global_position.y - piso) < 2.0,
		"y=%.1f piso=%.1f" % [p.global_position.y, piso])

	# Rio: quem cai volta à margem do seu lado.
	_poe(p, Vector2(720, piso - 8))
	await _frames(150)
	p = _player()
	_check("caiu no rio (oeste) e voltou à margem oeste",
		current_scene.scene_file_path == V03 and p.global_position.x < 640 and p.is_on_floor(),
		"x=%.1f" % p.global_position.x)
	_poe(p, Vector2(1200, piso - 8))
	await _frames(150)
	p = _player()
	_check("caiu no rio (leste) e voltou à margem leste",
		current_scene.scene_file_path == V03 and p.global_position.x > 1280 and p.is_on_floor(),
		"x=%.1f" % p.global_position.x)
	# Andando pelo piso da margem oeste para leste: não passa do rio.
	_poe(p, Vector2(480, piso))
	Input.action_press("move_right")
	await _frames(240)
	Input.action_release("move_right")
	await _frames(150)
	p = _player()
	_check("andar pelo leito não atravessa o rio", p.global_position.x < 832, "x=%.1f" % p.global_position.x)

	# Marco: a caverna abre e leva à D01.
	PrologoMarcos.marcar(&"ponte_bloqueada")
	await _frames(3)
	_check("caverna aberta com o marco", acesso.aberto and passagem.monitoring and caverna.visible)
	p = _player()
	_poe(p, Vector2(576, piso - 4))
	await _espera_troca(st)
	_check("caverna leva à D01", current_scene.scene_file_path == D01, current_scene.scene_file_path)
	p = _player()
	var m := current_scene.get_node_or_null("EntradaPoco_V03") as Node2D
	_check("chegada na D01 pelo marcador EntradaPoco_V03",
		m != null and p.global_position.distance_to(m.global_position) < 4.0)

	# Volta: subida no alto da D01.
	var piso_d := (current_scene.get_node("EntradaOeste") as Node2D).global_position.y
	_poe(p, Vector2(320, piso_d - 192))
	var q := 0
	while q < 600 and not st.busy:
		if q % 40 == 0:
			_evento("jump", true)
		elif q % 40 == 5:
			_evento("jump", false)
		await physics_frame
		q += 1
	_evento("jump", false)
	await _espera_troca(st)
	_check("subida da D01 volta à V03", current_scene.scene_file_path == V03, current_scene.scene_file_path)
	await _frames(5)
	var a2: Node = current_scene.get_node("Acesso_D01")
	_check("na volta, a caverna continua aberta", a2.aberto)
	p = _player()
	_check("volta fora do buraco, na margem oeste", p.global_position.x < 544, "x=%.1f" % p.global_position.x)

	PrologoMarcos.desmarcar(&"ponte_bloqueada")
	print("V03 CAVERNA: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


func _player() -> CharacterBody2D:
	return get_first_node_in_group(&"player") as CharacterBody2D


func _poe(p: CharacterBody2D, pos: Vector2) -> void:
	p.global_position = pos
	p.velocity = Vector2.ZERO


func _espera_troca(st: Node) -> void:
	var q := 0
	while q < 300 and not st.busy:
		await physics_frame
		q += 1
	while st.busy:
		await physics_frame
	await _frames(5)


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
