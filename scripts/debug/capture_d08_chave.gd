extends SceneTree
## Captura da arena D08 depois da vitória: a chave no chão e a corda do atalho.
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_d08_chave.gd
## Saída: docs/screenshots/d08_chave_corda.png e _x3.png. Não altera o save (limpa no fim).

const BOSS := &"prologo/D08/B01"


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var metsys: Node = root.get_node("MetSys")
	if metsys.save_data == null:
		metsys.set_save_data()
	metsys.save_data.stored_objects[BOSS] = true
	PrologoMarcos.desmarcar(&"chave_ponte")
	change_scene_to_file("res://scenes/environments/prologo/D08_arena.tscn")
	for i in 20:
		await process_frame
	var p := get_first_node_in_group(&"player") as Node2D
	p.global_position = Vector2(930, 704)
	for i in 70:
		await process_frame
	var img := root.get_texture().get_image()
	img.save_png("res://docs/screenshots/d08_chave_corda.png")
	img.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	img.save_png("res://docs/screenshots/d08_chave_corda_x3.png")
	metsys.save_data.stored_objects.erase(BOSS)
	quit()
