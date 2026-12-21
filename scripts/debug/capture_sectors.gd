extends SceneTree
## Captura screenshots reais dos três setores para revisão visual.
##
## Uso (precisa de janela, não funciona com --headless):
##   godot --path . -s res://scripts/debug/capture_sectors.gd
## Saída: docs/screenshots/<período>_setor<N>.png (480x270) e _x4.png (ampliado).

const MAIN_SCENE := "res://scenes/environments/castrum_sancti_michaelis.tscn"
const OUT_DIR := "res://docs/screenshots"
const SETTLE_FRAMES := 20
const UPSCALE := 4


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var scene: Node = load(MAIN_SCENE).instantiate()
	root.add_child(scene)
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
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
			var img := root.get_texture().get_image()
			var base := "%s/%s_setor%d" % [OUT_DIR, periods[t], i + 1]
			img.save_png(ProjectSettings.globalize_path(base + ".png"))
			img.resize(img.get_width() * UPSCALE, img.get_height() * UPSCALE, Image.INTERPOLATE_NEAREST)
			img.save_png(ProjectSettings.globalize_path(base + "_x4.png"))
			print("capturado: ", base)
	quit()


func _wait(frames: int) -> void:
	for _i in frames:
		await process_frame
