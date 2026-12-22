extends SceneTree
## Screenshots das salas do Prólogo com arte. Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo.gd [-- p01 d02 ...]
## Sem argumentos captura todas as salas. Vistas (cena, prefixo, posição do pé do Niketas)
## em data/captures/prologo_views.json. Saída: docs/screenshots/<prefixo>_<vista>.png
## (640x360) e _x3.png (1920x1080). `estado=emboscada` (ida | emboscada | apos) fixa o estado de arte da
## ponte V03 e põe o sufixo `_<estado>` nos arquivos.

const DIR := "res://scenes/environments/prologo/"
const OUT_DIR := "res://docs/screenshots"
const VIEWS_FILE := "res://data/captures/prologo_views.json"

var _estado := ""


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var rooms: Array = JSON.parse_string(FileAccess.get_file_as_string(VIEWS_FILE))
	var only: Array = []
	for a in OS.get_cmdline_user_args():
		var arg := String(a).to_lower()
		if arg.begins_with("estado="):
			_estado = arg.substr(7)
			PonteEstados.estado_global = StringName(_estado)
		else:
			only.append(arg)
	for room in rooms:
		if not only.is_empty() and not only.has(room["prefix"]):
			continue
		var scene: Node = load(DIR + room["scene"]).instantiate()
		root.add_child(scene)
		current_scene = scene
		var p := scene.get_node("Niketas") as CharacterBody2D
		p.set("debug_invincible", true)
		await _frames(20)
		for view in room["views"]:
			p.call("respawn", Vector2(view[1], view[2]), false)
			p.velocity = Vector2.ZERO
			await _frames(90)
			await _save("%s_%s%s" % [room["prefix"], view[0], ("_" + _estado) if _estado != "" else ""])
		scene.queue_free()
		await _frames(2)
	quit(0)


func _save(shot: String) -> void:
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path("%s/%s.png" % [OUT_DIR, shot]))
	var big := img.duplicate() as Image
	big.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	big.save_png(ProjectSettings.globalize_path("%s/%s_x3.png" % [OUT_DIR, shot]))


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
