extends SceneTree
## Cada sala do Prólogo inteira numa imagem só, em 1:1 (sem o Niketas e sem o HUD). Precisa de janela:
##   godot --display-driver x11 --path . -s res://scripts/debug/capture_salas_inteiras.gd [-- p01 d02 ...]
## A câmera percorre a sala (Camera.world_rect) em quadros de 640x360 e eles são colados. O parallax
## fica como o jogador o vê em cada quadro, então pode haver emenda leve no fundo entre quadros.
## Saída: docs/screenshots/salas/<sala>.png e uma prancha com todas em docs/screenshots/salas/_todas.png.

const DIR := "res://scenes/environments/prologo/"
const OUT_DIR := "res://docs/screenshots/salas"
const TELA := Vector2i(640, 360)


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT_DIR))
	var so: Array = []
	for a in OS.get_cmdline_user_args():
		so.append(String(a).to_lower())
	var arquivos: Array = []
	for f in DirAccess.get_files_at(DIR):
		if f.ends_with(".tscn") and (so.is_empty() or so.has(f.substr(0, 3).to_lower())):
			arquivos.append(f)
	arquivos.sort()
	for f in arquivos:
		await _captura(f)
	quit(0)


func _captura(arquivo: String) -> void:
	var cena: Node = load(DIR + arquivo).instantiate()
	var cam_velha := cena.get_node_or_null("Camera") as Camera2D
	var rect := Rect2(0, 0, 640, 360)
	if cam_velha and cam_velha.get("world_rect") != null:
		rect = cam_velha.get("world_rect")
	if cam_velha:
		cena.remove_child(cam_velha)
		cam_velha.free()
	for nome in ["Niketas", "HUD", "SalaHUD"]:
		var n := cena.get_node_or_null(nome)
		if n:
			cena.remove_child(n)
			n.free()
	var cam := Camera2D.new()
	cena.add_child(cam)
	root.add_child(cena)
	current_scene = cena
	cam.make_current()
	var w := int(rect.size.x)
	var h := int(rect.size.y)
	var img := Image.create(w, h, false, Image.FORMAT_RGBA8)
	var nx := int(ceil(float(w) / TELA.x))
	var ny := int(ceil(float(h) / TELA.y))
	for ty in ny:
		for tx in nx:
			var ox: int = mini(tx * TELA.x, w - TELA.x)
			var oy: int = mini(ty * TELA.y, h - TELA.y)
			cam.position = rect.position + Vector2(ox + TELA.x / 2, oy + TELA.y / 2)
			await _quadros(6)
			await RenderingServer.frame_post_draw
			var q := root.get_texture().get_image()
			q.convert(Image.FORMAT_RGBA8)
			img.blit_rect(q, Rect2i(Vector2i.ZERO, TELA), Vector2i(ox, oy))
	var nome := arquivo.get_basename()
	img.save_png(ProjectSettings.globalize_path("%s/%s.png" % [OUT_DIR, nome]))
	print("sala ", nome, " ", w, "x", h)
	cena.queue_free()
	await _quadros(2)


func _quadros(n: int) -> void:
	for i in n:
		await process_frame
