extends SceneTree
## Screenshots da O01 (Portão urbano de Ócrida) com arte. Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo_o01.gd
## Saída em docs/screenshots/o01_<nome>.png (640x360) e _x3.png (1920x1080).

const SCENE := "res://scenes/environments/prologo/O01_portao_urbano.tscn"
const OUT_DIR := "res://docs/screenshots"

## nome, posição do Niketas (pé). Chão da O01: y = 704; escadaria: degraus em y 672/640/608/576
## (x 64..448); muralha e torre do portão a oeste; rua em nível a leste.
const VIEWS := [
	["cena_portao", Vector2(110, 704)],
	["cena_escadaria", Vector2(400, 576)],
	["cena_guarita", Vector2(560, 704)],
	["cena_rua", Vector2(860, 704)],
	["cena_saida", Vector2(1200, 704)],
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
		await _save("o01_" + view[0])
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
