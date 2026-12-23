class_name BossArena
extends Node2D
## Arena de chefe numa sala do Prólogo (hoje: Vardan na D08).
##
## - Quando o chefe acorda, as passagens de `seal_during_fight` fecham com uma grade
##   (colisão + passagem desligada) e aparece a barra de vida do chefe.
## - As passagens de `locked_until_victory` (a saída, o atalho) ficam fechadas
##   até a vitória.
## - Se o jogador morre, o chefe volta a dormir e a arena reabre (a luta recomeça).
## - A vitória fica guardada no save do MetSys (`object_id`): voltando à sala,
##   o chefe não está mais lá e a saída fica aberta.

@export var boss_path: NodePath
@export var seal_during_fight: Array[NodePath] = []
@export var locked_until_victory: Array[NodePath] = []
## Nós que só existem depois da vitória (a corda da D08 e a passagem no alto dela): escondidos e
## sem colisão de área (Area2D: monitoring e monitorable desligados) até o chefe cair.
@export var revealed_on_victory: Array[NodePath] = []
@export var boss_title := "VARDAN, O SENTINELA MORTO"
@export var victory_text := "O sentinela tombou"
## Id da vitória no save do MetSys.
@export var object_id: StringName = &"prologo/D08/vardan"

## O chefe caiu (só na luta; quem chega depois lê `MetSys.is_object_id_stored(object_id)`).
signal victory

var boss: VardanAI
var _grades: Dictionary = {}       # Passage -> StaticBody2D
var _barra: CanvasLayer
var _titulo: Label


func _ready() -> void:
	if MetSys.save_data == null:
		MetSys.set_save_data()
	boss = get_node_or_null(boss_path) as VardanAI
	var venceu := MetSys.is_object_id_stored(object_id)
	_reveal(venceu)
	if venceu:
		if boss != null:
			boss.queue_free()
		boss = null
		return
	if boss == null:
		push_warning("BossArena: chefe não encontrado em %s" % boss_path)
		return
	_build_bar()
	for p in locked_until_victory:
		_seal(get_node_or_null(p) as Passage)
	boss.awakened.connect(_on_awakened)
	boss.phase_changed.connect(func(_p: int) -> void: _titulo.text = boss_title + "  (II)")
	boss.defeated.connect(_on_defeated)
	boss.vitals.changed.connect(_on_boss_health)


func _on_awakened() -> void:
	_barra.visible = true
	for p in seal_during_fight:
		_seal(get_node_or_null(p) as Passage)


func _on_defeated() -> void:
	_titulo.text = "VARDAN TOMBOU"
	MetSys.save_data.stored_objects[object_id] = true
	for p in seal_during_fight + locked_until_victory:
		_unseal(get_node_or_null(p) as Passage)
	_reveal(true)
	victory.emit()
	_toast(victory_text)
	get_tree().create_timer(2.5).timeout.connect(func() -> void: _barra.visible = false)


## Chefe de volta ao início (o jogador morreu): reabre o que a luta fechou.
## O reset_fight emite `changed` antes de voltar a DORMANT: confere no quadro seguinte.
func _on_boss_health(current: int, maximum: int) -> void:
	if current == maximum:
		_check_reset.call_deferred()


func _check_reset() -> void:
	if boss != null and boss.state == VardanAI.State.DORMANT and boss.vitals.current == boss.vitals.max_hp:
		_barra.visible = false
		_titulo.text = boss_title
		for p in seal_during_fight:
			_unseal(get_node_or_null(p) as Passage)


func _reveal(show: bool) -> void:
	for np in revealed_on_victory:
		var n := get_node_or_null(np)
		if n is CanvasItem:
			(n as CanvasItem).visible = show
		if n is Area2D:
			(n as Area2D).set_deferred(&"monitoring", show)
			(n as Area2D).set_deferred(&"monitorable", show)


func _seal(p: Passage) -> void:
	if p == null or _grades.has(p):
		return
	p.set_deferred(&"monitoring", false)
	var grade := Grade.new()
	grade.size = Vector2(p.size)
	grade.position = p.position
	add_child(grade)
	_grades[p] = grade


func _unseal(p: Passage) -> void:
	if p == null or not _grades.has(p):
		return
	_grades[p].queue_free()
	_grades.erase(p)
	p.set_deferred(&"monitoring", true)


func _build_bar() -> void:
	_barra = CanvasLayer.new()
	_barra.layer = 81
	_barra.visible = false
	add_child(_barra)
	_titulo = Label.new()
	_titulo.position = Vector2(120, 318)
	_titulo.size = Vector2(400, 12)
	_titulo.add_theme_constant_override(&"shadow_offset_x", 1)
	_titulo.add_theme_constant_override(&"shadow_offset_y", 1)
	_titulo.add_theme_font_size_override(&"font_size", 8)
	_titulo.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_titulo.text = boss_title
	_barra.add_child(_titulo)
	var bar := HealthBar.new()
	bar.position = Vector2(320, 336)
	bar.health_path = boss.vitals.get_path()   # caminho absoluto: o chefe já está na árvore
	bar.width = 400
	bar.height = 5
	_barra.add_child(bar)


func _toast(text: String) -> void:
	var hud := get_tree().get_first_node_in_group(&"hud")
	if hud != null and hud.has_method(&"show_toast"):
		hud.show_toast(text)


## Grade de ferro que fecha uma passagem (o retângulo da área, canto superior esquerdo).
class Grade extends StaticBody2D:
	var size := Vector2(64, 32)

	func _ready() -> void:
		collision_layer = 1
		collision_mask = 0
		var forma := CollisionShape2D.new()
		var rect := RectangleShape2D.new()
		rect.size = size
		forma.shape = rect
		forma.position = size / 2.0
		add_child(forma)
		z_index = 5
		queue_redraw()

	func _draw() -> void:
		draw_rect(Rect2(Vector2.ZERO, size), Color(Palette.SOMBRA_PROFUNDA, 0.85))
		if size.x >= size.y:
			for x in range(2, int(size.x), 6):
				draw_rect(Rect2(x, 0, 2, size.y), Palette.PEDRA_ESCURA)
				draw_rect(Rect2(x, 0, 1, size.y), Palette.PEDRA_ENVELHECIDA)
		else:
			for y in range(2, int(size.y), 6):
				draw_rect(Rect2(0, y, size.x, 2), Palette.PEDRA_ESCURA)
				draw_rect(Rect2(0, y, size.x, 1), Palette.PEDRA_ENVELHECIDA)
		draw_rect(Rect2(0, 0, size.x, 3), Palette.PEDRA_ESCURA)
		draw_rect(Rect2(0, size.y - 3, size.x, 3), Palette.PEDRA_ESCURA)
