extends SceneTree
## Screenshots da vitrine do boss Vardan (scenes/test/teste_vardan.tscn). Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_vardan.gd
## Saída em docs/screenshots/vardan_<anim>.png e _x3.png.

const SCENE := "res://scenes/test/teste_vardan.tscn"
const OUT_DIR := "res://docs/screenshots"
const SHOTS := [[&"idle", 0.4], [&"walk", 0.5], [&"attack", 0.45], [&"block", 0.6],
	[&"phase_transition", 0.6], [&"attack_phase2", 0.35], [&"death", 2.0]]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var scene: Node = load(SCENE).instantiate()
	root.add_child(scene)
	current_scene = scene
	var sprite: SpriteAnimator = scene.get_node("Vardan/Sprite")
	for shot: Array in SHOTS:
		scene._index = scene._names.find(shot[0])
		scene._play()
		await create_timer(shot[1]).timeout
		await _save("vardan_%s" % shot[0])
	quit()


func _save(nome: String) -> void:
	await process_frame
	await process_frame
	var base := "%s/%s" % [OUT_DIR, nome]
	var img := root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path(base + ".png"))
	img.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	img.save_png(ProjectSettings.globalize_path(base + "_x3.png"))
	print("capturado: ", base)
