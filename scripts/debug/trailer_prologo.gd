extends SceneTree
## Trailer vertical (reels, 9:16) do Prólogo. VÍDEO CONCEITUAL: as cenas são montadas
## para o vídeo (Papa, Patriarca e inimigos ainda não estão nas salas).
## Tela interna 360x640 (x3 = 1080x1920). Grava com o Movie Maker:
##   godot --display-driver x11 --path . --resolution 360x640 \
##     --write-movie /caminho/quadros/f.png -s res://scripts/debug/trailer_prologo.gd
## Depois, tools/trailer/montar_trailer.sh junta quadros, SFX e música.

const W := 360
const H := 640
const GAME_Y := 140
const G := 360
const FPS := 60
const DIR := "res://scenes/environments/prologo/"
const FONT: Font = preload("res://assets/fonts/imago_pixel.fnt")
const AVISO := "VÍDEO CONCEITUAL · JOGO EM DESENVOLVIMENTO"

var ui: Control
var vp: SubViewport
var stage: Node
var p: CharacterBody2D
var title: Label
var sub: Label
var caption: Label
var panel: PanelContainer
var speaker: Label
var text: Label
var fade: ColorRect
var center: VBoxContainer
var out_dir := ""
var _frame := 0
var _done := false


func _initialize() -> void:
	_run.call_deferred()


func _run() -> void:
	root.content_scale_size = Vector2i(W, H)
	root.content_scale_aspect = Window.CONTENT_SCALE_ASPECT_IGNORE
	var args := OS.get_cmdline_user_args()
	out_dir = args[0] if args.size() > 0 else ""
	if out_dir != "":
		_capture.call_deferred()
	var music := root.get_node_or_null("Music")
	if music:
		music.set("enabled", false)
	_build_ui()
	# Os números de dano vão para a cena atual, que precisa ser filha da raiz:
	# ficam num nó vazio, atrás da interface (não aparecem no vídeo).
	var cena := Node2D.new()
	root.add_child(cena)
	current_scene = cena

	print("SECAO _abertura %d" % _frame)
	await _abertura()
	print("SECAO _cinematica %d" % _frame)
	await _cinematica()
	print("SECAO _cais %d" % _frame)
	await _cais()
	print("SECAO _armazens %d" % _frame)
	await _armazens()
	print("SECAO _praca %d" % _frame)
	await _praca()
	print("SECAO _portao %d" % _frame)
	await _portao()
	print("SECAO _inimigos %d" % _frame)
	await _inimigos()
	print("SECAO _combate %d" % _frame)
	await _combate()
	print("SECAO _final %d" % _frame)
	await _final()
	_done = true
	await _frames(2)
	print("TRAILER: %d quadros" % _frame)
	quit(0)


## Salva cada quadro da janela (360x640). O Movie Maker só fixa o passo e grava o áudio.
func _capture() -> void:
	while not _done:
		await RenderingServer.frame_post_draw
		var img := root.get_texture().get_image()
		img.save_png("%s/q%05d.png" % [out_dir, _frame])
		_frame += 1


# --- Roteiro -------------------------------------------------------------------

func _abertura() -> void:
	_clear_texts()
	center.visible = true
	_center_lines([["VÍDEO CONCEITUAL", 3, Palette.DOURADO_ANTIGO],
		["", 1, Palette.MARFIM],
		["Imago Dei é um jogo", 2, Palette.MARFIM],
		["em desenvolvimento.", 2, Palette.MARFIM],
		["", 1, Palette.MARFIM],
		["Cenas montadas para este vídeo.", 1, Palette.CINZA_ATMOSFERICO],
		["Nada aqui é a versão final.", 1, Palette.CINZA_ATMOSFERICO]])
	await _fade_in(20)
	await _hold(3.2)
	await _fade_out(15)
	center.visible = false


func _cinematica() -> void:
	var papa := _stage_figure("res://scenes/characters/papa.tscn", true, Palette.PURPURA_BIZANTINA)
	_band("ROMA", "o Papa")
	_set_caption("1064. Dez anos depois do Cisma...")
	await _fade_in(12)
	await _walk_figure(papa)
	await _hold(1.6)
	await _fade_out(10)
	var patriarca := _stage_figure("res://scenes/characters/patriarca.tscn", false, Palette.AZUL_MARITIMO)
	_band("CONSTANTINOPLA", "o Patriarca")
	_set_caption("...Oriente e Ocidente tentam um novo diálogo.")
	await _fade_in(10)
	await _walk_figure(patriarca)
	await _hold(1.8)
	await _fade_out(12)


func _cais() -> void:
	_load_room("P01_cais")
	_place(Vector2(110, 320), 1)
	_band("DIRRÁQUIO", "o porto do Adriático")
	_set_caption("Niketas de Tessalônica chega com a escolta.")
	await _fade_in(15)
	await _walk_to(400.0, 6.0)
	await _hold(0.3)
	await _say("Eirene", ["Bem-vindo a Dirráquio, soldado.", "Os navios de Constantinopla chegam cansados, e os homens também."])
	await _fade_out(10)
	_place(Vector2(900, 320), 1)
	_clear_texts()
	_band("DIRRÁQUIO", "o porto do Adriático")
	await _fade_in(10)
	await _walk_to(932.0, 3.0)
	await _say("Rurik", ["Alto. Ah, és da escolta. Passa."])
	await _fade_out(12)


func _armazens() -> void:
	_load_room("P02_armazens")
	_place(Vector2(380, 576), 1)
	_clear_texts()
	_band("OS ARMAZÉNS", "explore cada canto")
	_set_caption("Corra, salte, escale.")
	await _fade_in(12)
	await _walk_to(470.0, 1.0, true)
	await _tap("jump", 14)
	await _walk_to(1040.0, 4.0, true, true)
	await _hold(0.5)
	await _fade_out(12)


func _praca() -> void:
	_load_room("P03_praca")
	_place(Vector2(454, 288), 1)
	# Todos de frente para o Niketas: Guillaume (ele chega pela esquerda),
	# Anselmo (à esquerda dele no 2º plano) e Theodoros (à direita).
	stage.get_node("Personagens/Guillaume").set("facing_right", false)
	stage.get_node("Personagens/Anselmo").set("facing_right", true)
	stage.get_node("Personagens/Theodoros").set("facing_right", false)
	_clear_texts()
	_band("A PRAÇA", "as duas delegações")
	await _fade_in(12)
	await _walk_to(492.0, 2.0)
	await _hold(0.2)
	await _say("Guillaume", ["Meu povo e o teu brigam na Apúlia;", "aqui, vamos pela mesma estrada."])
	await _fade_out(10)
	_place(Vector2(830, 320), 1)
	_clear_texts()
	_band("A PRAÇA", "as duas delegações")
	await _fade_in(10)
	await _say("Anselmo", ["Há notícias inquietantes sobre a estrada."])
	await _say("Theodoros", ["O caminho para Ócrida exige cautela. Seguiremos juntos."])
	await _fade_out(12)


func _portao() -> void:
	_load_room("P04_portao")
	_place(Vector2(396, 576), 1)
	_clear_texts()
	_band("O PORTÃO", "rumo à Via Egnatia")
	await _fade_in(12)
	await _walk_to(450.0, 2.0)
	_show_say("Eirene", "Andam sumindo viajantes na Via Egnatia.")
	for i in 3:
		await _tap("attack", 4)
		await _hold(0.32)
	await _type_wait(1.0)
	await _fade_out(15)


func _inimigos() -> void:
	_clear_texts()
	var lista := [
		["res://scenes/enemies/reanimado.tscn", "REANIMADO", "soldados imperiais que não descansam"],
		["res://scenes/enemies/almanasiano.tscn", "ALMANASIANOS", "rituais que submetem os mortos"],
		["res://scenes/enemies/devotano.tscn", "DEVOTANOS", "destroem imagens e templos"],
		["res://scenes/enemies/kenosiano.tscn", "KENOSIANOS", "confundem o místico e o enganoso"],
	]
	_set_caption("Algo despertou na estrada.")
	for i in lista.size():
		_stage_scene(lista[i][0], Palette.BORDO_PROFUNDO)
		_band(lista[i][1], lista[i][2])
		await _fade_in(8)
		await _hold(1.6)
		await _fade_out(8)


func _combate() -> void:
	_load_room("P04_portao")
	var cm := CanvasModulate.new()
	cm.color = Palette.CINZA_ATMOSFERICO
	stage.add_child(cm)
	var rean: Node2D = (load("res://scenes/enemies/reanimado_ia.tscn") as PackedScene).instantiate()
	rean.position = Vector2(560, 704)
	stage.add_child(rean)
	_place(Vector2(360, 704), 1)
	_clear_texts()
	_band("COMBATE", "combo, esquiva, defesa e aparo")
	_set_caption("Os mortos já não descansam.")
	await _fade_in(10)
	var t := 0
	var stuck := 0
	while t < FPS * 7 and is_instance_valid(rean):
		var d: float = rean.global_position.x - p.global_position.x
		if rean.call("state_name") == "DEATH":
			break
		if absf(d) > 44.0 and stuck < 6:
			var antes := p.global_position.x
			Input.action_press("move_right" if d > 0 else "move_left")
			await _frames(1)
			t += 1
			stuck = stuck + 1 if absf(p.global_position.x - antes) < 0.25 else 0
			continue
		stuck = 0
		Input.action_release("move_right")
		Input.action_release("move_left")
		await _tap("attack", 4)
		await _frames(16)
		t += 20
	Input.action_release("move_right")
	Input.action_release("move_left")
	await _hold(1.2)
	await _fade_out(15)


func _final() -> void:
	_load_room("P04_portao")
	_place(Vector2(480, 576), 1)
	_clear_texts()
	title.add_theme_color_override("font_color", Palette.DOURADO_ANTIGO)
	_label_scaled(title, 5, 34)
	title.text = "IMAGO DEI"
	sub.text = "Prólogo · Via Egnatia"
	_set_caption("Vídeo conceitual.\nJogo em desenvolvimento.")
	await _fade_in(25)
	await _hold(4.5)
	await _fade_out(30)
	await _hold(0.3)


# --- Cena de jogo e palco ------------------------------------------------------

func _clear_stage() -> void:
	if stage != null:
		stage.queue_free()
		stage = null
		p = null


func _load_room(nome: String) -> void:
	_clear_stage()
	stage = (load(DIR + nome + ".tscn") as PackedScene).instantiate()
	vp.add_child(stage)
	for n in ["HUD", "SalaHUD"]:
		var l := stage.get_node_or_null(n) as CanvasLayer
		if l:
			l.visible = false
	p = stage.get_node_or_null("Niketas") as CharacterBody2D
	if p == null:
		push_error("sem Niketas em %s: %s" % [nome, stage.get_children().map(func(c: Node) -> String: return c.name)])
	p.set("debug_invincible", true)


func _place(pos: Vector2, facing: int) -> void:
	p.respawn(pos, false)
	p.set("facing", facing)
	p.set("invulnerable_timer", 0.0)
	var cam := stage.get_node_or_null("Camera")
	if cam and cam.has_method("snap_to_target"):
		cam.call("snap_to_target")


func _stage_backdrop(cor: Color) -> Node2D:
	_clear_stage()
	var n := Node2D.new()
	stage = n
	vp.add_child(n)
	var g := Gradient.new()
	g.set_color(0, cor)
	g.set_color(1, Palette.SOMBRA_PROFUNDA)
	var tex := GradientTexture2D.new()
	tex.gradient = g
	tex.fill = GradientTexture2D.FILL_RADIAL
	tex.fill_from = Vector2(0.5, 0.62)
	tex.fill_to = Vector2(1.05, 0.62)
	tex.width = G
	tex.height = G
	var bg := TextureRect.new()
	bg.texture = tex
	bg.size = Vector2(G, G)
	n.add_child(bg)
	var chao := ColorRect.new()
	chao.color = Palette.SOMBRA_PROFUNDA
	chao.position = Vector2(0, 318)
	chao.size = Vector2(G, G - 318)
	n.add_child(chao)
	return n


## Figura do clero, ampliada 3x (inteiro, sem deformar).
func _stage_figure(path: String, right: bool, cor: Color) -> Sprite2D:
	var n := _stage_backdrop(cor)
	var s := (load(path) as PackedScene).instantiate() as Sprite2D
	var side := -1 if right else 1
	s.position = Vector2(G / 2.0 + side * 72, 318)
	s.scale = Vector2(3, 3)
	n.add_child(s)
	s.set("facing_right", right)
	return s


## Um ciclo completo de marcha (8 quadros a 8 FPS), seguido da bênção.
func _walk_figure(figure: Sprite2D) -> void:
	figure.call("play", &"walk", true)
	var origin := figure.position.x
	for i in FPS:
		figure.position.x = roundf(lerpf(origin, G / 2.0, float(i + 1) / FPS))
		await process_frame
	figure.call("play", &"bless", true)


## Personagem estático do elenco (PixelCharacter), ampliado 3x.
func _stage_scene(path: String, cor: Color) -> void:
	var n := _stage_backdrop(cor)
	var c := (load(path) as PackedScene).instantiate() as Node2D
	c.position = Vector2(G / 2.0, 318)
	c.scale = Vector2(3, 3)
	n.add_child(c)
	if "facing_right" in c:
		c.set("facing_right", false)


# --- Interface ----------------------------------------------------------------

func _build_ui() -> void:
	var layer := CanvasLayer.new()
	root.add_child(layer)
	ui = Control.new()
	ui.size = Vector2(W, H)
	layer.add_child(ui)

	var bg := ColorRect.new()
	bg.color = Palette.SOMBRA_PROFUNDA
	bg.size = Vector2(W, H)
	ui.add_child(bg)

	var box := SubViewportContainer.new()
	box.position = Vector2(0, GAME_Y)
	box.size = Vector2(G, G)
	ui.add_child(box)
	vp = SubViewport.new()
	vp.size = Vector2i(G, G)
	vp.canvas_item_default_texture_filter = Viewport.DEFAULT_CANVAS_ITEM_TEXTURE_FILTER_NEAREST
	vp.snap_2d_transforms_to_pixel = true
	vp.snap_2d_vertices_to_pixel = true
	vp.audio_listener_enable_2d = true
	box.add_child(vp)

	var borda := ColorRect.new()
	borda.color = Color(Palette.DOURADO_ANTIGO, 0.5)
	borda.position = Vector2(0, GAME_Y - 1)
	borda.size = Vector2(W, 1)
	ui.add_child(borda)
	var borda2 := borda.duplicate() as ColorRect
	borda2.position = Vector2(0, GAME_Y + G)
	ui.add_child(borda2)

	title = _mk_label(Palette.MARFIM)
	_label_scaled(title, 3, 46)
	sub = _mk_label(Palette.CINZA_ATMOSFERICO)
	_label_scaled(sub, 2, 96)

	caption = _mk_label(Palette.MARFIM)
	_label_scaled(caption, 2, 540)
	caption.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	caption.size.x = (W - 24) / 2.0
	caption.position.x = 12

	panel = PanelContainer.new()
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(Palette.AZUL_NOTURNO, 0.95)
	sb.border_color = Color(Palette.DOURADO_ANTIGO, 0.8)
	sb.set_border_width_all(1)
	sb.set_content_margin_all(6)
	panel.add_theme_stylebox_override("panel", sb)
	panel.position = Vector2(8, 510)
	panel.size = Vector2(W - 16, 122)
	ui.add_child(panel)
	var inner := Control.new()
	inner.custom_minimum_size = Vector2(W - 28, 110)
	panel.add_child(inner)
	speaker = _mk_label(Palette.DOURADO_ANTIGO, inner)
	speaker.scale = Vector2(2, 2)
	speaker.position = Vector2(0, 0)
	text = _mk_label(Palette.MARFIM, inner)
	text.scale = Vector2(2, 2)
	text.position = Vector2(0, 28)
	text.size = Vector2((W - 28) / 2.0, 42)
	text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	panel.visible = false

	center = VBoxContainer.new()
	center.position = Vector2(0, 0)
	center.size = Vector2(W, H)
	center.alignment = BoxContainer.ALIGNMENT_CENTER
	center.visible = false
	ui.add_child(center)

	fade = ColorRect.new()
	fade.color = Color.BLACK
	fade.size = Vector2(W, H)
	ui.add_child(fade)

	# Aviso fixo, acima do escurecimento: sempre visível.
	var aviso := _mk_label(Color(Palette.DOURADO_ANTIGO, 0.85))
	aviso.text = AVISO
	aviso.position = Vector2(0, 8)
	aviso.size = Vector2(W, 13)


func _mk_label(cor: Color, parent: Control = null) -> Label:
	var l := Label.new()
	l.add_theme_font_override("font", FONT)
	l.add_theme_font_size_override("font_size", 8)
	l.add_theme_color_override("font_color", cor)
	l.add_theme_color_override("font_shadow_color", Palette.SOMBRA_PROFUNDA)
	l.add_theme_constant_override("shadow_offset_x", 1)
	l.add_theme_constant_override("shadow_offset_y", 1)
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	(parent if parent else ui).add_child(l)
	return l


## Label centrado na largura toda, ampliado `s` vezes, topo em `y`.
func _label_scaled(l: Label, s: int, y: float) -> void:
	l.scale = Vector2(s, s)
	l.position = Vector2(0, y)
	l.size = Vector2(W / float(s), 13)


func _center_lines(linhas: Array) -> void:
	for c in center.get_children():
		c.queue_free()
	for item in linhas:
		var holder := Control.new()
		var s: int = item[1]
		holder.custom_minimum_size = Vector2(W, 13 * s + 2)
		center.add_child(holder)
		var l := _mk_label(item[2], holder)
		l.text = item[0]
		l.scale = Vector2(s, s)
		l.size = Vector2(W / float(s), 13)


func _band(t: String, s: String) -> void:
	title.add_theme_color_override("font_color", Palette.MARFIM)
	_label_scaled(title, 3, 46)
	title.text = t
	sub.text = s


func _set_caption(t: String) -> void:
	panel.visible = false
	caption.text = t


func _clear_texts() -> void:
	title.text = ""
	sub.text = ""
	caption.text = ""
	panel.visible = false


func _show_say(nome: String, fala: String) -> void:
	caption.text = ""
	panel.visible = true
	speaker.text = nome
	speaker.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	text.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT
	text.text = fala
	text.visible_characters = 0


## Avança a máquina de escrever até o fim, mais `hold` segundos.
func _type_wait(hold: float) -> void:
	var total := text.get_total_character_count()
	while text.visible_characters < total and text.visible_characters != -1:
		text.visible_characters += 1
		await _frames(2)
	text.visible_characters = -1
	await _hold(hold)


## Fala em páginas (cada página cabe em 3 linhas do painel).
func _say(nome: String, paginas: Array) -> void:
	for pg: String in paginas:
		_show_say(nome, pg)
		await _type_wait(clampf(pg.length() / 28.0, 1.0, 2.2))
	panel.visible = false


# --- Tempo e entrada ----------------------------------------------------------

func _frames(n: int) -> void:
	for i in n:
		await process_frame


func _hold(sec: float) -> void:
	await _frames(roundi(sec * FPS))


func _until(cond: Callable, max_sec: float) -> void:
	var n := 0
	while not cond.call() and n < roundi(max_sec * FPS):
		await _frames(1)
		n += 1


## Aperta e solta. O jogador lê o buffer em _unhandled_input, que dentro da
## SubViewport só recebe o evento empurrado nela.
## Anda até `x`. Se encostar numa parede (sem avançar), pula quando `jump_walls`
## e ainda há pulos; senão para. Nunca fica andando no lugar.
func _walk_to(x: float, max_sec: float, run := false, jump_walls := false) -> void:
	var dir := "move_right" if x > p.global_position.x else "move_left"
	Input.action_press(dir)
	if run:
		Input.action_press("run")
	var last := p.global_position.x
	var stuck := 0
	var jumps := 0
	var n := 0
	while n < roundi(max_sec * FPS):
		var px := p.global_position.x
		if (dir == "move_right" and px >= x) or (dir == "move_left" and px <= x):
			break
		await _frames(1)
		n += 1
		stuck = stuck + 1 if absf(p.global_position.x - last) < 0.25 else 0
		last = p.global_position.x
		if stuck >= 6:
			if jump_walls and jumps < 2 and p.is_on_floor():
				jumps += 1
				stuck = 0
				await _tap("jump", 14)
			else:
				push_warning("trailer: Niketas parou na parede em x=%d" % px)
				break
	Input.action_release(dir)
	Input.action_release("run")


func _tap(action: String, n: int) -> void:
	_push(action, true)
	await _frames(n)
	_push(action, false)


func _push(action: String, pressed: bool) -> void:
	if pressed:
		Input.action_press(action)
	else:
		Input.action_release(action)
	var ev := InputEventAction.new()
	ev.action = action
	ev.pressed = pressed
	vp.push_input(ev)


func _fade_in(n: int) -> void:
	for i in n:
		fade.color.a = 1.0 - float(i + 1) / n
		await _frames(1)
	fade.color.a = 0.0


func _fade_out(n: int) -> void:
	for i in n:
		fade.color.a = float(i + 1) / n
		await _frames(1)
	fade.color.a = 1.0
