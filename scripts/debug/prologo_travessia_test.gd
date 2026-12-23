extends SceneTree
## Teste da travessia do graybox do Prólogo: leva o Niketas de P01 até V04
## pelas Passage e de volta até P01.
##
##   godot --headless --path . -s res://scripts/debug/prologo_travessia_test.gd

const DIR := "res://scenes/environments/prologo/"
const ORDEM := [
	"P01_cais", "P02_armazens", "P03_praca", "P04_portao",
	"V01_estrada", "V02_ruinas_baixas", "V03_ponte", "V04_ruinas_elevadas",
]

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

	# Ida: de cada sala até a seguinte, andando para a direita.
	for i in ORDEM.size() - 1:
		_check_scene(ORDEM[i])
		await _atravessa(st, "move_right", ORDEM[i + 1])
	_check_scene(ORDEM[ORDEM.size() - 1])

	# Volta: de V04 até P01, andando para a esquerda.
	for i in range(ORDEM.size() - 1, 0, -1):
		_check_scene(ORDEM[i])
		await _atravessa(st, "move_left", ORDEM[i - 1])
	_check_scene(ORDEM[0])

	print("TRAVESSIA: %s" % ("OK" if _fails == 0 else "%d FALHA(S)" % _fails))
	quit(1 if _fails > 0 else 0)


func _player() -> CharacterBody2D:
	return get_first_node_in_group(&"player") as CharacterBody2D


## Anda na direção dada até a passagem disparar e a nova sala carregar.
func _atravessa(st: Node, action: String, destino: String) -> void:
	await _frames(5)
	# Teste rápido de transição: põe o jogador a 100 px da borda, no piso.
	var bounds: Rect2 = current_scene.get_meta(&"camera_bounds")
	var piso: float = (current_scene.get_node("EntradaOeste") as Node2D).position.y
	var p := _player()
	p.global_position = Vector2(bounds.size.x - 100.0 if action == "move_right" else 100.0, piso - 1.0)
	p.velocity = Vector2.ZERO
	await _frames(3)
	Input.action_press(action)
	var quadros := 0
	while quadros < 1800:
		await physics_frame
		quadros += 1
		if st.busy:
			break
	Input.action_release(action)
	while st.busy:
		await physics_frame
	await _frames(5)
	_check(current_scene.scene_file_path == DIR + destino + ".tscn",
			"-> %s (%d quadros)" % [destino, quadros])


func _check_scene(nome: String) -> void:
	_check(current_scene != null and current_scene.scene_file_path == DIR + nome + ".tscn",
			"estou em %s" % nome)


func _check(ok: bool, nome: String) -> void:
	if not ok:
		_fails += 1
	print("%s  %s" % ["PASSOU" if ok else "FALHOU", nome])


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
