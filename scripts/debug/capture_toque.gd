extends SceneTree
## Captura dos controles de toque (layout PLAYER) sobre uma sala do Prólogo, forçados no PC:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_toque.gd [-- P01_cais]
## Saída: docs/screenshots/toque_<sala>.png (640x360) e _x3.png.


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var sala: String = args[0] if args.size() > 0 else "P01_cais"
	var pacote: PackedScene = load("res://scenes/environments/prologo/%s.tscn" % sala)
	if pacote == null:
		push_error("capture_toque: sala não encontrada: %s" % sala)
		quit(1)
		return
	var scene: Node = pacote.instantiate()
	root.add_child(scene)
	current_scene = scene
	# Mesmo caminho do celular: o HUD da sala monta os botões e leva o mini mapa para o alto.
	var hud: Node = null
	for n in scene.find_children("*", "", true, false):
		if n.has_method("_ativa_controle_celular"):
			hud = n
	for i in 5:
		await process_frame
	if hud:
		hud.call("_ativa_controle_celular")
	else:
		var touch := TouchControls.new()
		touch.force_visible = true
		touch.layout = TouchControls.Layout.PLAYER
		scene.add_child(touch)
	for i in 30:
		await process_frame
	var img := root.get_texture().get_image()
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path("res://docs/screenshots"))
	var base := "res://docs/screenshots/toque_%s" % sala.to_lower()
	img.save_png(base + ".png")
	img.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	img.save_png(base + "_x3.png")
	quit()
