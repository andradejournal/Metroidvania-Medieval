extends SceneTree
## Capturas da cena de teste de HP, para revisão visual.
##
## Uso: godot --display-driver x11 --path . -s res://scripts/debug/capture_hp.gd
## Saída em docs/screenshots/: hp_inicio, hp_golpe (no meio do piscar e do
## rastro), hp_ferido (rastro assentado) e hp_derrota, cada um com _x3.

const SCENE := "res://scenes/test/teste_hp.tscn"
const OUT_DIR := "res://docs/screenshots"
const UPSCALE := 3


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	var scene: Node = load(SCENE).instantiate()
	root.add_child(scene)
	await _wait(12)
	_save("hp_inicio")

	var player: Node = scene.get_node("Niketas/Health")
	var enemy: Node = scene.get_node("Reanimado/Health")
	enemy.call("take_damage", 20)
	await _wait(20)
	enemy.call("take_damage", 20)
	player.call("take_damage", 15)
	await _wait(3)
	_save("hp_golpe")
	await _wait(90)
	_save("hp_ferido")

	enemy.call("take_damage", 20)
	await _wait(20)
	enemy.call("take_damage", 20)
	await _wait(90)
	_save("hp_derrota")
	quit()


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
