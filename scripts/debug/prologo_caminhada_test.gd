extends SceneTree
## Caminhada completa do graybox do Prólogo: um "robô" anda cada sala de ponta
## a ponta, correndo e pulando quando trava num obstáculo, de P01 a V04 e de
## volta. Falha se uma sala não for atravessada dentro do limite de quadros.
##
##   godot --headless --fixed-fps 60 --path . -s res://scripts/debug/prologo_caminhada_test.gd
##
## `--fixed-fps` tira a espera em tempo real, e o teste roda em segundos.

const DIR := "res://scenes/environments/prologo/"
const ORDEM := [
	"P01_cais", "P02_armazens", "P03_praca", "P04_portao",
	"V01_estrada", "V02_ruinas_baixas", "V03_ponte", "V04_ruinas_elevadas",
	"M01_subida", "M02_desfiladeiro", "H01_entrada_rural", "H02_praca_povoado",
	"H03_casas_saida", "O01_portao_urbano", "O02_patio", "O03_santa_sofia",
]
const LIMITE := 3000  # quadros por sala (50 s)
## Salas em que a rota principal sobe degraus (a ponte da V03): o robô pula quando
## há um degrau ao alcance à frente. Nas outras ele só pula quando trava.
const SOBE := ["V03_ponte"]

var _fails := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	change_scene_to_file(DIR + ORDEM[0] + ".tscn")
	await _frames(10)
	var st: Node = root.get_node("SceneTransition")
	st.fade_time = 0.05
	# A rota atravessa P04 → V01, V02 → V03 e V03 → V04: o Prólogo já vem adiantado (comboio
	# partido, ponte bloqueada e portão aberto). Os fluxos têm testes próprios
	# (comboio_test.gd, v03_portao_test.gd).
	for m in [&"comboio_instruido", &"estrada_limpa", &"comboio_partiu", &"ponte_bloqueada", &"portao_aberto"]:
		PrologoMarcos.marcar(m)

	for i in ORDEM.size() - 1:
		await _anda(st, "move_right", ORDEM[i], ORDEM[i + 1])
	# A última sala não tem saída a leste: anda até a parede e volta.
	await _anda(st, "move_left", ORDEM[ORDEM.size() - 1], ORDEM[ORDEM.size() - 2])
	for i in range(ORDEM.size() - 2, 0, -1):
		await _anda(st, "move_left", ORDEM[i], ORDEM[i - 1])

	print("CAMINHADA: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


func _player() -> CharacterBody2D:
	return get_first_node_in_group(&"player") as CharacterBody2D


## Anda a sala atual na direção dada, pulando quando trava, até a passagem.
func _anda(st: Node, acao: String, sala: String, destino: String) -> void:
	await _frames(5)
	var p := _player()
	# Começa na entrada do lado de onde se chega (como o jogador faria).
	var marcador := "EntradaOeste" if acao == "move_right" else "EntradaLeste"
	p.global_position = (current_scene.get_node(marcador) as Node2D).global_position
	p.velocity = Vector2.ZERO
	await _frames(5)
	Input.action_press(acao)
	Input.action_press("run")
	var quadros := 0
	var parado := 0
	var x_ant := p.global_position.x
	var sobe := SOBE.has(sala)
	var segura := 0
	var dir := 1 if acao == "move_right" else -1
	while quadros < LIMITE and not st.busy:
		await physics_frame
		quadros += 1
		p = _player()
		# Travado: sem avançar por alguns quadros, pula (solta e aperta o botão).
		if absf(p.global_position.x - x_ant) < 0.3:
			parado += 1
		else:
			parado = 0
		x_ant = p.global_position.x
		if sobe and segura > 0:
			segura -= 1
			if segura == 0:
				_evento("jump", false)
		elif sobe and p.is_on_floor() and _degrau_a_frente(p, dir):
			_evento("jump", true)
			segura = 22
		elif parado > 4 and p.is_on_floor():
			_evento("jump", true)
		elif parado == 0 or not p.is_on_floor():
			if parado == 0:
				_evento("jump", false)
	Input.action_release(acao)
	Input.action_release("run")
	_evento("jump", false)
	var passou: bool = st.busy
	while st.busy:
		await physics_frame
	await _frames(5)
	var ok: bool = passou and current_scene.scene_file_path == DIR + destino + ".tscn"
	if not ok:
		_fails += 1
	print("%s  %s -> %s (%d quadros)%s" % [
		"PASSOU" if ok else "FALHOU", sala, destino, quadros,
		"" if ok else "  [parou em x=%.0f]" % _player().global_position.x])


## Há uma peça cujo topo está de 4 a 36 px acima dos pés, logo à frente?
func _degrau_a_frente(p: CharacterBody2D, dir: int) -> bool:
	var x0 := minf(p.global_position.x, p.global_position.x + dir * 14.0)
	var x1 := maxf(p.global_position.x, p.global_position.x + dir * 14.0)
	for corpo in current_scene.get_children():
		if not (corpo is StaticBody2D):
			continue
		var forma := corpo.get_node_or_null("Forma") as CollisionShape2D
		if forma == null or not (forma.shape is RectangleShape2D):
			continue
		var tam: Vector2 = (forma.shape as RectangleShape2D).size
		var r := Rect2((corpo as Node2D).global_position - tam / 2.0, tam)
		var subida := p.global_position.y - r.position.y
		if subida > 4.0 and subida <= 36.0 and r.position.x < x1 and r.end.x > x0:
			return true
	return false


## Pulo como evento (o jogador lê o evento, não só o estado da ação).
func _evento(acao: String, pressionado: bool) -> void:
	var ev := InputEventAction.new()
	ev.action = acao
	ev.pressed = pressionado
	Input.parse_input_event(ev)
	Input.flush_buffered_events()


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
