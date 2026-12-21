extends SceneTree
## Teste da passagem entre fases:
## godot --headless --path . -s res://scripts/debug/passage_test.gd
## Leva o Niketas do cais jogável à Fase Beta 1 e de volta.

const CAIS := "res://scenes/environments/cais_jogavel.tscn"
const FASE := "res://scenes/environments/fase_beta1.tscn"

var _fails := 0


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	change_scene_to_file(CAIS)
	await _frames(10)
	var st: Node = root.get_node("SceneTransition")
	st.fade_time = 0.05

	# O Reanimado patrulha a borda leste; tirá-lo isola o teste da vida.
	current_scene.get_node("Inimigos").free()
	var p := _player()
	p.vitals.current = 37
	p.global_position = Vector2(1830, 287)
	await _walk(st, "move_right")
	_check(current_scene.scene_file_path == FASE, "cais -> fase_beta1")
	p = _player()
	_check(p.global_position.distance_to(Vector2(64, 288)) < 4.0, "chega em EntradaOeste (%s)" % p.global_position)
	_check(p.facing == 1, "olha para a direita")
	_check(p.vitals.current == 37, "vida mantida (%d)" % p.vitals.current)

	await _frames(20)
	_check(current_scene.scene_file_path == FASE, "não volta sozinho ao chegar")

	p.global_position = Vector2(40, 287)
	await _walk(st, "move_left")
	_check(current_scene.scene_file_path == CAIS, "fase_beta1 -> cais")
	p = _player()
	_check(p.global_position.distance_to(Vector2(1856, 288)) < 4.0, "chega em EntradaLeste (%s)" % p.global_position)
	_check(p.facing == -1, "olha para a esquerda")

	print("PASSAGEM: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


func _player() -> CharacterBody2D:
	return get_first_node_in_group(&"player") as CharacterBody2D


## Anda na direção até a passagem disparar, como um jogador faria.
func _walk(st: Node, action: String) -> void:
	await _frames(5)
	Input.action_press(action)
	for i in 180:
		await physics_frame
		if st.busy:
			break
	Input.action_release(action)
	_check(st.busy, "transição começou")
	await st.finished
	await _frames(3)


func _frames(n: int) -> void:
	for i in n:
		await physics_frame


func _check(ok: bool, label: String) -> void:
	print(("  ok   " if ok else "  FALHOU ") + label)
	if not ok:
		_fails += 1
