extends SceneTree
## Screenshots da P03 (Praça de Dirráquio) com arte. Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo_p03.gd
## Saída em docs/screenshots/p03_<nome>.png (640x360) e _x3.png (1920x1080).

const SCENE := "res://scenes/environments/prologo/P03_praca.tscn"
const OUT_DIR := "res://docs/screenshots"

## nome, posição do Niketas (pé). Chão da P03: y = 320; patamar: y = 288 (x 448..576).
const VIEWS := [
	["cena_portal", Vector2(96, 320)],
	["cena_oratorio", Vector2(330, 320)],
	["cena_patamar", Vector2(512, 288)],
	["cena_arcada", Vector2(860, 320)],
	["cena_marco", Vector2(1180, 320)],
]

var scene: Node
var p: CharacterBody2D


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	scene = load(SCENE).instantiate()
	root.add_child(scene)
	current_scene = scene
	p = scene.get_node("Niketas")
	p.set("debug_invincible", true)
	await _frames(20)
	for view in VIEWS:
		p.call("respawn", view[1], false)
		p.velocity = Vector2.ZERO
		await _frames(90)
		await _save("p03_" + view[0])
	quit(0)


func _save(name: String) -> void:
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	img.save_png(ProjectSettings.globalize_path("%s/%s.png" % [OUT_DIR, name]))
	var big := img.duplicate() as Image
	big.resize(img.get_width() * 3, img.get_height() * 3, Image.INTERPOLATE_NEAREST)
	big.save_png(ProjectSettings.globalize_path("%s/%s_x3.png" % [OUT_DIR, name]))


func _frames(n: int) -> void:
	for i in n:
		await physics_frame
