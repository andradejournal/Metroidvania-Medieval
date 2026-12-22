extends SceneTree
## Screenshots da V04 (Ruínas da encosta) com arte. Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo_v04.gd
## Saída em docs/screenshots/v04_<nome>.png (640x360) e _x3.png (1920x1080).

const SCENE := "res://scenes/environments/prologo/V04_ruinas_elevadas.tscn"
const OUT_DIR := "res://docs/screenshots"

## nome, posição do Niketas (pé). Chão da V04: y = 704; escada 64..352 (topos 672/640/608);
## muro 352..672 (topo 576); arco 672..768 (topo 544); torre e mirante 768..992 (topo 512).
const VIEWS := [
	["cena_entrada", Vector2(40, 704)],
	["cena_escada", Vector2(300, 608)],
	["cena_muro", Vector2(500, 576)],
	["cena_mirante", Vector2(900, 512)],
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
		await _save("v04_" + view[0])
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
