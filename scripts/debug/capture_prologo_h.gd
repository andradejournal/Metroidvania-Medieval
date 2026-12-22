extends SceneTree
## Screenshots do Povoado (H01–H03) com arte. Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo_h.gd
## Saída em docs/screenshots/h0N_<nome>.png (640x360) e _x3.png (1920x1080).

const DIR := "res://scenes/environments/prologo/"
const OUT_DIR := "res://docs/screenshots"

## cena, prefixo, [nome, posição do Niketas (pé)]. Chão: H01 y = 320; H02 e H03 y = 704.
const ROOMS := [
	["H01_entrada_rural.tscn", "h01", [
		["cena_entrada", Vector2(96, 320)],
		["cena_barranco", Vector2(512, 296)],
		["cena_carroca", Vector2(820, 320)],
		["cena_leste", Vector2(1200, 320)],
	]],
	["H02_praca_povoado.tscn", "h02", [
		["cena_escada", Vector2(200, 704)],
		["cena_pregador", Vector2(680, 704)],
		["cena_varanda", Vector2(720, 576)],
		["cena_mercado", Vector2(1120, 704)],
	]],
	["H03_casas_saida.tscn", "h03", [
		["cena_casa_oeste", Vector2(220, 704)],
		["cena_sobrado_oeste", Vector2(256, 576)],
		["cena_barraca", Vector2(500, 704)],
		["cena_sobrado_leste", Vector2(1000, 576)],
		["cena_saida", Vector2(1200, 704)],
	]],
]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	for room in ROOMS:
		var scene: Node = load(DIR + room[0]).instantiate()
		root.add_child(scene)
		current_scene = scene
		var p: CharacterBody2D = scene.get_node("Niketas")
		p.set("debug_invincible", true)
		await _frames(20)
		for view in room[2]:
			p.call("respawn", view[1], false)
			p.velocity = Vector2.ZERO
			await _frames(90)
			await _save(room[1] + "_" + view[0])
		scene.queue_free()
		await _frames(2)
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
