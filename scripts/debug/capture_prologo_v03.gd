extends SceneTree
## Screenshots da V03 (Ponte do Genuso, estado da ida) com arte. Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo_v03.gd
## Saída em docs/screenshots/v03_<nome>.png (640x360) e _x3.png (1920x1080).

const SCENE := "res://scenes/environments/prologo/V03_ponte.tscn"
const OUT_DIR := "res://docs/screenshots"

## nome, posição do Niketas (pé). Chão (leito) da V03: y = 704; aterros 128..512 e 1408..1792;
## tabuleiro 512..1408 (topo 576); pilar 832..1088 (sólido); pedras secas 640..736 e 1184..1280 (topo 672).
const VIEWS := [
	["cena_entrada", Vector2(60, 704)],
	["cena_aterro", Vector2(380, 608)],
	["cena_comboio", Vector2(800, 576)],
	["cena_leito", Vector2(700, 672)],
	["cena_comandante", Vector2(1200, 576)],
	["cena_saida", Vector2(1860, 704)],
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
		await _save("v03_" + view[0])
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
