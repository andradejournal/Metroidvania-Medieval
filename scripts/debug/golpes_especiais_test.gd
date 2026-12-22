extends SceneTree
## Teste dos golpes especiais: execução, golpe de peso, corte para cima e
## queda sagrada. Sem janela.
##
##   godot --headless --path . -s res://scripts/debug/golpes_especiais_test.gd

const SCENE := "res://scenes/environments/cais_jogavel.tscn"
const REANIMADO := "res://scenes/enemies/reanimado_ia.tscn"
# Índices do enum ReanimadoAI.State (sem referenciar a classe: os autoloads
# ainda não existem quando este script compila).
const ST_STAGGER := 5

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
	p.set("debug_invincible", true)
	for e in get_nodes_in_group(&"enemy"):
		e.queue_free()
	await _frames(10)

	await _test_up_attack()
	await _test_heavy_breaks_guard()
	await _test_charge_cancel()
	await _test_execution()
	await _test_plunge()

	print("\n%d verificações, %d falhas" % [checks, failures])
	quit(1 if failures > 0 else 0)


func _spawn_enemy(at: Vector2) -> Node2D:
	var e: Node2D = load(REANIMADO).instantiate()
	e.set("patrol_left", at.x - 1.0)
	e.set("patrol_right", at.x + 1.0)
	scene.add_child(e)
	e.global_position = at
	return e


func _place(pos: Vector2) -> void:
	for a in ["move_left", "move_right", "move_up", "move_down", "run", "jump", "block", "heavy"]:
		_release(a)
	p.call("respawn", pos, false)
	p.set("invulnerable_timer", 0.0)
	p.velocity = Vector2.ZERO
	p.set("facing", 1)


func _freeze_ai(e: Node2D) -> void:
	# Mantém a IA parada para medir só o golpe do jogador.
	e.set("sight_range", 0.0)


# --- Testes ------------------------------------------------------------------

func _test_up_attack() -> void:
	_place(Vector2(200, 287))
	await _frames(10)
	_hold("move_up")
	_tap("attack")
	await _frames(3)
	_check("corte de arrombar: UP_ATTACK com cima + ataque", p.state.id == &"UP_ATTACK", str(p.state.id))
	_release("move_up")
	await _frames(40)
	_check("corte de arrombar: volta ao normal", p.state.id == &"IDLE", str(p.state.id))


func _test_heavy_breaks_guard() -> void:
	_place(Vector2(200, 287))
	var e := _spawn_enemy(Vector2(236, 288))
	_freeze_ai(e)
	await _frames(10)
	_hold("heavy")
	await _frames(5)
	_check("golpe de peso: CHARGE ao segurar", p.state.id == &"CHARGE", str(p.state.id))
	await _frames(40)
	_release("heavy")
	await _frames(2)
	_check("golpe de peso: soltar com carga cheia dispara HEAVY_ATTACK", p.state.id == &"HEAVY_ATTACK", str(p.state.id))
	var staggered := false
	for i in 50:
		await physics_frame
		if e.call("state_name") == "STAGGER":
			staggered = true
			break
	_check("golpe de peso: quebra a guarda (STAGGER)", staggered, e.call("state_name"))
	_check("golpe de peso: dano aplicado", e.get("health") < e.get("max_health"), str(e.get("health")))
	e.queue_free()
	await _frames(5)


func _test_charge_cancel() -> void:
	_place(Vector2(200, 287))
	await _frames(10)
	_hold("heavy")
	await _frames(10)
	_release("heavy")
	await _frames(4)
	_check("golpe de peso: soltar cedo cancela sem golpe", p.state.id != &"HEAVY_ATTACK" and p.state.id != &"CHARGE", str(p.state.id))


func _test_execution() -> void:
	_place(Vector2(200, 287))
	var e := _spawn_enemy(Vector2(232, 288))
	_freeze_ai(e)
	await _frames(10)
	_check("execução: sem desequilíbrio não há alvo", p.call("find_execution_target") == null, "")
	e.call("_set_state", ST_STAGGER)
	await _frames(2)
	_check("execução: inimigo em STAGGER vira alvo", _target_body() == e, "")
	p.set("health", 50.0)
	_tap("attack")
	await _frames(3)
	_check("execução: ataque entra em EXECUTE", p.state.id == &"EXECUTE", str(p.state.id))
	_check("execução: inimigo preso (EXECUTED)", e.call("state_name") == "EXECUTED", e.call("state_name"))
	await _frames(40)
	_check("execução: inimigo morre", e.call("state_name") == "DEATH", e.call("state_name"))
	_check("execução: cura o jogador", p.get("health") > 50.0, "%.0f" % p.get("health"))
	await _frames(60)
	_check("execução: jogador volta ao normal", p.state.id == &"IDLE", str(p.state.id))


func _test_plunge() -> void:
	_place(Vector2(200, 287))
	var e := _spawn_enemy(Vector2(200, 288))
	_freeze_ai(e)
	e.get("hurtbox").set_deferred(&"monitorable", true)
	await _frames(5)
	# Plunge sem inimigo: toca o chão.
	_place(Vector2(400, 200))
	await _frames(2)
	_hold("move_down")
	_tap("attack")
	await _frames(3)
	_check("queda sagrada: baixo + ataque no ar entra em PLUNGE", p.state.id == &"PLUNGE", str(p.state.id))
	var landed := false
	for i in 90:
		await physics_frame
		if p.is_on_floor():
			landed = true
			break
	_release("move_down")
	_check("queda sagrada: termina no chão", landed, str(p.state.id))
	await _frames(30)
	# Plunge sobre inimigo: quica.
	_place(Vector2(200, 180))
	await _frames(2)
	_hold("move_down")
	_tap("attack")
	var bounced := false
	for i in 90:
		await physics_frame
		if p.velocity.y < 0.0 and p.state.id != &"PLUNGE":
			bounced = true
			break
	_release("move_down")
	_check("queda sagrada: acertar inimigo quica o jogador", bounced, "%s vy=%.0f" % [p.state.id, p.velocity.y])
	_check("queda sagrada: golpe aéreo liberado após o quique", not p.get("air_attack_used"), "")


# --- Auxiliares ----------------------------------------------------------------

func _target_body() -> Node2D:
	var t: Node = p.call("find_execution_target")
	return t.call("body") if t != null else null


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
