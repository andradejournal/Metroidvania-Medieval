extends SceneTree
## Uma imagem geral por sala do Prólogo (mundo inteiro, 1 px de tela = 1 px de arte).
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo_geral.gd [-- p01 d02 ...]
## Saída: docs/capturas_prologo/<prefixo>/<prefixo>_geral.png

const DIR := "res://scenes/environments/prologo/"
const OUT_DIR := "res://docs/capturas_prologo"
const VIEWS_FILE := "res://data/captures/prologo_views.json"


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var rooms: Array = JSON.parse_string(FileAccess.get_file_as_string(VIEWS_FILE))
	var only: Array = []
	for a in OS.get_cmdline_user_args():
		only.append(String(a).to_lower())
	for room in rooms:
		if not only.is_empty() and not only.has(room["prefix"]):
			continue
		var scene: Node = load(DIR + room["scene"]).instantiate()
		var cam := scene.get_node("Camera")
		var rect: Rect2 = cam.get("world_rect")
		cam.queue_free()
		var hud := scene.get_node_or_null("HUD")
		if hud:
			hud.queue_free()
		var vp := SubViewport.new()
		vp.size = Vector2i(rect.size)
		vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		root.add_child(vp)
		vp.add_child(scene)
		var c := Camera2D.new()
		c.position = rect.get_center()
		vp.add_child(c)
		c.make_current()
		for i in 30:
			await physics_frame
		await RenderingServer.frame_post_draw
		DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("%s/%s" % [OUT_DIR, room["prefix"]]))
		vp.get_texture().get_image().save_png(ProjectSettings.globalize_path("%s/%s/%s_geral.png" % [OUT_DIR, room["prefix"], room["prefix"]]))
		vp.queue_free()
		await physics_frame
	quit(0)
