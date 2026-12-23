extends SceneTree
## Teste automático do boss Vardan na arena de teste (sem janela).
##
##   godot --headless --path . -s res://scripts/debug/vardan_test.gd
##
## Imprime PASSOU/FALHOU por verificação e sai com código 1 se algo falhar.

const SCENE := "res://scenes/test/arena_vardan.tscn"

var scene: Node
var p
var v
var failures := 0
var checks := 0
var _woke := 0
var _phase_signal := 0
var _defeated := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	scene = load(SCENE).instantiate()
	root.add_child(scene)
	current_scene = scene
	p = scene.get_node("Niketas")
	v = scene.get_node("Vardan")
	v.awakened.connect(func() -> void: _woke += 1)
	v.phase_changed.connect(func(_ph: int) -> void: _phase_signal += 1)
	v.defeated.connect(func() -> void: _defeated += 1)
	await _frames(10)

	await _test_dormente()
	await _test_golpe_do_jogador_defendido()
	await _test_escudo()
	await _test_golpe_do_vardan()
	await _test_parry()
	await _test_fase_2()
	await _test_morte()
	await _test_recomeco()

	print("\n%d verificações, %d falhas" % [checks, failures])
	quit(1 if failures > 0 else 0)


func _test_dormente() -> void:
	_check("Vardan começa parado (DORMANT)", v.state == _st("DORMANT"), v.state_name())
	_check("vida cheia", v.vitals.current == v.max_health, str(v.vitals.current))
	_check("pés no chão", v.is_on_floor(), str(v.global_position))
	_place(Vector2(v.global_position.x - 150, 287))
	await _frames(4)
	_check("acorda quando Niketas chega perto", v.state == _st("MARCH") and _woke == 1, v.state_name())
	_check("vira para o jogador", v.facing == -1, str(v.facing))


## Golpe real do jogador, pela frente: o escudo defende.
func _test_golpe_do_jogador_defendido() -> void:
	p.set("debug_invincible", true)
	# Sem alcance de golpe, para o Vardan ficar de escudo erguido.
	var reach = v.attack_range
	v.attack_range = 0.0
	_place(Vector2(v.global_position.x - 34, 287))
	p.facing = 1
	var hp = v.vitals.current
	await _frames(2)
	_tap("attack")
	var blocked := false
	for i in 40:
		await physics_frame
		if v.state == _st("BLOCK"):
			blocked = true
			break
	_check("golpe leve pela frente é defendido (BLOCK)", blocked, v.state_name())
	_check("escudo não deixa passar dano", v.vitals.current == hp, "%d -> %d" % [hp, v.vitals.current])
	await _frames(40)
	v.attack_range = reach


func _test_escudo() -> void:
	_place(Vector2(v.global_position.x - 60, 287))
	await _frames(2)
	v.facing = -1
	v._set_state(_st("MARCH"))
	var hp = v.vitals.current
	var r = _hit_from(v.facing, 12.0, false)
	_check("muralha de ferro: frente bloqueia", r == HitInfo.Result.BLOCKED and v.vitals.current == hp, _res(r))
	v._set_state(_st("MARCH"))
	var vx_before = v.velocity.x
	r = _hit_from(-v.facing, 12.0, false)
	_check("golpe leve por trás passa", r == HitInfo.Result.HIT and v.vitals.current == hp - 12, str(v.vitals.current))
	_check("marcha fúnebre: golpe leve não interrompe",
		v.state == _st("MARCH") and is_equal_approx(v.velocity.x, vx_before), v.state_name())
	r = _hit_from(v.facing, 28.0, true)
	_check("golpe de peso quebra a guarda (STAGGER)",
		r == HitInfo.Result.HIT and v.state == _st("STAGGER"), v.state_name())
	v._set_state(_st("ATTACK"))
	v._windup = 10.0
	hp = v.vitals.current
	r = _hit_from(v.facing, 12.0, false)
	_check("durante o golpe o escudo sai da frente", r == HitInfo.Result.HIT and v.vitals.current < hp,
		_res(r))
	_check("e o golpe continua (sem interrupção)", v.state == _st("ATTACK"), v.state_name())
	v._set_state(_st("MARCH"))


func _test_golpe_do_vardan() -> void:
	p.set("debug_invincible", false)
	p.respawn(Vector2(v.global_position.x - 40, 287), true)
	p.invulnerable_timer = 0.0
	v.facing = -1
	v._set_state(_st("MARCH"))
	var hp = p.health
	var attacked := false
	var hit_player := false
	for i in 150:
		await physics_frame
		if v.state == _st("ATTACK"):
			attacked = true
		if p.health < hp:
			hit_player = true
			break
	_check("ataca quando o jogador está ao alcance", attacked, v.state_name())
	_check("golpe pesado acerta o Niketas", hit_player, "%.0f -> %.0f" % [hp, p.health])
	_check("dano do golpe pesado", hp - p.health >= v.attack_damage - 8.0, str(hp - p.health))
	await _frames(60)


func _test_parry() -> void:
	v._set_state(_st("ATTACK"))
	v.hitbox.landed.emit(HitInfo.Result.PARRIED, null, HitInfo.new())
	_check("parry deixa o Vardan desequilibrado", v.state == _st("STAGGER"), v.state_name())
	await _frames(int(v.stagger_time * 60) + 5)
	_check("depois do desequilíbrio volta a marchar", v.state == _st("MARCH"), v.state_name())


func _test_fase_2() -> void:
	p.set("debug_invincible", true)
	var limit: int = int(v.max_health * v.phase2_threshold)
	while v.vitals.current - 20 > limit:
		v._set_state(_st("MARCH"))
		_hit_from(-v.facing, 20.0, false)
	v._set_state(_st("MARCH"))
	_hit_from(-v.facing, 20.0, false)
	_check("na metade da vida entra na transição", v.state == _st("TRANSITION") and v.phase == 2,
		"%s fase %d vida %d" % [v.state_name(), v.phase, v.vitals.current])
	_check("sinal de troca de fase", _phase_signal == 1, str(_phase_signal))
	_check("anima o abandono do escudo", v.sprite.current == &"phase_transition", String(v.sprite.current))
	var hp = v.vitals.current
	var r = _hit_from(-v.facing, 20.0, false)
	_check("invulnerável durante a transição", r == HitInfo.Result.IGNORED and v.vitals.current == hp, _res(r))
	await _frames(int(v.transition_time * 60) + 5)
	_check("fase 2 usa as animações sem escudo", String(v.sprite.current).ends_with("_phase2"),
		String(v.sprite.current))
	v._set_state(_st("MARCH"))
	r = _hit_from(v.facing, 12.0, false)
	_check("sem escudo: golpe pela frente acerta", r == HitInfo.Result.HIT, _res(r))


func _test_morte() -> void:
	while v.vitals.current > 0:
		v._set_state(_st("MARCH"))
		_hit_from(v.facing, 30.0, false)
	_check("morre com a vida a zero", v.state == _st("DEATH"), v.state_name())
	_check("sinal defeated", _defeated == 1, str(_defeated))
	_check("golpe depois da morte é ignorado", _hit_from(1, 10.0, false) == HitInfo.Result.IGNORED, "")
	await _frames(90)
	_check("o corpo fica na arena", is_instance_valid(v) and v.sprite.current == &"death", "")


func _test_recomeco() -> void:
	_place(Vector2(60, 287))
	v.reset_fight()
	await _frames(2)
	_check("recomeço: fase 1, vida cheia, dormente",
		v.phase == 1 and v.vitals.current == v.max_health and v.state == _st("DORMANT"),
		"fase %d vida %d %s" % [v.phase, v.vitals.current, v.state_name()])


## Golpe sintético vindo do lado `side` (-1 esquerda, 1 direita) do Vardan.
func _hit_from(side: int, damage: float, heavy: bool) -> int:
	var h := HitInfo.new()
	h.damage = damage
	h.knockback = Vector2(120, -40)
	h.guard_break = heavy
	h.source_position = v.global_position + Vector2(side * 30, 0)
	h.contact_point = v.global_position + Vector2(side * 10, -40)
	return v.hurtbox.receive(h)


## Estado do Vardan pelo nome (o teste não cita a classe: o Player depende de autoloads).
func _st(name: String) -> int:
	return v.get_script().get_script_constant_map()["State"][name]


func _res(r: int) -> String:
	return HitInfo.Result.keys()[r]


func _place(pos: Vector2) -> void:
	p.global_position = pos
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
