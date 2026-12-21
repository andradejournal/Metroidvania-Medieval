extends SceneTree
## M0: mede o controlador de Niketas numa sala de teste plana.
## Mede J (distância horizontal do salto com corrida), A (altura máxima) e
## H (altura da colisão). Usa a física real, sem janela.
##
##   godot --headless --path . -s res://scripts/debug/m0_medicao_saltos.gd
##
## Os limiares de salto do documento de prólogo (0,55, 0,7 e 0,85 de J e A)
## saem no fim do relatório.

const SCENE := "res://scenes/test/m0_saltos.tscn"
const CHAO_Y := 288.0

var scene: Node
var p: CharacterBody2D


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	scene = load(SCENE).instantiate()
	root.add_child(scene)
	current_scene = scene
	p = scene.get_node("Niketas")
	await _frames(15)

	var h_corpo: float = (p.get_node("Corpo").shape as RectangleShape2D).size.y

	# A: salto parado, segurando o botão até voltar ao chão.
	_place(Vector2(200, CHAO_Y - 1))
	await _frames(10)
	var a_parado := float((await _salto_completo(false))["altura"])

	# J e A com corrida: anda e corre até estabilizar, depois pula em movimento.
	_place(Vector2(200, CHAO_Y - 1))
	await _frames(5)
	_hold("move_right")
	_hold("run")
	var t := 0
	while (p.state.id != &"RUN" or absf(p.velocity.x) < 140.0) and t < 120:
		await physics_frame
		t += 1
	var x_inicio: float = p.global_position.x
	var vx_corrida: float = absf(p.velocity.x)
	var res := await _salto_completo(true)
	_release("run")
	_release("move_right")
	await _frames(10)
	var j := float(res["dx"])
	var a := float(res["altura"])

	print("")
	print("=== M0: medidas do controlador (física real) ===")
	print("H (altura da colisão do corpo) ............ %.1f px" % h_corpo)
	print("Velocidade de corrida medida .............. %.1f px/s" % vx_corrida)
	print("A (altura máxima, salto parado) ........... %.1f px" % a_parado)
	print("A (altura máxima, salto em corrida) ....... %.1f px" % a)
	print("J (distância horizontal, salto em corrida)  %.1f px  (partida x=%.1f)" % [j, x_inicio])
	print("")
	print("=== Limiares do documento (seção 2.1) ===")
	print("Salto obrigatório iniciante:   vão ≤ %.0f px, desnível ≤ %.0f px" % [0.55 * j, 0.55 * a])
	print("Salto obrigatório intermediário: vão ≤ %.0f px, desnível ≤ %.0f px" % [0.7 * j, 0.7 * a])
	print("Salto opcional difícil:        vão ≤ %.0f px" % [0.85 * j])
	print("Corredor de passagem:          altura livre ≥ %.0f px (1,5 × H)" % [1.5 * h_corpo])
	print("Plataforma de aterrissagem:    largura ≥ %.0f px (1,5 × H)" % [1.5 * h_corpo])
	quit(0)


## Executa um salto (com ou sem corrida) e devolve dx e altura máxima.
## Segura o botão até voltar ao chão; não solta antes do ápice.
func _salto_completo(em_corrida: bool) -> Dictionary:
	var y0: float = p.global_position.y
	var x0: float = p.global_position.x
	var top: float = y0
	_press("jump")
	var t_no_ar := 0
	var x_pouso := x0
	var pousou := false
	while t_no_ar < 300:
		await physics_frame
		t_no_ar += 1
		top = minf(top, p.global_position.y)
		if t_no_ar > 2 and p.is_on_floor() and p.velocity.y >= 0.0:
			x_pouso = p.global_position.x
			pousou = true
			break
	_release("jump")
	if not pousou:
		push_warning("M0: salto não pousou em 300 quadros")
	return {"dx": x_pouso - x0, "altura": y0 - top, "em_corrida": em_corrida}


func _place(pos: Vector2) -> void:
	for a in ["move_left", "move_right", "move_up", "move_down", "run", "jump", "block"]:
		_release(a)
	p.call("respawn", pos, false)
	p.set("invulnerable_timer", 0.0)
	p.velocity = Vector2.ZERO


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


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
