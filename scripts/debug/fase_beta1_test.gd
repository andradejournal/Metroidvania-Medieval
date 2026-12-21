extends SceneTree
## Teste automático da Fase Beta 1 (sem janela): chave, portão, abismo,
## oratório, consumível e contagem de inimigos. Simula o controle com
## InputEventAction, igual ao teste de movimento.
##
##   godot --headless --path . -s res://scripts/debug/fase_beta1_test.gd
##
## Imprime PASSOU/FALHOU por verificação e sai com código 1 se algo falhar.

const SCENE := "res://scenes/environments/fase_beta1.tscn"
const RAMO := "res://data/items/ramo_arruda.tres"
const CHAVE := "res://data/items/chave_poterna.tres"

var scene: Node
var p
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

	await _test_montagem()
	await _test_rota_cisterna()
	await _test_portao_trancado()
	await _test_chave()
	await _test_portao_abre()
	await _test_abismo()
	await _test_oratorio()
	await _test_consumivel()

	print("\n%d verificações, %d falhas" % [checks, failures])
	quit(1 if failures > 0 else 0)


func _test_montagem() -> void:
	var inimigos := scene.get_node("Inimigos").get_child_count()
	_check("fase carrega com 10 inimigos", inimigos == 10, str(inimigos))
	var inv := p.get_node_or_null("Inventory") as Inventory
	_check("Niketas tem inventário", inv != null and inv.items().is_empty(), "")
	var gate = scene.get_node("PortaoPoterna")
	_check("portão começa fechado", gate != null and not gate.opened, "")
	_check("3 oratórios com área de descanso",
		scene.get_node("Oratorios").get_child_count() == 3, "")


func _test_rota_cisterna() -> void:
	# H -> escada -> C1 -> passagem baixa (C2) -> C3 -> poço de volta à superfície.
	p.set("debug_invincible", true)
	_place(Vector2(2475, 287))
	await _frames(10)
	_hold("move_down")
	await _frames(150)
	_release("move_down")
	await _frames(10)
	_check("escada desce até a cisterna (C1)", p.global_position.y > 600.0, "y=%.1f" % p.global_position.y)
	# Passagem baixa (C2, teto de 110 px): agachado, anda pelo corredor.
	_place(Vector2(1800, 640))
	await _frames(10)
	_hold("move_down")
	_hold("move_left")
	await _frames(500)
	_release("move_left")
	_release("move_down")
	await _frames(10)
	_check("passagem baixa atravessada agachado (C2)", p.global_position.x < 1600.0 and p.is_crouch_shape(), "x=%.1f" % p.global_position.x)
	_place(Vector2(1030, 640))
	await _frames(10)
	_hold("move_up")
	await _frames(720)
	_release("move_up")
	await _frames(20)
	_check("poço leva de volta à superfície", p.global_position.y < 300.0, "y=%.1f" % p.global_position.y)
	p.set("debug_invincible", false)


func _test_portao_trancado() -> void:
	# Sem a chave, o jogador encosta no portão e não passa.
	var gate = scene.get_node("PortaoPoterna")
	p.set("debug_invincible", true)
	_place(Vector2(3120, -72))
	await _frames(10)
	_hold("move_right")
	await _frames(120)
	_release("move_right")
	_check("sem chave: o portão continua fechado", not gate.opened and p.global_position.x < 3190.0,
		"x=%.1f" % p.global_position.x)


func _test_chave() -> void:
	var inv := p.get_node("Inventory") as Inventory
	var chave := load(CHAVE) as ItemData
	_place(Vector2(704, 640))
	await _frames(30)
	_check("chave pega ao passar pelo altar", inv.has(chave.id), "")


func _test_portao_abre() -> void:
	var gate = scene.get_node("PortaoPoterna")
	_place(Vector2(3120, -72))
	await _frames(10)
	_hold("move_right")
	await _frames(120)
	_release("move_right")
	_check("com a chave: portão abre", gate.opened, "")
	_check("passa do portão para a arena", p.global_position.x > 3210.0, "x=%.1f" % p.global_position.x)
	p.set("debug_invincible", false)


func _test_abismo() -> void:
	var hp: float = p.health
	_place(Vector2(1520, 200))
	await _frames(60)
	_check("abismo: volta ao marco antes do vão (x=1340)",
		absf(p.global_position.x - 1340.0) < 2.0, "x=%.1f" % p.global_position.x)
	_check("abismo: perde 15 de vida", is_equal_approx(hp - p.health, 15.0), "%.0f -> %.0f" % [hp, p.health])
	await _frames(70)


func _test_oratorio() -> void:
	_place(Vector2(2350, 288))
	await _frames(10)
	_tap("interact")
	await _frames(240)
	_check("oratório: vira o ponto de retorno", absf(p.checkpoint.x - 2350.0) < 40.0, "%s" % p.checkpoint)


func _test_consumivel() -> void:
	var inv := p.get_node("Inventory") as Inventory
	var ramo := load(RAMO) as ItemData
	inv.add(ramo, 1)
	p.health = 50.0
	var before := inv.count(ramo.id)
	var fase = scene
	var usou: bool = fase.use_consumable()
	_check("consumível: H cura e gasta um ramo", usou and inv.count(ramo.id) == before - 1 and is_equal_approx(p.health, 50.0 + ramo.heal_amount),
		"vida=%.0f ramos %d -> %d" % [p.health, before, inv.count(ramo.id)])
	p.health = p.config.max_health
	var nao: bool = fase.use_consumable()
	_check("vida cheia: não gasta", not nao and inv.count(ramo.id) == before - 1, "")


# --- Auxiliares (iguais ao teste de movimento) -------------------------------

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
