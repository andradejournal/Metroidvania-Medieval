extends SceneTree
## Screenshots da Fase Beta 1 (O Cais e a Muralha). Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_fase_beta1.gd
## Saída em docs/screenshots/beta1_<nome>.png (640x360) e _x3.png (1920x1080).

const SCENE := "res://scenes/environments/fase_beta1.tscn"
const OUT_DIR := "res://docs/screenshots"

## nome, posição do Niketas (pé)
const VIEWS := [
	["cais", Vector2(80, 287)],
	["degraus", Vector2(960, 287)],
	["abismo", Vector2(1330, 287)],
	["oratorio_h", Vector2(2300, 287)],
	["escada_muralha", Vector2(2060, 287)],
	["passarela", Vector2(2750, -73)],
	["portao_trancado", Vector2(3120, -73)],
	["cisterna_entrada", Vector2(2100, 647)],
	["passagem_baixa", Vector2(1700, 647)],
	["sala_chave", Vector2(700, 647)],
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
		await _save("beta1_" + view[0])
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
