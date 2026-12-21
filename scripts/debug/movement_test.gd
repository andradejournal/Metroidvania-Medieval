extends SceneTree
## Teste automático da Beta 0.1 (sem janela). Simula o controle com
## InputEventAction, como os botões de toque, e mede a física real.
##
##   godot --headless --path . -s res://scripts/debug/movement_test.gd
##
## Imprime PASSOU/FALHOU por verificação e sai com código 1 se algo falhar.

const SCENE := "res://scenes/environments/cais_jogavel.tscn"

var scene: Node
var p: CharacterBody2D
var failures := 0
var checks := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	scene = load(SCENE).instantiate()
	root.add_child(scene)
	current_scene = scene
	p = scene.get_node("Niketas")
	await _frames(10)

	await _test_idle_walk_run()
	await _test_jump()
	await _test_coyote()
	await _test_dash()
	await _test_combo()
	await _test_stairs()
	await _test_crouch_passage()
	await _test_ladder()
	await _test_ledge()
	await _test_abyss()
	await _test_rest()
	await _test_parry_and_enemy()

	print("\n%d verificações, %d falhas" % [checks, failures])
	quit(1 if failures > 0 else 0)


# --- Testes ------------------------------------------------------------------

func _test_idle_walk_run() -> void:
	_place(Vector2(80, 287))
	await _frames(20)
	_check("parado no chão em IDLE", p.state.id == &"IDLE" and absf(p.global_position.y - 288.0) < 0.1, "%s y=%.2f" % [p.state.id, p.global_position.y])
	_hold("move_right")
	await _frames(40)
	_check("andar = 70 px/s", absf(p.velocity.x - 70.0) < 0.5 and p.state.id == &"WALK", "vx=%.1f %s" % [p.velocity.x, p.state.id])
	_hold("run")
	await _frames(20)
	_check("correr = 145 px/s", absf(p.velocity.x - 145.0) < 0.5 and p.state.id == &"RUN", "vx=%.1f %s" % [p.velocity.x, p.state.id])
	_release("run")
	_release("move_right")
	var frames := 0
	while absf(p.velocity.x) > 0.0 and frames < 60:
		await physics_frame
		frames += 1
	_check("parada a 145 px/s leva ~5 quadros (1800 px/s²)", frames <= 7, "%d quadros" % frames)
	_hold("move_left")
	await _frames(2)
	_check("virar responde na hora (TURN e facing)", p.facing == -1 and p.state.id == &"TURN", "%s facing %d" % [p.state.id, p.facing])
	_release("move_left")
	await _frames(20)


func _test_jump() -> void:
	_place(Vector2(200, 287))
	await _frames(10)
	var y0: float = p.global_position.y
	_press("jump")
	await physics_frame
	_check("pulo sai no 1º quadro (JUMP_START)", p.state.id == &"JUMP_START" and p.velocity.y < -300.0, "%s vy=%.0f" % [p.state.id, p.velocity.y])
	var top := y0
	var seen := {}
	var t_up := 0
	var t_down := 0
	while true:
		await physics_frame
		seen[p.state.id] = true
		top = minf(top, p.global_position.y)
		if p.velocity.y < 0:
			t_up += 1
		else:
			t_down += 1
		if p.is_on_floor() and p.velocity.y >= 0 and t_down > 2:
			break
	_release("jump")
	var h := y0 - top
	_check("altura máxima ~54 px", h > 50.0 and h < 57.0, "%.1f px" % h)
	_check("passa por RISE, APEX, FALL e LAND", seen.has(&"JUMP_RISE") and seen.has(&"JUMP_APEX") and seen.has(&"FALL") and seen.has(&"LAND"), str(seen.keys()))
	_check("queda mais rápida que a subida", t_down < t_up, "subida %d q, descida %d q" % [t_up, t_down])
	await _frames(15)
	# Pulo curto: solta logo.
	y0 = p.global_position.y
	_press("jump")
	await _frames(2)
	_release("jump")
	top = y0
	for i in 60:
		await physics_frame
		top = minf(top, p.global_position.y)
	h = y0 - top
	_check("pulo curto (altura variável) entre 15 e 30 px", h > 15.0 and h < 30.0, "%.1f px" % h)
	# Buffer: aperta pulo pouco antes de tocar o chão.
	_press("jump")
	await _frames(1)
	_release("jump")
	while p.velocity.y < 250.0 and not p.is_on_floor():
		await physics_frame
	var landed_jump := false
	_tap("jump")
	for i in 12:
		await physics_frame
		if p.state.id == &"JUMP_START" or p.state.id == &"JUMP_RISE":
			landed_jump = true
			break
	_check("jump buffer: pulo apertado antes do chão sai ao tocar", landed_jump, p.state.id)
	await _frames(70)


func _test_coyote() -> void:
	# Degrau3: x 760..832, topo y 186. Anda para fora pela direita.
	_place(Vector2(825, 185))
	await _frames(6)
	_hold("move_right")
	var frames_off := 0
	while frames_off < 40:
		await physics_frame
		if not p.is_on_floor():
			break
		frames_off += 1
	await _frames(3)
	_tap("jump")
	await _frames(2)
	_release("move_right")
	_check("coyote time: pula 3 quadros depois de sair da borda", p.velocity.y < -200.0, "%s vy=%.0f" % [p.state.id, p.velocity.y])
	await _frames(90)


func _test_dash() -> void:
	_place(Vector2(120, 287))
	await _frames(30)
	var x0: float = p.global_position.x
	_tap("dash")
	await _frames(2)
	_check("esquiva usa corpo baixo e é invulnerável no início", p.state.id == &"DASH" and p.is_crouch_shape() and p.is_invulnerable(), p.state.id)
	await _frames(14)
	var d: float = p.global_position.x - x0
	_check("esquiva percorre ~72 px", d > 66.0 and d < 76.0, "%.1f px" % d)
	_tap("dash")
	await _frames(3)
	_check("recarga da esquiva impede repetir na hora", p.state.id != &"DASH", p.state.id)
	await _frames(40)


func _test_combo() -> void:
	var dummy := scene.get_node("Boneco")
	_place(Vector2(400, 287))
	await _frames(20)
	var before: float = dummy.get("_total")
	var seen := {}
	_tap("attack")
	for i in 70:
		await physics_frame
		seen[p.state.id] = true
		if i == 12 or i == 34:
			_tap("attack")
	var dealt: float = dummy.get("_total") - before
	_check("combo de 3 golpes passa por ATTACK_01/02/03", seen.has(&"ATTACK_01") and seen.has(&"ATTACK_02") and seen.has(&"ATTACK_03"), str(seen.keys()))
	_check("combo causa 10+12+18 = 40 no boneco (um acerto por golpe)", is_equal_approx(dealt, 40.0), "%.0f" % dealt)
	await _frames(40)
	# Golpe aéreo.
	_place(Vector2(400, 287))
	await _frames(10)
	before = dummy.get("_total")
	_press("jump")
	await _frames(8)
	_tap("attack")
	var air := false
	for i in 30:
		await physics_frame
		air = air or p.state.id == &"AIR_ATTACK"
	_release("jump")
	_check("golpe aéreo acerta o boneco", air and dummy.get("_total") - before > 0.0, "dano %.0f" % (dummy.get("_total") - before))
	await _frames(40)


func _test_stairs() -> void:
	# Escadaria de pedra: declive de ~43° de x 544 (y 288) a x 618 (y 220), topo até 662.
	for run in [false, true]:
		var tag := "correndo" if run else "andando"
		_place(Vector2(500, 287))
		await _frames(10)
		var airborne := false
		_hold("move_right")
		if run:
			_hold("run")
		for i in 300:
			await physics_frame
			if p.global_position.x > 650.0:
				break
			if p.state.id in [&"FALL", &"JUMP_RISE", &"JUMP_APEX"]:
				airborne = true
		_release("move_right")
		_release("run")
		await _frames(20)
		_check("escadaria: sobe %s até o topo (y=220)" % tag, not airborne and absf(p.global_position.y - 220.0) < 1.0 and p.is_on_floor(), "x=%.1f y=%.1f %s" % [p.global_position.x, p.global_position.y, p.state.id])
		airborne = false
		_hold("move_left")
		if run:
			_hold("run")
		for i in 300:
			await physics_frame
			if p.global_position.x < 520.0:
				break
			if p.state.id in [&"FALL", &"JUMP_RISE", &"JUMP_APEX"]:
				airborne = true
		_release("move_left")
		_release("run")
		await _frames(20)
		_check("escadaria: desce %s sem cair (y=288)" % tag, not airborne and absf(p.global_position.y - 288.0) < 1.0, "x=%.1f y=%.1f %s" % [p.global_position.x, p.global_position.y, p.state.id])


func _test_crouch_passage() -> void:
	# Teto da passagem baixa: x 1180..1290, vão de 44 px.
	_place(Vector2(1150, 287))
	await _frames(10)
	_hold("move_right")
	await _frames(60)
	_check("em pé não entra na passagem baixa", p.global_position.x < 1180.0, "x=%.1f" % p.global_position.x)
	_hold("move_down")
	await _frames(240)
	_check("agachado atravessa a passagem", p.global_position.x > 1300.0, "x=%.1f %s" % [p.global_position.x, p.state.id])
	_release("move_down")
	_release("move_right")
	await _frames(5)
	# Embaixo do teto não levanta.
	_place(Vector2(1230, 287))
	p.change_state(&"CROUCH", true)
	await _frames(10)
	_check("sob teto baixo continua agachado ao soltar ↓", p.state.id == &"CROUCH", p.state.id)
	_place(Vector2(1320, 287))
	await _frames(10)


func _test_ladder() -> void:
	_place(Vector2(1470, 287))
	await _frames(10)
	_hold("move_up")
	await _frames(150)
	_release("move_up")
	await _frames(20)
	_check("escada: sobe até a passarela (y=176)", absf(p.global_position.y - 176.0) < 1.0 and p.is_on_floor(), "y=%.1f %s" % [p.global_position.y, p.state.id])
	_hold("move_down")
	await _frames(8)
	_check("escada: ↓ no topo volta a descer", p.state.id == &"CLIMB", p.state.id)
	await _frames(150)
	_release("move_down")
	await _frames(10)
	_check("escada: chega ao chão", absf(p.global_position.y - 288.0) < 1.0, "y=%.1f %s" % [p.global_position.y, p.state.id])


func _test_ledge() -> void:
	# BlocoBorda: x 1680..1770, topo 216 (72 px: alto demais para o pulo).
	_place(Vector2(1660, 287))
	await _frames(10)
	_hold("move_right")
	await _frames(6)
	_press("jump")
	var hung := false
	for i in 60:
		await physics_frame
		if p.state.id == &"LEDGE_HANG":
			hung = true
			break
	_release("jump")
	_check("agarra a borda pulando contra o bloco", hung, "%s y=%.1f" % [p.state.id, p.global_position.y])
	for i in 60:
		await physics_frame
	_release("move_right")
	await _frames(10)
	_check("sobe a borda e fica de pé no topo (y=216)", absf(p.global_position.y - 216.0) < 1.0 and p.global_position.x > 1680.0, "x=%.1f y=%.1f %s" % [p.global_position.x, p.global_position.y, p.state.id])


func _test_abyss() -> void:
	var hp: float = p.health
	_place(Vector2(1010, 300))
	await _frames(30)
	_check("abismo: volta ao ponto seguro (x=900)", absf(p.global_position.x - 900.0) < 2.0, "x=%.1f" % p.global_position.x)
	_check("abismo: perde 15 de vida", is_equal_approx(hp - p.health, 15.0), "%.0f -> %.0f" % [hp, p.health])
	await _frames(70)


func _test_rest() -> void:
	_place(Vector2(1380, 287))
	await _frames(10)
	_tap("interact")
	await _frames(5)
	_check("oratório: ajoelha (KNEEL)", p.state.id == &"KNEEL", p.state.id)
	await _frames(60)
	_check("oratório: reza (PRAY)", p.state.id == &"PRAY", p.state.id)
	await _frames(160)
	_check("oratório: vida cheia e ponto de retorno", is_equal_approx(p.health, 100.0) and p.state.id == &"IDLE", "%.0f %s" % [p.health, p.state.id])
	# NPC
	_place(Vector2(1326, 287))
	await _frames(5)
	_tap("interact")
	await _frames(5)
	_check("NPC: conversa (INTERACT)", p.state.id == &"INTERACT", p.state.id)
	_tap("interact")
	await _frames(5)
	_tap("interact")
	await _frames(5)
	_check("NPC: fim da conversa volta a IDLE", p.state.id == &"IDLE", p.state.id)


func _test_parry_and_enemy() -> void:
	var enemy: Node = scene.get_node_or_null("Inimigos/Reanimado")
	_check("inimigo existe", enemy != null, "")
	if enemy == null:
		return
	_place(Vector2(1800, 215))
	await _frames(5)
	# Espera o inimigo entrar em ATTACK e aperta defesa perto do fim da preparação.
	var parried := false
	for i in 600:
		await physics_frame
		var st: String = enemy.call("state_name")
		if st == "ATTACK" and enemy.get("state_time") >= 0.50 and p.state.id != &"PARRY":
			_press("block")
		if st == "STAGGER":
			parried = true
			break
		if p.state.id == &"HURT":
			break
	_release("block")
	_check("parry: golpe aparado deixa o inimigo em STAGGER", parried, "inimigo %s, jogador %s" % [enemy.call("state_name"), p.state.id])
	if parried:
		_check("parry: janela de contra-ataque aberta", p.counter_timer > 0.0, "%.2f" % p.counter_timer)
	# Combos até matar.
	for round in 8:
		if not is_instance_valid(enemy) or enemy.call("state_name") == "DEATH":
			break
		var ex: float = enemy.global_position.x
		p.facing = 1 if ex > p.global_position.x else -1
		_tap("attack")
		for i in 50:
			await physics_frame
			if i == 12 or i == 32:
				_tap("attack")
	var dead: bool = not is_instance_valid(enemy) or enemy.call("state_name") == "DEATH"
	_check("inimigo morre com golpes (40 de vida)", dead, "" if dead else str(enemy.get("health")))
	# Dano no jogador: invencibilidade de debug não conta aqui.
	await _frames(90)
	_check("inimigo removido depois da morte", not is_instance_valid(enemy), "")


# --- Auxiliares ----------------------------------------------------------------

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


func _tap(action: String) -> void:
	_press(action)
	_release(action)


func _frames(n: int) -> void:
	for i in n:
		await physics_frame


func _check(name: String, ok: bool, detail: String) -> void:
	checks += 1
	if not ok:
		failures += 1
	print("%s  %s  %s" % ["PASSOU" if ok else "FALHOU", name, detail])
