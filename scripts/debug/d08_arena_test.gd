extends SceneTree
## Teste do Vardan na D08 (Arena do Prólogo), sem janela.
##
##   godot --headless --path . -s res://scripts/debug/d08_arena_test.gd
##
## Confere: o chefe está lá; o atalho para a D01 começa fechado; ao acordar, a
## volta para a D07 fecha; a morte do jogador reabre; a vitória abre tudo e fica
## guardada (ao recarregar a sala, o chefe não está mais).

const SCENE := "res://scenes/environments/prologo/D08_arena.tscn"

var scene: Node
var p
var v
var arena
var failures := 0
var checks := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	await _load()
	_check("chefe na D08 é o Vardan", v != null and v.get_script().get_global_name() == &"VardanAI",
		str(v.get_script().get_global_name()) if v else "nenhum")
	_check("Vardan com os pés no chão", v.is_on_floor(), str(v.global_position))
	var volta = scene.get_node("PassagemPoco_D07")
	var atalho = scene.get_node("PassagemPoco_D01")
	_check("atalho para a D01 fechado antes da vitória", not atalho.monitoring, "")
	_check("volta para a D07 aberta antes da luta", volta.monitoring, "")

	p.set("debug_invincible", true)
	_place(Vector2(v.global_position.x - 140, v.global_position.y - 1))
	await _frames(6)
	_check("Vardan acorda", v.state != _st("DORMANT"), v.state_name())
	_check("volta para a D07 fecha na luta", not volta.monitoring and arena._grades.has(volta), "")
	_check("barra do chefe aparece", arena._barra.visible, "")

	_place(Vector2(400, v.global_position.y - 1))   # longe, para ele não acordar de novo
	v.reset_fight()   # o mesmo que a morte do jogador faz
	await _frames(3)
	_check("recomeço reabre a volta", volta.monitoring and not arena._grades.has(volta), "")
	_check("atalho continua fechado", not atalho.monitoring, "")

	_place(Vector2(v.global_position.x - 140, v.global_position.y - 1))
	await _frames(6)
	for i in 50:   # pelas costas: o escudo da fase 1 não defende
		if v.vitals.current <= 0:
			break
		v._set_state(_st("MARCH"))
		_hit_from(-v.facing, 30.0)
	await _frames(3)
	_check("vitória abre o atalho", atalho.monitoring and not arena._grades.has(atalho), "")
	_check("vitória abre a volta", volta.monitoring, "")
	_check("vitória guardada no MetSys", root.get_node("MetSys").is_object_id_stored(arena.object_id), str(arena.object_id))

	scene.queue_free()
	await _frames(2)
	await _load()
	_check("ao voltar, o Vardan não está mais", v == null or not is_instance_valid(v) or v.is_queued_for_deletion(), "")
	_check("ao voltar, o atalho está aberto", scene.get_node("PassagemPoco_D01").monitoring, "")

	print("\n%d verificações, %d falhas" % [checks, failures])
	quit(1 if failures > 0 else 0)


func _load() -> void:
	scene = load(SCENE).instantiate()
	root.add_child(scene)
	current_scene = scene
	p = scene.get_node("Niketas")
	v = scene.get_node_or_null("Inimigos/B01_01")
	arena = scene.get_node("Arena_B01")
	await _frames(10)


func _hit_from(side: int, damage: float) -> int:
	var h := HitInfo.new()
	h.damage = damage
	h.knockback = Vector2(120, -40)
	h.source_position = v.global_position + Vector2(side * 30, 0)
	h.contact_point = v.global_position + Vector2(side * 10, -40)
	return v.hurtbox.receive(h)


func _st(name: String) -> int:
	return v.get_script().get_script_constant_map()["State"][name]


func _place(pos: Vector2) -> void:
	p.global_position = pos
	p.velocity = Vector2.ZERO


func _frames(n: int) -> void:
	for i in n:
		await physics_frame


func _check(name: String, ok: bool, detail: String) -> void:
	checks += 1
	if not ok:
		failures += 1
	print("%s  %s  %s" % ["PASSOU" if ok else "FALHOU", name, detail])
