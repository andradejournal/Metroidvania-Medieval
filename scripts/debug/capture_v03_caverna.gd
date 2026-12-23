extends SceneTree
## Capturas da V03 depois do bloqueio: a caverna aberta, o portão fechado e o portão aberto.
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_v03_caverna.gd
## Saída em docs/screenshots/: v03_caverna_aberta, v03_portao_fechado, v03_portao_aberto (+ _x3).

const V03 := "res://scenes/environments/prologo/V03_ponte.tscn"
const MARCOS := [&"ponte_bloqueada", &"portao_aberto"]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	for m in MARCOS:
		PrologoMarcos.desmarcar(m)
	PrologoMarcos.marcar(&"ponte_bloqueada")
	await _foto(Vector2(470, 704), "v03_caverna_aberta")
	await _foto(Vector2(1330, 576), "v03_portao_fechado")
	PrologoMarcos.marcar(&"portao_aberto")
	await _foto(Vector2(1330, 576), "v03_portao_aberto")
	for m in MARCOS:
		PrologoMarcos.desmarcar(m)
	quit()


func _foto(pos: Vector2, nome: String) -> void:
	change_scene_to_file(V03)
	for i in 20:
		await process_frame
	var p := get_first_node_in_group(&"player") as Node2D
	p.global_position = pos
	for i in 60:
		await process_frame
	var img := root.get_texture().get_image()
	img.save_png("res://docs/screenshots/%s.png" % nome)
	img.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	img.save_png("res://docs/screenshots/%s_x3.png" % nome)
