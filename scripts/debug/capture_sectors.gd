extends SceneTree
## Captura screenshots reais dos três setores para revisão visual.
##
## Uso (precisa de janela, não funciona com --headless):
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_sectors.gd
## Saída: docs/screenshots/<período>_setor<N>.png (480x270) e _x4.png (ampliado).

const MAIN_SCENE := "res://scenes/environments/castrum_sancti_michaelis.tscn"
const LINEUP_SCENE := "res://scenes/characters/lineup.tscn"
const OUT_DIR := "res://docs/screenshots"
const SETTLE_FRAMES := 20
const UPSCALE := 4


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	await _capture_lineup()
	var scene: Node = load(MAIN_SCENE).instantiate()
	root.add_child(scene)
	var cam := scene.get_node("ShowcaseCamera") as ShowcaseCamera
	var settings := root.get_node("VisualSettings")
	var periods := ["dia", "entardecer", "noite"]

	for t in periods.size():
		settings.time_of_day = t
		settings.time_of_day_changed.emit(t)
		await _wait(90)  # transição de cor do CanvasModulate
		for i in cam.sector_centers.size():
			cam.snap_to(Vector2(cam.sector_centers[i], 135))
			await _wait(SETTLE_FRAMES)
			_save("%s/%s_setor%d" % [OUT_DIR, periods[t], i + 1])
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
		cam.position = Vector2(240, 135) if z == 1 else Vector2(130, 205)
		await _wait(SETTLE_FRAMES)
		_save("%s/lineup_zoom%d" % [OUT_DIR, z])
	settings.labels_visible = false
	settings.labels_toggled.emit(false)
	lineup.queue_free()
	await _wait(2)


func _save(base: String) -> void:
	var img := root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(base + ".png"))
	img.resize(img.get_width() * UPSCALE, img.get_height() * UPSCALE, Image.INTERPOLATE_NEAREST)
	img.save_png(ProjectSettings.globalize_path(base + "_x4.png"))
	print("capturado: ", base)


func _wait(frames: int) -> void:
	for _i in frames:
		await process_frame
