extends SceneTree
## Captura screenshots reais para revisão visual (tela interna 640x360).
##
## Uso (precisa de janela, não funciona com --headless):
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_sectors.gd
## Saída em docs/screenshots/: <nome>.png (640x360) e <nome>_x3.png (1920x1080).
##   cais_grupo, cais_livre, cais_virado: o elenco V3 no cais provisório;
##   cais_foco_<personagem>: cada personagem em 3x;
##   lineup_zoom1 e lineup_zoom3: fila sobre fundo neutro.
## As capturas do Cais Imperial v1 (480x270) ficam em docs/screenshots/cais_v1_480x270/.

const MAIN_SCENE := "res://scenes/environments/cais_provisorio.tscn"
const LINEUP_SCENE := "res://scenes/characters/lineup.tscn"
const OUT_DIR := "res://docs/screenshots"
const SETTLE_FRAMES := 12
const UPSCALE := 3


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	await _capture_lineup()

	# Sem tipo estático: CastViewer depende do autoload VisualSettings, que ainda
	# não existe quando o Godot compila este script (-s).
	var scene: Node = load(MAIN_SCENE).instantiate()
	root.add_child(scene)
	await _wait(SETTLE_FRAMES)
	_save("cais_grupo")
	scene.set("equipped", false)
	await _wait(SETTLE_FRAMES)
	_save("cais_livre")
	scene.set("equipped", true)
	scene.set("flipped", true)
	await _wait(SETTLE_FRAMES)
	_save("cais_virado")
	scene.set("flipped", false)

	var cast := scene.get_node("Elenco").get_children()
	for i in cast.size():
		scene.set("focus", i)
		await _wait(SETTLE_FRAMES)
		_save("cais_foco_%s" % String(cast[i].name).to_lower())
	quit()


## Fila de personagens sobre fundo neutro, em 1x e em close de 3x.
func _capture_lineup() -> void:
	var lineup: Node = load(LINEUP_SCENE).instantiate()
	root.add_child(lineup)
	var cam := lineup.get_node("Camera2D") as Camera2D
	var settings := root.get_node("VisualSettings")
	for z in [1, 3]:
		settings.labels_visible = z == 1
		settings.labels_toggled.emit(z == 1)
		cam.zoom = Vector2(z, z)
		cam.position = Vector2(320, 180) if z == 1 else Vector2(110, 258)
		await _wait(SETTLE_FRAMES)
		_save("lineup_zoom%d" % z)
	settings.labels_visible = false
	settings.labels_toggled.emit(false)
	lineup.queue_free()
	await _wait(2)


func _save(nome: String) -> void:
	var base := "%s/%s" % [OUT_DIR, nome]
	var img := root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(base + ".png"))
	img.resize(img.get_width() * UPSCALE, img.get_height() * UPSCALE, Image.INTERPOLATE_NEAREST)
	img.save_png(ProjectSettings.globalize_path("%s_x%d.png" % [base, UPSCALE]))
	print("capturado: ", base)


func _wait(frames: int) -> void:
	for _i in frames:
		await process_frame
