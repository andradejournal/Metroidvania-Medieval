extends SceneTree
## Screenshots das catacumbas D01–D07 (kit A06). Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_prologo_catacumbas.gd
## Saída em docs/screenshots/dXX_<nome>.png (640x360) e _x3.png (1920x1080).
## Argumento opcional depois de `--`: só uma sala (ex.: -- D02).

const DIR := "res://scenes/environments/prologo/"
const OUT_DIR := "res://docs/screenshots"

## sala, cena, [nome da vista, posição do Niketas (pé)]
const SALAS := [
	["d01", "D01_vestibulo.tscn", [["descanso", Vector2(220, 704)], ["patamar", Vector2(400, 512)], ["atalho", Vector2(560, 704)]]],
	["d02", "D02_cripta.tscn", [["entrada", Vector2(120, 320)], ["patamares", Vector2(560, 256)], ["poco", Vector2(880, 320)], ["fundo", Vector2(1200, 320)]]],
	["d03", "D03_poco.tscn", [["topo", Vector2(80, 192)], ["giro", Vector2(576, 352)], ["meio", Vector2(320, 640)], ["fundo", Vector2(450, 1088)]]],
	["d04", "D04_ossuario.tscn", [["saida", Vector2(120, 704)], ["patamar", Vector2(500, 576)], ["meio", Vector2(800, 704)], ["leste", Vector2(1120, 576)]]],
	["d05", "D05_fosso_lateral.tscn", [["entrada", Vector2(100, 704)], ["patamar", Vector2(320, 576)], ["deposito", Vector2(520, 704)]]],
	["d06", "D06_celas.tscn", [["oeste", Vector2(150, 320)], ["meio", Vector2(600, 320)], ["leste", Vector2(1180, 320)]]],
	["d07", "D07_camara_ritual.tscn", [["oeste", Vector2(150, 704)], ["mirante", Vector2(700, 512)], ["mesa", Vector2(800, 704)], ["leste", Vector2(1180, 704)]]],
]


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var so := OS.get_cmdline_user_args()
	for sala in SALAS:
		if not so.is_empty() and sala[0] != String(so[0]).to_lower():
			continue
		var scene: Node = load(DIR + sala[1]).instantiate()
		root.add_child(scene)
		current_scene = scene
		var p := scene.get_node("Niketas") as CharacterBody2D
		p.set("debug_invincible", true)
		await _frames(20)
		for view in sala[2]:
			p.call("respawn", view[1], false)
			p.velocity = Vector2.ZERO
			await _frames(90)
			await _save("%s_%s" % [sala[0], view[0]])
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
